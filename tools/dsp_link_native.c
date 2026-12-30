/* The peripherals of the 12000XP's DSP and the electrical side around them, for tools/dsp_link.py (class Dsp explains the model).
 *
 * Unicorn runs on `mem`, one uint16_t per word address, so everything here reads and writes it directly. */
#include <math.h>
#include <stdint.h>
#include <unicorn/unicorn.h>
#include <unicorn/c28x.h>

enum { WORDS = 0xC0000, NOWHERE = 0x3FFFFE, SCIB = 0x7210, PIEIER4 = 0xCE8, PIEIER7 = 0xCEE, PIEIER9 = 0xCF2, TCR2 = 0xC14,
       TBPRD = 0x4063, ETSEL = 0x40A4, GPIO_A = 0x7F00, GPIO_B = 0x7F08, RELAYS = 0x600, ADC = 0xC000,
       XTAL = 0x5D230, PLL = 0x5D216, DCC = 0x5E714, CAN = 0x48040, ECAP2 = 0x5240,
       GRID_EDGE = 0xD72, ADC_DONE = 0xDA4, INT9_VECTORS = 0xDC0,                      /* PIE 4.2, 7.3 and 9.1 */
       BYTE = 10 };                                                                     /* passes per serial byte (0.52 ms) */
enum { INT4 = 1 << 3, INT7 = 1 << 6, INT9 = 1 << 8, INT14 = 1 << 13, PIE_INTS = 0xFFF };
#define CLOCK 120e6
#define QUEUE 8192

/* Mirrored field for field by _State in dsp_link.py. */
typedef struct {
    double grid, hz, battery, bus, ntc1, ntc2, angle, out1, out2;
    int64_t ms, ticks, passes, missed, cycles, budget;
    int32_t tick, power, xtal, sending, wait, have, byte, tx_irq, rx_irq, edge;
    int32_t rx_first, rx_n, tx_n;
    int32_t tx_ms[QUEUE];
    uint8_t rx[QUEUE], tx[QUEUE];
    uint16_t *mem;
} dsp_t;

int state_size(void) { return sizeof(dsp_t); }

static uint32_t rd(uc_engine *uc, int r) { uint32_t v = 0; uc_reg_read(uc, r, &v); return v; }
static void wr(uc_engine *uc, int r, uint32_t v) { uc_reg_write(uc, r, &v); }
static void put32(dsp_t *s, uint32_t a, uint32_t v) { s->mem[a] = v; s->mem[a + 1] = v >> 16; }

/* ---- the memory map.  The peripheral registers are I/O pages, not memory hooks: with any of those Unicorn takes the slow path for
 * every access.  Data isn't executable for the same reason: a store to a page that may hold code has to look for it.  2K-word pages. */

enum { DATA = UC_PROT_READ | UC_PROT_WRITE, CODE = UC_PROT_ALL, IO = -1 };
static const struct { uint32_t base; int kind; } map[] = {
    {0, DATA}, {0x5000, IO}, {0x5800, DATA}, {0x7000, IO}, {0x8000, CODE}, {0xA000, DATA}, {0x48000, IO}, {0x48800, DATA},
    {0x5D000, IO}, {0x5D800, DATA}, {0x5E000, IO}, {0x5E800, DATA}, {0x80000, CODE}, {WORDS, 0} };

/* Before the DSP reads `a`: put the register's value in memory. */
static void on_read(dsp_t *s, uint32_t a, int size)
{
    if (a >= 0x7F00 && a < 0x7F40) {                    /* SET, CLEAR and TOGGLE read as 0: the code ORs into them */
        for (int i = 0; i < size / 2; i++) {
            if ((a + i & 7) >= 2) {
                s->mem[a + i] = 0;
            }
        }
        return;
    }
    switch (a) {
    case XTAL:                                          /* X1CNT: cleared, then counts to 0x7FF */
        s->xtal = s->xtal + 0x100 < 0x7FF ? s->xtal + 0x100 : 0x7FF;
        put32(s, a, (uint16_t)s->xtal);
        break;
    case PLL: s->mem[a] = 1; break;                     /* locked */
    case DCC: s->mem[a] = 2; break;                     /* clock comparator: done, no error */
    case CAN: put32(s, a, 0x25); break;                 /* CAN-A RAM init done */
    case SCIB + 4: s->mem[a] = (s->mem[a] & 3) | (s->sending ? 0 : 0xC0); break;
    case SCIB + 5: s->mem[a] = s->have ? 0x40 : 0; break;
    case SCIB + 7: s->mem[a] = s->byte; s->have = 0; break;
    case 0x5200: case ECAP2: case 0x5280: put32(s, a, s->cycles); break;                /* the captures' counters */
    }
}

/* Before the DSP writes `v` to `a`: what else that does. */
static void on_write(dsp_t *s, uint32_t a, int size, uint32_t v)
{
    if (a >= 0x7F00 && a < 0x7F40) {
        for (int i = 0; i < size / 2; i++) {
            uint32_t r = a + i & 7, bits = v >> 16 * i & 0xFFFF;
            uint16_t *data = &s->mem[(a + i & ~7u) + (r & 1)];
            if (r == 2 || r == 3) *data |= bits;
            if (r == 4 || r == 5) *data &= ~bits;
        }
    } else if (a == XTAL + 1) {
        if (v & 1) s->xtal = -0x100;
    } else if (a == SCIB + 9) {
        if (s->tx_n < QUEUE) {
            s->tx_ms[s->tx_n] = s->ms;
            s->tx[s->tx_n++] = v;
        }
        s->sending = BYTE;
    } else if (a == 0x5218 || a == ECAP2 + 0x18 || a == 0x5298) {                       /* ECCLR clears ECFLG */
        s->mem[a - 1] &= ~v;
    }
}

/* Counts words, not instructions: Unicorn's own count makes every instruction call back. */
static void on_block(uc_engine *uc, uint64_t addr, uint32_t size, void *ud)
{
    dsp_t *s = ud;

    if ((s->budget -= size / 2) < 0) {
        uc_emu_stop(uc);
    }
}

static dsp_t *owner;                                    /* one DSP per process runs at a time: set by dsp_run */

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
    uc_hook h;
    uc_err e = uc_hook_add(uc, &h, UC_HOOK_BLOCK, on_block, s, 1, 0);

    for (int i = 0; !e && map[i].base < WORDS; i++) {
        uint64_t at = 2 * (uint64_t)map[i].base, size = 2 * (uint64_t)map[i + 1].base - at;
        void *base = (void *)(uintptr_t)map[i].base;
        e = map[i].kind == IO ? uc_mmio_map(uc, at, size, io_read, base, io_write, base)
                              : uc_mem_map_ptr(uc, at, size, map[i].kind, s->mem + map[i].base);
    }
    return e;
}

/* ---- the electrical side */

/* The two output legs: the grid through the relays, or the inverter's average voltage through its filter. */
static void output(dsp_t *s, int period)
{
    static const int pwm[2] = {0x4000, 0x4100};
    double v, *out[2] = {&s->out1, &s->out2};

    if (s->mem[GPIO_B + 1] & RELAYS) {
        v = s->grid * sqrt(0.5) * sin(2 * M_PI * s->angle);
        s->out1 = -v;
        s->out2 = v;
        return;
    }
    for (int i = 0; i < 2; i++) {
        uint16_t *p = s->mem + pwm[i];
        v = (s->mem[0xB22A] & 1) && !(p[0x49] & 15) ? (2.0 * p[0x6B] / period - 1) * s->bus / 2 : 0;
        *out[i] += 0.4 * (v - *out[i]);
    }
}

/* Eight results each of ADC A, B and C, twice, as the DMA leaves them.  Eight inputs go through a 4-way switch on two pins. */
static void adc(dsp_t *s)
{
    uint16_t x = s->mem[GPIO_B + 1];
    int way = (x >> 11 & 1) * 2 + (x >> 13 & 1);
    double k = 10240.0 / 0x8D2, bus = s->bus * 10240 / 0x538;                           /* counts per V, AC and DC bus */
    double line = s->grid * sqrt(2) * k * sin(2 * M_PI * s->angle), o1 = s->out1 * k, o2 = s->out2 * k;
    double in[3][8];
    double *a = in[0], *b = in[1], *c = in[2];

    for (int i = 0; i < 24; i++) in[i / 8][i % 8] = 2048;                               /* the current sensors: no current */
    a[1] = 2040 + o2 - o1;
    a[2] = b[2] = bus / 2;
    b[3] = bus;
    a[4] = s->battery * 102400 / 0x6C4;
    b[0] = 2040 + o2;
    c[1] = 2040 + o1;
    c[6] = 2040 + line;
    switch (way) {
    case 0: a[6] = s->ntc2; b[1] = 2040 + o2 - o1; break;
    case 1: a[6] = 2048 - line / 2; b[6] = 2040 + line / 2; break;
    case 2:
        a[6] = 2048 + o1; b[6] = 2048 + o2;
        b[1] = s->battery * 6.013 * 10240 / 0x538;                                      /* the bus seen from the battery's converter */
        a[5] = c[5] = 0; b[7] = s->ntc1; break;
    case 3: b[1] = 0; break;
    }
    for (int i = 0; i < 24; i++) {
        double v = in[i / 8][i % 8] + 0.5;
        int at = ADC + i / 8 * 16 + i % 8;
        s->mem[at] = s->mem[at + 8] = v < 0 ? 0 : v > 4095 ? 4095 : (int)v;
    }
}

/* ---- time */

static uc_err go(uc_engine *uc, dsp_t *s, int n)
{
    s->budget = n;
    return uc_emu_start(uc, 2 * (uint64_t)rd(uc, UC_C28X_REG_PC), 2 * NOWHERE, 0, 0);
}

static void raise(uc_engine *uc, int bits, uint32_t vector)
{
    if (vector) wr(uc, UC_C28X_REG_PIEVECT, vector);
    wr(uc, UC_C28X_REG_IFR, rd(uc, UC_C28X_REG_IFR) | bits);
}

/* One PWM period: the fast loop's ADC interrupt, then whichever other interrupt is due.  PIE takes one at a time. */
static uc_err pass(uc_engine *uc, dsp_t *s)
{
    uint16_t *m = s->mem;
    int period = m[TBPRD], sampling, n;
    double old = s->angle;
    uc_err e;

    if (period <= 2000 || period >= 5000) period = 3125;
    s->cycles += 2 * period;
    if ((int64_t)(s->cycles / CLOCK * 1000) != s->ms) {
        s->ms++;
        m[GPIO_A] |= 0x400;                                                             /* two hardware fault inputs, high = no fault */
        m[GPIO_B] |= 4;
        if (m[TCR2] & 0x4000) {                                                         /* timer 2's interrupt is on */
            raise(uc, INT14, 0);
            s->ticks++;
        }
    }
    sampling = s->power && m[ETSEL] & 0x800;
    s->angle += s->hz * 2 * period / CLOCK;
    for (int up = 0; up < 2; up++) {                                                    /* falling and rising zero crossing: CAP2, CAP1 */
        double at = up ? 1 : 0.5;
        if (old < at && at <= s->angle && sampling && s->grid > 40) {
            put32(s, ECAP2 + (up ? 4 : 6), s->cycles - (int64_t)((s->angle - at) / s->hz * CLOCK));
            m[ECAP2 + 0x17] = up ? 3 : 5;
            s->edge = 1;
        }
    }
    s->angle -= floor(s->angle);
    if (s->sending && !--s->sending) s->tx_irq = 1;
    if (s->wait) s->wait--;
    if (s->rx_n && !s->have && !s->wait) {
        s->byte = s->rx[s->rx_first];
        s->rx_first = (s->rx_first + 1) % QUEUE;
        s->rx_n--;
        s->have = s->rx_irq = 1;
        s->wait = BYTE;
    }
    if (sampling) {
        output(s, period);
        if (m[PIEIER7] & 4) {
            adc(s);
            if (rd(uc, UC_C28X_REG_IFR) & PIE_INTS) {
                s->missed++;
            } else {
                raise(uc, INT7, ADC_DONE);
                s->passes++;
            }
        }
    }
    n = (int)(s->tick * 2.0 * period * 1000 / CLOCK);
    if (s->edge || s->rx_irq || s->tx_irq) {
        if ((e = go(uc, s, n / 2))) return e;
        n -= n / 2;
        if (!(rd(uc, UC_C28X_REG_IFR) & PIE_INTS)) {
            if (s->edge && m[PIEIER4] & 2) {
                raise(uc, INT4, GRID_EDGE);
                s->edge = 0;
            } else if (s->rx_irq && m[PIEIER9] & 4) {
                raise(uc, INT9, INT9_VECTORS + 4);
                s->rx_irq = 0;
            } else if (s->tx_irq && m[SCIB + 4] & 1 && m[PIEIER9] & 8) {
                raise(uc, INT9, INT9_VECTORS + 6);
                s->tx_irq = 0;
            }
        }
    }
    return go(uc, s, n);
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
