/* The board around the GridBOSS's ARM for tools/gridboss_link.py, in C; arm_sim_native.c includes this. There is no Python twin.
 *
 * Unlike the inverters' ARMs, this one measures and controls by itself: timer 3 starts a conversion of 14 ADC channels some 320 times per
 * mains cycle (its period follows the firmware's PLL), the end of a conversion and the zero crossings (timer 2's captures) interrupt too,
 * and its pins drive the relays. So time here is the 120 MHz clock and events happen between SysTicks: state_t's `ev` is called when the
 * instruction counter reaches ev_mark. One instruction stands for GB_CPI clocks. */
#include <math.h>

enum { EV_TIM3, EV_EOC, EV_TIM2, EV_GRID, EV_GEN, EV_TIM4, EV_TIM5, EV_N };
enum { GB_CLOCK = 120000000, ADC1 = 0x40012400, DMA1_CH1 = 0x40020008, TIM2_BASE = 0x40000000, GPIOC_IDR = 0x40011008, GPIOD_ODR = 0x4001140C, GB_CHANNELS = 14, GB_PORTS = 4, GB_RING = 4096, GB_CPI = 2 };
enum { SRC_GRID, SRC_GEN, SRC_INV, SRC_N };
enum { RLY_GRID, RLY_GEN, RLY_PORT, RLY_N = RLY_PORT + GB_PORTS };
enum { TIM_CR1 = 0, TIM_DIER = 0x0C, TIM_SR = 0x10, TIM_CNT = 0x24, TIM_PSC = 0x28, TIM_ARR = 0x2C, TIM_CCR3 = 0x3C, TIM_CCR4 = 0x40 };
#define GB_NEVER (INT64_MAX / 4)

typedef struct { double rms[2], hz, phase; } gb_source_t;                               /* phase in cycles; leg 2 is leg 1 turned round */
/* Mirrored by _Board in gridboss_link.py. Volts, amperes, watts per leg. */
typedef struct {
    int64_t now, at[EV_N], started[4];                                                  /* clocks; when timer 2..5 last overflowed */
    gb_source_t src[SRC_N];
    double backup[2], nonbackup[2], port[GB_PORTS][2];                                  /* what the loads take at 120 V; negative: a source of that power */
    double inverter[2];                                                                 /* W out of the inverter while it follows the mains */
    double relay_ms, noise;
    int32_t inv_on, ring_on;                                                            /* the inverter makes the voltage itself; busbar and current from ring[] */
    int32_t closed[RLY_N], coil[RLY_N];
    int64_t moves[RLY_N];                                                               /* when a contact follows its coil */
    int32_t sr[4], raw[GB_CHANNELS], n_moves, sync_low;
    double bus[2], amps[8];                                                             /* as last sampled */
    struct { int64_t at; int32_t relay, on; } move[256];                                /* contacts, for the test to read */
    struct { double v[2], i[2]; int64_t low; } ring[GB_RING];                           /* from the inverter's DSP (trace_t there), one per ring_step clocks */
    int64_t ring_t0;
    double ring_step;
    int32_t ring_n, samples;
    uint32_t seed;
    int64_t sync_at;                                                                    /* when PD15 last pulled the "cycle starts" wire low */
    int64_t conversion;                                                                 /* clocks for all 14 */
    wire_t *w;
    uc_engine *uc;
} board_t;

int board_size(void) { return sizeof(board_t); }

static const uint8_t gb_pin[RLY_N] = {11, 13, 8, 7, 15, 14};                            /* on port E */
static int64_t gb_clocks(const state_t *s) { return s->insns * GB_CPI; }
static uint32_t gb_tim(int n) { return TIM2_BASE + 0x400u * n; }                        /* 0..3: timer 2..5 */

static void gb_flag(board_t *b, int n, uint32_t flag)
{
    static const uint8_t irq[4] = {28, 29, 30, 50};
    b->sr[n] |= flag;
    if (wget(b->w, gb_tim(n) + TIM_DIER) & flag && wire_irq(b->w, irq[n])) pend_irq(b->w->s, 16 + irq[n]);
}

static void gb_time(board_t *b, int64_t t)
{
    for (int i = 0; i < SRC_N; i++) b->src[i].phase = fmod(b->src[i].phase + b->src[i].hz * (double)(t - b->now) / GB_CLOCK, 1);
    b->now = t;
}

static double gb_leg(const gb_source_t *s, int leg) { return (leg ? -M_SQRT2 : M_SQRT2) * s->rms[leg] * sin(2 * M_PI * s->phase); }

static void gb_relays(board_t *b)
{
    for (int i = 0; i < RLY_N; i++) {
        int coil = b->w->s->shadow[4] >> gb_pin[i] & 1;
        if (coil != b->coil[i]) {
            b->coil[i] = coil;
            b->moves[i] = b->now + (int64_t)(b->relay_ms * GB_CLOCK / 1000);
        }
        if (b->closed[i] != coil && b->now >= b->moves[i]) {
            b->closed[i] = coil;
            if (b->n_moves < 256) {
                b->move[b->n_moves].at = b->now;
                b->move[b->n_moves].relay = i;
                b->move[b->n_moves++].on = coil;
            }
        }
    }
}

/* Counts per volt and ampere are the inverse of what the firmware multiplies with. */
static int32_t gb_adc(board_t *b, double x, double unit)
{
    b->seed = b->seed * 1664525u + 1013904223u;
    double v = 1919 + x / unit + b->noise * ((b->seed >> 16) / 32768.0 - 1);
    return v < 0 ? 0 : v > 4095 ? 4095 : (int32_t)lrint(v);
}

static void gb_sample(board_t *b)
{
    static const double amp[8] = {0.1683, 0.1683, 0.1184, 0.2525, 0.1776, 0.0493, 0.0493, 0.0493};
    static const uint8_t at[8] = {2, 3, 13, 6, 10, 9, 8, 7};                                  /* ports 1 to 4 last to first: over its limit, a sensor opens its own port's relay */
    static const int8_t sign[8] = {1, -1, -1, 1, 1, 1, 1, 1};
    double grid[2], gen[2], inv[2] = {0, 0}, v[2], a[2][8];
    int leg = b->w->s->shadow[4] >> 6 & 1;                                              /* PE6 chooses the leg for eleven of the channels */

    gb_relays(b);
    if (b->ring_on && b->ring_n) {
        int64_t k = (int64_t)((double)(b->now - b->ring_t0) / b->ring_step);
        k = k < 0 ? 0 : k >= b->ring_n ? b->ring_n - 1 : k;
        for (int l = 0; l < 2; l++) { b->bus[l] = b->ring[k].v[l]; inv[l] = b->ring[k].i[l]; }
        uint32_t pins = wget(b->w, GPIOC_IDR);                                          /* the inverter's "switch over" wire on PC6 */
        wput(b->w, GPIOC_IDR, b->ring[k].low ? pins & ~0x40u : pins | 0x40);
    }
    for (int l = 0; l < 2; l++) {
        grid[l] = gb_leg(&b->src[SRC_GRID], l);
        gen[l] = gb_leg(&b->src[SRC_GEN], l);
        if (!b->ring_on) {
            b->bus[l] = b->closed[RLY_GRID] && b->src[SRC_GRID].rms[l] > 0 ? grid[l] : b->closed[RLY_GEN] ? gen[l] : b->inv_on ? gb_leg(&b->src[SRC_INV], l) : 0;
            inv[l] = b->inverter[l] / 14400 * b->bus[l];
        }
        v[l] = b->bus[l];
        double on_bus = b->backup[l] / 14400 * v[l], mains;
        a[l][3] = on_bus;
        for (int p = 0; p < GB_PORTS; p++) {
            a[l][4 + p] = b->closed[RLY_PORT + p] ? b->port[p][l] / 14400 * v[l] : 0;
            on_bus += a[l][4 + p];
        }
        mains = on_bus - inv[l];
        a[l][1] = b->nonbackup[l] / 14400 * grid[l];
        a[l][0] = (b->closed[RLY_GRID] ? mains : 0) + a[l][1];
        a[l][2] = b->closed[RLY_GEN] && !b->closed[RLY_GRID] ? mains : 0;
    }
    b->raw[0] = gb_adc(b, grid[0] - grid[1], 0.2615);
    b->raw[4] = gb_adc(b, v[0] - v[1], 0.2615);
    b->raw[11] = gb_adc(b, gen[0] - gen[1], 0.2615);
    b->raw[1] = gb_adc(b, grid[leg], 0.14333);
    b->raw[5] = gb_adc(b, v[leg], 0.14333);
    b->raw[12] = gb_adc(b, gen[leg], 0.14333);
    for (int i = 0; i < 8; i++) {
        b->amps[i] = a[leg][i];
        b->raw[at[i]] = gb_adc(b, sign[i] * a[leg][i], amp[i]);
    }
}

static void gb_next(board_t *b)
{
    state_t *s = b->w->s;
    int64_t t = GB_NEVER;
    for (int i = 0; i < EV_N; i++) if (b->at[i] < t) t = b->at[i];
    s->ev_mark = (t + GB_CPI - 1) / GB_CPI;                                                     /* the first instruction count at or after it */
}

static void gb_crossing(board_t *b, int src, int ev)
{
    gb_source_t *g = &b->src[src];
    b->at[ev] = g->rms[0] + g->rms[1] > 40 && g->hz > 0 ? b->now + 1 + (int64_t)((1 - g->phase) / g->hz * GB_CLOCK) : GB_NEVER;
}

static void gb_event(void *ud)
{
    board_t *b = ud;
    wire_t *w = b->w;
    int64_t now = gb_clocks(w->s);

    idle_event(w->s->idle);
    for (;;) {
        int e = 0;
        for (int i = 1; i < EV_N; i++) if (b->at[i] < b->at[e]) e = i;
        if (b->at[e] > now) break;
        int64_t t = b->at[e];
        if (t > b->now) gb_time(b, t);
        if (e == EV_EOC) {
            uint16_t raw[GB_CHANNELS];
            for (int i = 0; i < GB_CHANNELS; i++) raw[i] = b->raw[i];
            if (wget(w, DMA1_CH1) & 1) uc_mem_write(b->uc, wget(w, DMA1_CH1 + 12), raw, sizeof raw);
            wput(w, ADC1, wget(w, ADC1) | 2);
            if (wget(w, ADC1 + 4) & 0x20 && wire_irq(w, 18)) pend_irq(w->s, 16 + 18);
            b->at[e] = GB_NEVER;
        } else if (e == EV_GRID || e == EV_GEN) {
            uint32_t psc = wget(w, TIM2_BASE + TIM_PSC) + 1;
            wput(w, TIM2_BASE + (e == EV_GRID ? TIM_CCR3 : TIM_CCR4), (uint32_t)((t - b->started[0]) / psc));
            gb_flag(b, 0, e == EV_GRID ? 8 : 0x10);
            b->src[e == EV_GRID ? SRC_GRID : SRC_GEN].phase = 0;
            gb_crossing(b, e == EV_GRID ? SRC_GRID : SRC_GEN, e);
        } else {
            int n = e == EV_TIM2 ? 0 : e == EV_TIM3 ? 1 : e == EV_TIM4 ? 2 : 3;
            uint32_t base = gb_tim(n);
            if (wget(w, base) & 1 && (n < 3 || wget(w, base + TIM_DIER) & 1)) {
                b->started[n] = t;
                b->at[e] = t + (int64_t)(wget(w, base + TIM_PSC) + 1) * (wget(w, base + TIM_ARR) + 1);
                gb_flag(b, n, 1);
            } else b->at[e] = t + GB_CLOCK / 1000;                                      /* off: look again */
        }
    }
    gb_next(b);
}

static void gb_tim_read(uc_engine *uc, uc_mem_type ty, uint64_t a, int size, int64_t v, void *ud)
{
    board_t *b = ud;
    int n = (a - TIM2_BASE) / 0x400;
    uint32_t off = a & 0x3FC, base = gb_tim(n);
    if (off == TIM_SR) wput(b->w, base + off, b->sr[n]);
    else if (off == TIM_CNT && wget(b->w, base) & 1) wput(b->w, base + off, (gb_clocks(b->w->s) - b->started[n]) / (wget(b->w, base + TIM_PSC) + 1));
}

static void gb_tim_write(uc_engine *uc, uc_mem_type ty, uint64_t a, int size, int64_t v, void *ud)
{
    if ((a & 0x3FC) == TIM_SR) ((board_t *)ud)->sr[(a - TIM2_BASE) / 0x400] &= (int32_t)v;
}

/* PD15 is the GridBOSS's hand on the "cycle starts" wire of the parallel cable. */
static void gb_port_d(uc_engine *uc, uc_mem_type ty, uint64_t a, int size, int64_t v, void *ud)
{
    board_t *b = ud;
    uint32_t off = a & 0x3FC, bit = 1u << 15;
    int low = off == R_BRR ? (v & bit ? 1 : b->sync_low) : off == R_ODR ? !(v & bit) : v & bit ? 0 : v >> 16 & bit ? 1 : b->sync_low;

    if (low && !b->sync_low) b->sync_at = gb_clocks(b->w->s);
    b->sync_low = low;
}

/* Rank after rank of the sequence, 12.5 clocks and the sampling time each; the values are those of its start. */
static void gb_adc_start(uc_engine *uc, uc_mem_type ty, uint64_t a, int size, int64_t v, void *ud)
{
    board_t *b = ud;
    if ((v & 0x500001) != 0x500001 || b->at[EV_EOC] != GB_NEVER) return;
    int64_t now = gb_clocks(b->w->s);
    if (now > b->now) gb_time(b, now);
    gb_sample(b);
    b->samples++;
    b->at[EV_EOC] = now + b->conversion;
    gb_next(b);
}

int board_attach(uc_engine *uc, wire_t *w, board_t *b)
{
    state_t *s = w->s;
    uc_err e;

    b->w = w;
    b->uc = uc;
    s->ev = gb_event;
    s->ev_ud = b;
    for (int i = 0; i < EV_N; i++) b->at[i] = i == EV_EOC ? GB_NEVER : 0;
    s->ev_mark = 0;
    (e = add(uc, s, UC_HOOK_MEM_READ, gb_tim_read, b, TIM2_BASE, TIM2_BASE + 0xFFF)) || (e = add(uc, s, UC_HOOK_MEM_WRITE, gb_tim_write, b, TIM2_BASE, TIM2_BASE + 0xFFF)) ||
    (e = add(uc, s, UC_HOOK_MEM_WRITE, gb_port_d, b, GPIOD_ODR, GPIOD_ODR + 11)) || (e = add(uc, s, UC_HOOK_MEM_WRITE, gb_adc_start, b, ADC1 + 8, ADC1 + 11));
    return e;
}

/* Runs until the instruction counter is at `end`. It goes on from run to run, unlike in run_rtos's other callers, so that clocks stay in step. */
int board_run(uc_engine *uc, board_t *b, int64_t end, uc_err *err)
{
    state_t *s = b->w->s;

    gb_crossing(b, SRC_GRID, EV_GRID);                                                  /* Python may have changed the sources */
    gb_crossing(b, SRC_GEN, EV_GEN);
    gb_next(b);
    while (run_rtos(uc, s, end, 50000, err));
    if (end * GB_CPI > b->now) gb_time(b, end * GB_CPI);
    gb_relays(b);
    return s->abort;
}

/* After a restore: only the pointers are from this process. */
void board_join(uc_engine *uc, wire_t *w, board_t *b) { b->w = w; b->uc = uc; }
