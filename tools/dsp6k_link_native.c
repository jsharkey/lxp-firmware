/* The peripherals of the 6000XP's DSP and the electrical side around them, for tools/dsp6k_link.py (class Dsp6k explains the model).
 * The chip is an F2803x: 60 MHz, one serial port, HRCAPs instead of eCAPs for the zero crossings, no DMA and no CLA in use.
 *
 * Unicorn runs on `mem`, one uint16_t per word address, so everything here reads and writes it directly. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <unicorn/unicorn.h>
#include <unicorn/c28x.h>

enum { WORDS = 0x400000, NOWHERE = 0x3FFFFE, RESULT = 0xB00, TCR2 = 0xC14, PIEIER3 = 0xCE6, PIEIER4 = 0xCE8, PIEIER9 = 0xCF2,
       CAN = 0x6000, CANMC = 0x6014, CANES = 0x6018, PWM = 0x6800, TBSTS = PWM + 1, TBPRD = PWM + 5, ETSEL1 = PWM + 0x19, ETSEL7 = 0x6999,
       ECAP1 = 0x6A00, HRCAP1 = 0x6AC0, HRCAP2 = 0x6AE0, GPIO_A = 0x6FC0, GPIO_B = 0x6FC8, PLLSTS = 0x7011, SCIA = 0x7050,
       PWM1_INT = 0xD60, PWM7_INT = 0xD6C, HRCAP1_INT = 0xD7C, HRCAP2_INT = 0xD7E, RX_INT = 0xDC0, TX_INT = 0xDC2,       /* PIE 3.1, 3.7, 4.7, 4.8, 9.1, 9.2 */
       BYTE = 10 };                                                                     /* passes per serial byte, 0.52 ms */
enum { INT3 = 1 << 2, INT4 = 1 << 3, INT9 = 1 << 8, INT14 = 1 << 13, PIE_INTS = 0xFFF };
enum { INTF = 1, RISE = 2, FALL = 4, OVERFLOWN = 8 };                                   /* HCIFR; HCCTL has the same bits as enables */
enum { GRID_RELAYS = 0x30, WAY_1 = 1 << 10, WAY_2 = 1 << 6 };                           /* in GPIO_A + 1: GPIO20 and 21, 26, 22 */
#define CLOCK 60e6
#define QUEUE 8192

/* Mirrored field for field by _State in dsp6k_link.py. */
typedef struct {
    double grid, hz, battery, bus, bus2, gen, gen_hz, ntc1, ntc2, angle, gen_angle, out1, out2, current;
    double load, watts, solar, low, stage, amps, amps1, amps2;
    int64_t ms, ticks, passes, missed, cycles;
    int64_t edge[2];                                    /* when each HRCAP saw its last edge or overflow: 1 the generator, 2 the grid */
    int32_t tick, power, sending, wait, have, byte, tx_irq, rx_irq;
    int32_t rx_first, rx_n, tx_n;
    int32_t tx_ms[QUEUE];
    uint8_t rx[QUEUE], tx[QUEUE];
    uint16_t *mem;
} dsp_t;

int state_size(void) { return sizeof(dsp_t); }

static dsp_t *owner;                                    /* the one that runs, for the I/O callbacks */

static uint32_t rd(uc_engine *uc, int r) { uint32_t v = 0; uc_reg_read(uc, r, &v); return v; }
static void wr(uc_engine *uc, int r, uint32_t v) { uc_reg_write(uc, r, &v); }
static void put32(dsp_t *s, uint32_t a, uint32_t v) { s->mem[a] = v; s->mem[a + 1] = v >> 16; }

/* As in dsp_link_native.c: registers are I/O pages, and data isn't executable.  256-word pages (Dsp6k.PAGE), as this chip
 * has both close together: the PWMs at 0x6800, plain memory here, next to GPIO, and the fast loop's data right after the code in RAM. */
enum { DATA = UC_PROT_READ | UC_PROT_WRITE, CODE = UC_PROT_ALL, IO = -1 };
static const struct { uint32_t base; int kind; } map[] = {
    {0, DATA}, {0x6000, IO}, {0x6800, DATA}, {0x6A00, IO}, {0x7800, DATA}, {0x8000, CODE}, {0x9500, DATA}, {0xA000, 0}, {0x3D7800, CODE}, {0x3D8000, 0},
    {0x3E8000, CODE}, {WORDS, 0} };

/* Before the DSP reads `a`: put the register's value in memory. */
static void on_read(dsp_t *s, uint32_t a, int size)
{
    if (a >= GPIO_A && a < GPIO_A + 0x20) {             /* SET, CLEAR and TOGGLE read as 0: the code ORs into them */
        for (int i = 0; i < size / 2; i++) {
            if ((a + i & 7) >= 2) s->mem[a + i] = 0;
        }
        return;
    }
    switch (a) {
    case PLLSTS: s->mem[a] |= 1; break;                 /* locked */
    case CANES: put32(s, a, s->mem[CANMC] >> 12 & 1 ? 0x10 : 0); break;                 /* configuration mode follows its request at once */
    case ECAP1: put32(s, a, s->cycles); break;
    case HRCAP1 + 4: case HRCAP2 + 4: s->mem[a] = s->cycles - s->edge[a == HRCAP2 + 4]; break;
    case SCIA + 4: s->mem[a] = (s->mem[a] & 3) | (s->sending ? 0 : 0xC0); break;
    case SCIA + 5: s->mem[a] = s->have ? 0x40 : 0; break;
    case SCIA + 7: s->mem[a] = s->byte; s->have = 0; break;
    }
}

/* Before the DSP writes `v` to `a`: what else that does. */
static void on_write(dsp_t *s, uint32_t a, int size, uint32_t v)
{
    if (a >= GPIO_A && a < GPIO_A + 0x20) {
        for (int i = 0; i < size / 2; i++) {
            uint32_t r = a + i & 7, bits = v >> 16 * i & 0xFFFF;
            uint16_t *data = &s->mem[(a + i & ~7u) + (r & 1)];

            if (r == 2 || r == 3) *data |= bits;
            if (r == 4 || r == 5) *data &= ~bits;
            if (r == 6 || r == 7) *data ^= bits;
        }
    } else if (a == SCIA + 9) {
        if (s->tx_n < QUEUE) {
            s->tx_ms[s->tx_n] = s->ms;
            s->tx[s->tx_n++] = v;
        }
        s->sending = BYTE;
    } else if (a == HRCAP1 + 2 || a == HRCAP2 + 2 || a == ECAP1 + 0x18) {               /* a clear register, after its flags */
        s->mem[a - 1] &= ~v;
    }
}

static uint64_t io_read(uc_engine *uc, uint64_t offset, unsigned size, void *page)
{
    uint32_t a = (uintptr_t)page + offset / 2;

    on_read(owner, a, size);
    return size == 4 ? owner->mem[a] | (uint32_t)owner->mem[a + 1] << 16 : owner->mem[a];
}

static void io_write(uc_engine *uc, uint64_t offset, unsigned size, uint64_t v, void *page)
{
    uint32_t a = (uintptr_t)page + offset / 2;

    on_write(owner, a, size, v);
    owner->mem[a] = v;
    if (size == 4) owner->mem[a + 1] = v >> 16;
}

int dsp_attach(uc_engine *uc, dsp_t *s)
{
    uc_err e = UC_ERR_OK;

    for (int i = 0; !e && map[i].base < WORDS; i++) {
        uint64_t at = 2 * (uint64_t)map[i].base, size = 2 * (uint64_t)map[i + 1].base - at;
        void *base = (void *)(uintptr_t)map[i].base;

        if (!map[i].kind) continue;
        e = map[i].kind == IO ? uc_mmio_map(uc, at, size, io_read, base, io_write, base)
                              : uc_mem_map_ptr(uc, at, size, map[i].kind, s->mem + map[i].base);
    }
    return e;
}

/* ---- the electrical side */

/* Power flows, as in the 18kPV's model (docs/91), whose guesses for the parts these are too (docs/100):
 *
 *   battery ──[ PWM 3, x7 ]── low ──[ inductor, PWM 7 ]── bus ──[ PWM 1, 2 ]──[ inductors ]── output, load ── relays ── grid
 *
 * The x7 is the firmware's own factor from battery to lower bus (0x3f0b83), and so are all scales in adc(). */
static const double RATIO = 7, LOSS = 0.985;                                            /* LOSS: in each of the two stages */
enum { PWM3 = 0x6880, PWM7 = 0x6980, CMPA = 9, CMPB = 10, OFF = 14, DEADBAND = 15, FULL = 311, PERIOD7 = 0x61A };

/* The battery's side, one step.  PWM 3 charges the lower bus, a capacitor, from the battery, or the other way round: with short pulses to the same voltage, only
 * weakly.  `stage` is the inductor's current between the buses, positive out of the battery.  Compare A of PWM 7 brings the bus down to the lower one, to
 * charge; B lifts the lower one to the bus.  Returns the mean current into the bus. */
static double battery_side(dsp_t *s, double dt)
{
    static const double HENRY = 1e-3, OHM = 0.4, FARAD = 0.5e-3;
    const uint16_t *t = s->mem + PWM3, *p = s->mem + PWM7;
    double wide = t[OFF] & 15 ? 0 : t[CMPA] / (double)FULL, low = s->low, into = 0, least, pulse = PERIOD7 / CLOCK / HENRY;
    double down = p[OFF] & 15 ? 0 : p[CMPA] / (double)PERIOD7, up = p[OFF] & 15 ? 0 : p[CMPB] / (double)PERIOD7;

    if (down > 1) down = 1;
    least = down > 0 && s->bus > low + 1 && low > 1 ? down * down * pulse * (s->bus - low) * s->bus / low : 0;    /* with little current it comes in pulses, one per period */
    if (p[DEADBAND] & 3 && !(p[OFF] & 15)) {                                            /* up to DSP 0D: the two switches take turns, A is the upper one */
        s->stage += (low - down * s->bus) / HENRY * dt;
        into = s->stage * down;
    } else if (down > 0 && (s->stage < 0 || least > 0)) {
        s->stage += (low - down * s->bus) / HENRY * dt;
        if (s->stage > -least) {
            s->stage = -least;
            into = least ? s->stage * low / s->bus : 0;
        } else {
            into = s->stage * down;
        }
    } else {
        if (s->stage < 0) s->stage = 0;
        least = s->bus > low + 1 ? up * up * pulse * low * s->bus / (s->bus - low) : 0;
        s->stage += (low - (1 - up) * s->bus) / HENRY * dt;
        if (s->stage < least) {
            s->stage = least;
            into = least ? least * low / s->bus : 0;
        } else {
            into = s->stage * (1 - up);
        }
    }
    s->amps = wide * (RATIO * s->battery - low) / OHM;                                  /* on the higher side; seven times that in the battery */
    s->low += (s->amps - s->stage - 1e-5 * low) / FARAD * dt;
    if (s->low < 0) s->low = 0;
    return into;
}

/* Half a PWM period: each leg has an inductor to the output, which has the load and a capacitor, and the grid while the relays are closed. */
static void output(dsp_t *s, int period)
{
    enum { STEPS = 5 };
    static const double HENRY = 0.5e-3, FARAD = 20e-6, OHM = 0.05, BUS = 2e-3;
    double dt = period / CLOCK / STEPS, wave = s->grid * sqrt(0.5) * sin(2 * M_PI * s->angle), siemens = s->load / 2 / (120 * 120) + 1e-4;
    double *v[2] = {&s->out1, &s->out2}, *amps[2] = {&s->amps1, &s->amps2};
    int grid = s->mem[GPIO_A + 1] & GRID_RELAYS;

    for (int n = 0; n < STEPS; n++) {
        double watts = 0;
        for (int i = 0; i < 2; i++) {
            uint16_t *p = s->mem + PWM + (i ? 0 : 0x40);
            double drive, half = s->bus / 2;

            if (!(p[OFF] & 15)) {
                drive = (2.0 * p[CMPA] / period - 1) * half;
                *amps[i] += (drive - *v[i] - OHM * *amps[i]) / HENRY * dt;
            } else {                                                                    /* its diodes, once the output is above the bus */
                double was = *amps[i];

                drive = was < 0 || (was == 0 && *v[i] > half) ? half : -half;
                *amps[i] += (drive - *v[i]) / HENRY * dt;
                if (was == 0 ? fabs(*v[i]) <= half : *amps[i] * was < 0) *amps[i] = 0;
            }
            *v[i] = grid ? (i ? wave : -wave) : *v[i] + (*amps[i] - siemens * *v[i]) / FARAD * dt;
            watts += drive * *amps[i];
        }
        watts *= watts > 0 ? 1 / LOSS : LOSS;
        s->bus += (battery_side(s, dt) + s->solar - (s->bus > 1 ? watts / s->bus : 0) - 1e-5 * s->bus) / BUS * dt;
        if (s->bus < 0) s->bus = 0;
    }
    s->bus2 = s->low;
    s->watts += (RATIO * s->battery * s->amps - s->watts) * dt * STEPS / 0.05;
}

/* The sixteen results.  Six inputs go through a 4-way switch on two pins. */
static void adc(dsp_t *s)
{
    int way = (s->mem[GPIO_A + 1] & WAY_2 ? 2 : 0) + (s->mem[GPIO_A + 1] & WAY_1 ? 1 : 0);
    double k = 10240.0 / 0x8D2, dc = 10240.0 / 0x538, bat = s->battery * 102400 / 0x6C4;   /* counts per V: AC, DC bus; battery */
    double line = s->grid * sqrt(2) * k * sin(2 * M_PI * s->angle), gen = s->gen * sqrt(2) * k * sin(2 * M_PI * s->gen_angle);
    double o1 = s->out1 * k, o2 = s->out2 * k, in[16];

    for (int i = 0; i < 16; i++) in[i] = 2048;                                          /* the current sensors: no current */
    in[1] += s->current + s->stage * 102400 / 0xC35;
    {                                                                                   /* counts per A, from the firmware's scales */
        double house = (s->load / 2 / (120 * 120) + 1e-4), clamp = 10 * 256.0 / 0xA5, meter = 10 * 512.0 / 0x19D;
        int grid = s->mem[GPIO_A + 1] & GRID_RELAYS;

        in[0] += s->amps1 * 10 * 1024 / 0x22B;
        in[8] += s->amps2 * 10 * 1024 / 0x22B;
        if (way == 0) {
            in[4] += house * s->out1 * clamp;
            in[11] -= house * s->out2 * clamp;
        }
        if (way == 3 && grid) {                                                         /* from the grid is positive */
            in[4] += (house * s->out1 - s->amps1) * meter;
            in[11] += (house * s->out2 - s->amps2) * meter;
        }
    }
    in[2] = s->bus * dc;
    in[3] += line;
    in[5] += o1;
    in[12] += o2;
    in[13] += gen;
    in[10] = bat;
    switch (way) {
    case 0: in[7] = s->bus2 * dc; in[14] = in[15] = s->bus / 2 * dc; break;
    case 1: in[6] = s->ntc1; in[15] -= line / 2; in[14] += line / 2; break;
    case 2: in[6] = s->ntc2; in[7] = s->bus2 * dc; in[11] = 0; in[15] += o1; in[14] += o2; break;
    case 3: in[6] = bat; in[7] += o2 - o1; in[15] -= gen / 2; in[14] += gen / 2; break;
    }
    for (int i = 0; i < 16; i++) {
        double v = in[i] + 0.5;
        s->mem[RESULT + i] = v < 0 ? 0 : v > 4095 ? 4095 : (int)v;
    }
}

/* ---- time */

static uc_err go(uc_engine *uc, dsp_t *s, int n)
{
    wr(uc, UC_C28X_REG_BUDGET, n);                      /* words, not instructions: Unicorn's own count makes every instruction call back */
    return uc_emu_start(uc, 2 * (uint64_t)rd(uc, UC_C28X_REG_PC), 2 * NOWHERE, 0, 0);
}

static void raise(uc_engine *uc, int bits, uint32_t vector)
{
    if (vector) wr(uc, UC_C28X_REG_PIEVECT, vector);
    wr(uc, UC_C28X_REG_IFR, rd(uc, UC_C28X_REG_IFR) | bits);
}

static int taken(uc_engine *uc) { return !(rd(uc, UC_C28X_REG_IFR) & PIE_INTS); }

/* HRCAP n sees an edge, or its 16 bit counter overflow: that starts it again from 0, and the App adds up. */
static void capture(dsp_t *s, int n, int flag, int64_t at)
{
    uint16_t *m = s->mem + (n ? HRCAP2 : HRCAP1);

    if (!(m[0] & 1)) return;
    if (flag != OVERFLOWN && at - s->edge[n] >= 0x10000) capture(s, n, OVERFLOWN, 0);
    m[flag == RISE ? 0x10 : 0x12] = flag == OVERFLOWN ? m[0x12] : at - s->edge[n];
    s->edge[n] = flag == OVERFLOWN ? s->edge[n] + 0x10000 : at;
    m[1] |= flag | INTF;
}

/* Zero crossings of an input in the last `step` cycles.  `on`: enough voltage for the detector. */
static void crossings(dsp_t *s, int n, double *angle, double hz, int step, int on)
{
    double old = *angle;

    *angle += hz * step / CLOCK;
    for (int up = 0; up < 2; up++) {
        double at = up ? 1 : 0.5;
        if (on && old < at && at <= *angle) capture(s, n, up ? RISE : FALL, s->cycles - (int64_t)((*angle - at) / hz * CLOCK));
    }
    *angle -= floor(*angle);
    if (s->cycles - s->edge[n] >= 0x10000) capture(s, n, OVERFLOWN, 0);
}

/* What waits besides the PWMs' own interrupts, one at a time. */
static void others(uc_engine *uc, dsp_t *s)
{
    uint16_t *m = s->mem;

    if (!taken(uc)) return;
    if (s->rx_irq && m[PIEIER9] & 1) {
        raise(uc, INT9, RX_INT);
        s->rx_irq = 0;
    } else if (m[HRCAP2 + 1] & INTF && m[PIEIER4] & 0x80) {
        m[HRCAP2 + 1] &= ~INTF;
        raise(uc, INT4, HRCAP2_INT);
    } else if (m[HRCAP1 + 1] & INTF && m[PIEIER4] & 0x40) {
        m[HRCAP1 + 1] &= ~INTF;
        raise(uc, INT4, HRCAP1_INT);
    } else if (s->tx_irq && m[SCIA + 4] & 1 && m[PIEIER9] & 2) {
        raise(uc, INT9, TX_INT);
        s->tx_irq = 0;
    }
}

/* One PWM period, in two halves: the fast loop runs at the top and at the bottom of PWM 1's count, the slower one of PWM 7 after the bottom. */
static uc_err pass(uc_engine *uc, dsp_t *s)
{
    uint16_t *m = s->mem;
    int period = m[TBPRD], n;
    uc_err e;

    if (period <= 1000 || period >= 2500) period = 1562;
    n = (int)(s->tick * 2.0 * period * 1000 / CLOCK);
    if (s->sending && !--s->sending) s->tx_irq = 1;
    if (s->wait) s->wait--;
    if (s->rx_n && !s->have && !s->wait) {
        s->byte = s->rx[s->rx_first];
        s->rx_first = (s->rx_first + 1) % QUEUE;
        s->rx_n--;
        s->have = s->rx_irq = 1;
        s->wait = BYTE;
    }
    for (int up = 0; up < 2; up++) {
        int sampling = s->power && m[ETSEL1] & 8;

        s->cycles += period;
        if ((int64_t)(s->cycles / CLOCK * 1000) != s->ms) {
            s->ms++;
            m[GPIO_A] |= 0xA040;                        /* GPIO13 and 15, two hardware fault inputs: none; 6, 24 and 16: nobody on the parallel cable */
            m[GPIO_A + 1] |= 0x101;
            m[GPIO_B] |= 0x1800;                        /* GPIO43: hardware variant 2, the board with a neutral bond relay; 44: battery not reversed */
            if (m[TCR2] & 0x4000) {                     /* timer 2's interrupt is on */
                raise(uc, INT14, 0);
                s->ticks++;
            }
        }
        crossings(s, 1, &s->angle, s->hz, period, sampling && s->grid > 40);
        crossings(s, 0, &s->gen_angle, s->gen_hz, period, sampling && s->gen > 40);
        m[TBSTS] = up;
        if (sampling) {
            output(s, period);
            if (m[PIEIER3] & 1) {
                adc(s);
                if (taken(uc)) {
                    raise(uc, INT3, PWM1_INT);
                    s->passes++;
                } else {
                    s->missed++;
                }
            }
        }
        if ((e = go(uc, s, n / 3))) return e;
        if (up && sampling && m[ETSEL7] & 8 && m[PIEIER3] & 0x40) {
            if (taken(uc)) raise(uc, INT3, PWM7_INT);
            else s->missed++;
        } else {
            others(uc, s);
        }
        if ((e = go(uc, s, n / 2 - n / 3))) return e;
    }
    return UC_ERR_OK;
}

int dsp_run(uc_engine *uc, dsp_t *s, int ms)
{
    int64_t end = s->ms + ms;
    uc_err e = UC_ERR_OK;

    owner = s;
    while (s->ms < end && !(e = pass(uc, s))) {
    }
    return e;
}

int dsp_passes(uc_engine *uc, dsp_t *s, int n)
{
    uc_err e = UC_ERR_OK;

    owner = s;
    while (n-- > 0 && !(e = pass(uc, s))) {
    }
    return e;
}
