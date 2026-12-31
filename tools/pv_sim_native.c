/* The STM32G0 around the 6000XP's PV controller firmware, and the two strings and boost converters it controls, for tools/pv_sim.py
 * (class PvSim explains the model).
 *
 * All peripheral registers are I/O pages over one backing array, so a register that isn't modelled keeps what was written to it.
 * No idle_skip.h: the firmware's lowest task goes round without ever waiting, and the control loop takes half the time. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <unicorn/unicorn.h>

enum { PERIPH = 0x40000000, PERIPH_SIZE = 0x30000, GPIO = 0x50000000, GPIO_SIZE = 0x2000, SCS = 0xE000E000, SCS_SIZE = 0x1000,
       FLASH = 0x08000000, FLASH_SIZE = 0x20000, QUEUE = 1024 };
enum { ADC = 0x12400, TIM1 = 0x12C00, UART = 0x13800, DMA = 0x20000, RCC = 0x21000 };
enum { PENDSV = 14, SYSTICK = 15, DMA_IRQ = 9, UART_IRQ = 27 };
enum { RXNE = 0x20, TC = 0x40, TXE = 0x80, ORE = 8, ACKS = 3 << 21 };

/* Mirrored field for field by _State in pv_sim.py. */
typedef struct {
    double voc[2], isc[2], bus, floor, asked, takes, insulation, ntc[2], leak, drain, joined;                               /* inputs; see PvSim */
    double v[2], il[2], duty[2], joules[2];                                             /* the converters */
    int64_t insns, next, tick_at, ms, rx_at, tx_at, adc_at, passes, end;
    int32_t tick, systick, pendsv, check, active, event, reset, on_psp;
    uint32_t scan;
    int32_t rx_first, rx_n, tx_n, tdr, shift, overruns;                                 /* tdr, shift: a byte, or -1 */
    uint32_t pc, msp;
    int32_t tx_ms[QUEUE];
    uint8_t rx[QUEUE], tx[QUEUE];
    uint8_t *mem, *gpio, *scs, *flash;
} pv_t;

int pv_state_size(void) { return sizeof(pv_t); }

static uint32_t rd(uc_engine *uc, int r) { uint64_t v = 0; uc_reg_read(uc, r, &v); return v; }
static void wr(uc_engine *uc, int r, uint32_t x) { uint64_t v = x; uc_reg_write(uc, r, &v); }
static int masked(uc_engine *uc) { return rd(uc, UC_ARM_REG_PRIMASK) & 1; }
static uint32_t get(const uint8_t *p, int n) { uint32_t v = 0; memcpy(&v, p, n); return v; }
static void put(uint8_t *p, uint32_t v, int n) { memcpy(p, &v, n); }

/* ---- the UART */

static int64_t byte_time(pv_t *s)                                                       /* in instructions; ten bits at 64 MHz */
{
    uint32_t brr = get(s->mem + UART + 12, 4) & 0xFFFF;
    return (int64_t)(10.0 * (brr ? brr : 1) / 64000 * s->tick) + 1;
}

static void uart_start(pv_t *s)
{
    if (s->shift < 0 && s->tdr >= 0) {
        s->shift = s->tdr;
        s->tdr = -1;
        s->tx_at = s->insns + byte_time(s);
    }
}

static void uart_time(pv_t *s)
{
    uint8_t *r = s->mem + UART;

    if (s->shift >= 0 && s->insns >= s->tx_at) {
        if (s->tx_n < QUEUE) {
            s->tx_ms[s->tx_n] = s->ms;
            s->tx[s->tx_n++] = s->shift;
        }
        s->shift = -1;
        uart_start(s);
        s->check = 1;
    }
    if (s->rx_n && s->insns >= s->rx_at) {
        uint8_t b = s->rx[s->rx_first];
        s->rx_first = (s->rx_first + 1) % QUEUE;
        s->rx_n--;
        s->rx_at = s->insns + byte_time(s);
        if ((r[0] & 5) == 5) {                                                          /* on, and receiving */
            if (r[0x1C] & RXNE) { r[0x1C] |= ORE; s->overruns++; }
            else { r[0x24] = b; r[0x1C] |= RXNE; }
            s->check = 1;
        }
    }
}

static uint32_t uart_flags(pv_t *s)
{
    return (s->mem[UART + 0x1C] & (RXNE | ORE)) | (s->tdr < 0 ? TXE : 0) | (s->tdr < 0 && s->shift < 0 ? TC : 0) | ACKS;
}

/* ---- the power stage: two strings, each with a boost converter into the bus. The rest of the inverter is two numbers: it never
 * lets the bus fall below `floor`, and takes `takes` watts from it as long as that holds it at `asked`: all from 5 V above, nothing from 5 V below. */

#define L_BOOST 1e-3
#define C_STRING 100e-6
#define C_BUS 2e-3

static int pin(pv_t *s, int port, int bit) { return s->gpio[port * 0x400 + 0x14 + bit / 8] >> bit % 8 & 1; }    /* an output */

static double panel(pv_t *s, int i, double v)                                           /* the current of a string at v; best at 0.855 voc */
{
    double voc = s->voc[i], a;
    if (voc <= 0 || v >= voc) return 0;
    a = 0.05 * voc;
    return s->isc[i] * (1 - exp((v - voc) / a));
}

static void power(pv_t *s, double dt)
{
    const uint8_t *t = s->mem + TIM1;
    double top = (get(t + 0x2C, 4) & 0xFFFF) + 1, on[2];
    double give = 0, high = (s->bus - s->asked + 5) / 10;
    int runs = (t[0] & 1) && (get(t + 0x44, 4) & 0x8000), enable = get(t + 0x20, 4);

    on[0] = runs && enable & 1 ? (get(t + 0x34, 4) & 0xFFFF) / top : 0;                 /* channel 1 starts its period on, 3N ends it on */
    on[1] = runs && enable & 0x40 ? 1 - (get(t + 0x38, 4) & 0xFFFF) / top : 0;
    for (int i = 0; i < 2; i++) {
        double d = on[i] < 0 ? 0 : on[i] > 1 ? 1 : on[i];
        s->duty[i] = d;
        for (int k = 0; k < 4; k++) {
            double h = dt / 4;
            s->il[i] += h * (s->v[i] - (1 - d) * s->bus - 0.2 * s->il[i]) / L_BOOST;
            if (s->il[i] < 0) s->il[i] = 0;                                             /* the diode */
            s->v[i] += h * (panel(s, i, s->v[i]) - s->il[i] - s->v[i] / 200e3) / C_STRING;
            if (s->v[i] < 0) s->v[i] = 0;
        }
        s->joules[i] += s->v[i] * s->il[i] * dt;
        give += (1 - d) * s->il[i];
    }
    if (s->joined) give -= s->drain;
    else if (s->bus > 1) give -= s->takes / s->bus * (high < 0 ? 0 : high > 1 ? 1 : high);
    s->bus += give * dt / C_BUS;
    if (s->bus < (s->joined ? 0 : s->floor)) s->bus = s->joined ? 0 : s->floor;
}

/* ---- the ADC: eight channels at each end of the PWM period, by DMA into a ring of four such scans */

static int counts(double x) { return x < 0 ? 0 : x > 4095 ? 4095 : (int)(x + 0.5); }

static void scan(uc_engine *uc, pv_t *s)
{
    uint8_t *d = s->mem + DMA;
    uint32_t to = get(d + 0x14, 4), ccr = get(d + 8, 4), scans = get(d + 12, 4) / 8;
    uint16_t v[8];
    double iso = 0;

    if (!(s->mem[ADC + 8] & 4) || !(ccr & 1) || !scans) return;
    /* The insulation test connects a resistor to ground on one side of the bus, then on the other. With no leak the readings differ by
     * 5/72 of the bus voltage. */
    if (pin(s, 1, 11)) iso = 5 * s->bus * 10 * s->insulation / (40000 + 72 * s->insulation);
    v[0] = counts(s->v[0] * 10 * 1024 / 1253);
    v[1] = counts(s->v[1] * 10 * 1024 / 1253);
    v[2] = counts(s->bus * 10 * 1024 / 1253);
    v[3] = counts(100 + s->il[0] * 100 * 1024 / 625);
    v[4] = counts(100 + s->il[1] * 100 * 1024 / 625);
    v[5] = counts(s->ntc[0]);
    v[6] = counts(s->ntc[1]);
    v[7] = counts(372 + (iso + s->leak) * 1024 / 1561);
    uc_mem_write(uc, to + 16 * s->scan, v, 16);
    if (++s->scan >= scans) s->scan = 0;
    if (s->scan == 0) d[0] |= 3;                                                        /* all of the ring is new, or half */
    else if (s->scan == scans / 2) d[0] |= 5;
    if (d[0] & ccr & 14) s->check = 1;
}

/* ---- registers */

static pv_t *owner;                                     /* the one that is running: set by pv_run */

static uint64_t io_read(uc_engine *uc, uint64_t off, unsigned size, void *ud)
{
    pv_t *s = owner;
    uint8_t *m = s->mem;
    uint32_t reg = off & ~3u, v = get(m + reg, 4);

    switch (reg) {
    case UART + 0x1C: v = uart_flags(s); break;
    case UART + 0x24: m[UART + 0x1C] &= ~RXNE; s->check = 1; break;
    case RCC: v |= (v & 0x100) << 2 | (v & 0x1010000) << 1; break;                      /* oscillators and PLL are ready as soon as they are on */
    case RCC + 8: v = (v & ~0x38u) | (v & 7) << 3; break;                               /* and the switch is made */
    case ADC: v |= 0x2000 | (m[ADC + 8] & 1); break;                                    /* channel setup taken; ready */
    }
    return (uint64_t)v >> 8 * (off & 3) & (size == 4 ? 0xFFFFFFFFu : (1u << 8 * size) - 1);
}

static void io_write(uc_engine *uc, uint64_t off, unsigned size, uint64_t v, void *ud)
{
    pv_t *s = owner;
    uint8_t *m = s->mem;

    switch (off) {
    case DMA + 4: put(m + DMA, get(m + DMA, 4) & ~(v & 1 ? v | 15 : v), 4); return;
    case ADC: return;
    case ADC + 8: v = get(m + off, 4) | v;                                              /* set by 1, cleared by the chip: calibration is over at once */
        if (v & 2) v &= ~7u;
        v &= 0x7FFFFFFF; break;
    case UART + 0x20: m[UART + 0x1C] &= ~(v & 0xFF); s->check = 1; return;
    case UART + 0x28: s->tdr = v & 0xFF; uart_start(s); s->next = s->check = 1; return;
    case UART + 0x1C: return;
    case UART: s->next = s->check = 1;
    }
    put(m + off, v, size);
}

static uint64_t gpio_read(uc_engine *uc, uint64_t off, unsigned size, void *ud) { return get(owner->gpio + off, size); }

static void gpio_write(uc_engine *uc, uint64_t off, unsigned size, uint64_t v, void *ud)
{
    uint8_t *odr = owner->gpio + (off & ~0x3FFull) + 0x14;

    switch (off & 0x3FF) {
    case 0x10: return;                                                                  /* inputs */
    case 0x18: put(odr, (get(odr, 2) & ~(v >> 16)) | (v & 0xFFFF), 2); return;
    case 0x28: put(odr, get(odr, 2) & ~v, 2); return;
    }
    put(owner->gpio + off, v, size);
}

static uint64_t scs_read(uc_engine *uc, uint64_t off, unsigned size, void *ud) { return get(owner->scs + off, size); }

static void scs_write(uc_engine *uc, uint64_t off, unsigned size, uint64_t v, void *ud)
{
    uint8_t *m = owner->scs;

    if (off == 0x100) { put(m + off, get(m + off, 4) | v, 4); owner->check = 1; }
    else if (off == 0x180) put(m + 0x100, get(m + 0x100, 4) & ~v, 4);
    else if (off == 0xD04) {
        if (v & 1u << 28) owner->pendsv = owner->check = 1;
    } else if (off >= 0x200 && off < 0x300) return;                                     /* pending bits: our interrupts are levels */
    else put(m + off, v, size);
    if (off == 0xD0C && (v & 4)) { owner->reset = 1; uc_emu_stop(uc); }                 /* the firmware asks for a reset */
}

/* ---- time */

/* Half a PWM period, in instructions: the ADC is triggered at both ends of it. */
static int64_t half_period(pv_t *s)
{
    uint32_t top = get(s->mem + TIM1 + 0x2C, 4) & 0xFFFF;
    return s->mem[TIM1] & 1 && top ? (int64_t)top * s->tick / 64000 : s->tick / 16;
}

/* What is due by itself, and when the next such thing is. */
static void events(uc_engine *uc, pv_t *s)
{
    if (s->insns >= s->tick_at) {
        s->tick_at += s->tick;
        s->ms++;
        if ((s->scs[0x10] & 3) == 3) s->systick = s->check = 1;
    }
    uart_time(s);
    if (s->insns >= s->adc_at) {
        int64_t h = half_period(s);
        power(s, h / 1000.0 / s->tick);
        scan(uc, s);
        s->adc_at += h;
        s->passes++;
    }
    s->next = s->tick_at;
#define SOON(on, at) if ((on) && (at) < s->next) s->next = (at)
    SOON(1, s->adc_at);
    SOON(s->shift >= 0, s->tx_at);
    SOON(s->rx_n, s->rx_at);
}

/* ---- hooks */

static void on_block(uc_engine *uc, uint64_t addr, uint32_t size, void *ud)
{
    pv_t *s = ud;
    s->insns += size / 2;
    /* A task that gives up the processor counts on being stopped at the very instruction that enables interrupts again. */
    if (s->insns >= s->next && s->ms < s->end) events(uc, s);
    if (s->ms >= s->end || (s->check && !s->active && !masked(uc))) uc_emu_stop(uc);
}

static void on_intr(uc_engine *uc, uint32_t no, void *ud)
{
    ((pv_t *)ud)->event = 1;
    uc_emu_stop(uc);
}

int pv_attach(uc_engine *uc, pv_t *s)
{
    uc_hook h;
    uc_err e;

    if ((e = uc_mmio_map(uc, PERIPH, PERIPH_SIZE, io_read, NULL, io_write, NULL))) return e;
    if ((e = uc_mmio_map(uc, GPIO, GPIO_SIZE, gpio_read, NULL, gpio_write, NULL))) return e;
    if ((e = uc_mmio_map(uc, SCS, SCS_SIZE, scs_read, NULL, scs_write, NULL))) return e;
    if ((e = uc_mem_map_ptr(uc, FLASH, FLASH_SIZE, UC_PROT_READ | UC_PROT_EXEC, s->flash))) return e;
    if ((e = uc_hook_add(uc, &h, UC_HOOK_INTR, on_intr, s, 1, 0))) return e;
    return uc_hook_add(uc, &h, UC_HOOK_BLOCK, on_block, s, 1, 0);
}

/* ---- interrupts: one at a time, in the order of the firmware's priorities */

static int next_vector(pv_t *s)
{
    uint32_t on = get(s->scs + 0x100, 4), cr1 = get(s->mem + UART, 4), f = uart_flags(s);

    if (on >> DMA_IRQ & 1 && s->mem[DMA] & s->mem[DMA + 8] & 14) return 16 + DMA_IRQ;
    if (on >> UART_IRQ & 1 && (cr1 & f & (RXNE | TC | TXE) || (cr1 & RXNE && f & ORE))) return 16 + UART_IRQ;
    return s->systick ? SYSTICK : s->pendsv ? PENDSV : 0;
}

static int frame_regs[7] = {UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_R12, UC_ARM_REG_LR, UC_ARM_REG_XPSR};

static void frame(uc_engine *uc, uint32_t *f, int write)                                /* f: as on the stack, without the return address */
{
    uint32_t *at[7] = {f, f + 1, f + 2, f + 3, f + 4, f + 5, f + 7};
    if (write) uc_reg_write_batch(uc, frame_regs, (void *const *)at, 7);
    else uc_reg_read_batch(uc, frame_regs, (void **)at, 7);
}

static uc_err enter(uc_engine *uc, pv_t *s, int vector)
{
    uint32_t sp = rd(uc, UC_ARM_REG_SP), align = (sp - 32) & 4, f[8], to;
    uc_err e;

    frame(uc, f, 0);
    f[6] = s->pc & ~1u;
    f[7] = (f[7] & ~0x200u) | (align ? 0x200 : 0);
    sp -= 32 + align;
    if ((e = uc_mem_write(uc, sp, f, 32)) || (e = uc_mem_read(uc, get(s->scs + 0xD08, 4) + 4 * vector, &to, 4))) return e;
    if (s->on_psp) wr(uc, UC_ARM_REG_PSP, sp);                                          /* a task has its own stack, a handler the main one */
    else s->msp = sp;
    wr(uc, UC_ARM_REG_SP, s->msp);
    wr(uc, UC_ARM_REG_LR, s->on_psp ? 0xFFFFFFFD : 0xFFFFFFF9);
    s->pc = to;
    s->active = vector;
    if (vector == SYSTICK) s->systick = 0;
    if (vector == PENDSV) s->pendsv = 0;
    return UC_ERR_OK;
}

static uc_err leave(uc_engine *uc, pv_t *s)
{
    uint32_t sp, f[8];
    uc_err e;

    s->msp = rd(uc, UC_ARM_REG_SP);
    s->on_psp = s->pc >> 2 & 1;
    sp = s->on_psp ? rd(uc, UC_ARM_REG_PSP) : s->msp;
    if ((e = uc_mem_read(uc, sp, f, 32))) return e;
    sp += 32 + (f[7] & 0x200 ? 4 : 0);
    f[7] = (f[7] & ~0x200u) | 1u << 24;
    frame(uc, f, 1);
    if (!s->on_psp) s->msp = sp;
    wr(uc, UC_ARM_REG_SP, sp);
    s->pc = f[6];
    s->active = 0;
    s->check = 1;
    return UC_ERR_OK;
}

int pv_run(uc_engine *uc, pv_t *s, int ms)
{
    uc_err e;

    owner = s;
    s->end = s->ms + ms;
    while (s->ms < s->end && !s->reset) {
        if (s->check && !s->active && !masked(uc)) {
            int v = next_vector(s);
            s->check = 0;
            if (v && (e = enter(uc, s, v))) return e;
        }
        s->event = 0;
        e = uc_emu_start(uc, s->pc | 1, 0xFFFFFFFF, 0, 0);
        s->pc = rd(uc, UC_ARM_REG_PC);
        if (s->active && s->pc >= 0xFFFFFFE0) {
            if ((e = leave(uc, s))) return e;
        } else if ((e || s->event) && !s->reset) {
            return e ? e : UC_ERR_EXCEPTION;
        }
    }
    return UC_ERR_OK;
}
