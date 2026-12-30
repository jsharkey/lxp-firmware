/* The peripherals of the 12000XP's DSP and the electrical side around them, for tools/dsp_link.py (class Dsp explains the model).
 *
 * Unicorn runs on `mem`, one uint16_t per word address, so everything here reads and writes it directly. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <unicorn/unicorn.h>
#include <unicorn/c28x.h>

enum { WORDS = 0xC0000, NOWHERE = 0x3FFFFE, SCIA = 0x7200, SCIB = 0x7210, PIEIER1 = 0xCE2, PIEIER4 = 0xCE8, PIEIER7 = 0xCEE, PIEIER9 = 0xCF2, TCR2 = 0xC14,
       TBPRD = 0x4063, ETSEL = 0x40A4, GPIO_A = 0x7F00, GPIO_B = 0x7F08, RELAYS = 0x600, ADC = 0xC000,
       XTAL = 0x5D230, PLL = 0x5D216, DCC = 0x5E714, CAN = 0x48000, ECAP1 = 0x5200, ECAP2 = 0x5240, GPIO_B_DIR = 0x7C4A,
       TRIGGER = 0xD46, SYNC_EDGE = 0xD70, GRID_EDGE = 0xD72, ADC_DONE = 0xDA4, INT9_VECTORS = 0xDC0,                      /* PIE 1.4, 4.1, 4.2, 7.3, 9.1 */
       BYTE = 10, CONSOLE_BYTE = 20,                                                    /* passes per serial byte (0.52 and 1.04 ms) */
       FRAME = 36000 };                                                                 /* cycles per CAN frame: about 150 bits at 500 kbit/s */
enum { INT1 = 1, INT4 = 1 << 3, INT7 = 1 << 6, INT9 = 1 << 8, INT14 = 1 << 13, PIE_INTS = 0xFFF };
#define CLOCK 120e6
#define QUEUE 8192
#define LOG 4096
#define UNITS 16

/* One CAN message object: the arbitration, mask and control words as the interface registers hold them, and the data. */
typedef struct { uint32_t arb, mask, ctl; uint8_t data[8]; } object_t;
enum { VALID = 1u << 31, TRANSMIT = 1 << 29, ID = 0x1FFFFFFF,                             /* arbitration */
       NEW = 1 << 15, LOST = 1 << 14, PENDING = 1 << 13, USE_MASK = 1 << 12, TX_INT = 1 << 11, RX_INT = 1 << 10, REQUEST = 1 << 8 };

/* The parallel cable's three wires: any unit pulls one low, all read it.  Bits of 0x7F08-9 as one 32-bit word (GPIO32-63). */
enum { HOST, SYNC, SWITCH, WIRES };                     /* `plugged` has bit 1 << wire for each, and 1 << WIRES for CAN */
static const uint32_t drives[WIRES] = {1u << 15, 1u << 22, 1u << 20}, reads[WIRES] = {1u << 18, 1u << 21, 1u << 19};

/* Mirrored field for field by _State in dsp_link.py. */
typedef struct {
    double grid, hz, battery, bus, ntc1, ntc2, angle, out1, out2, current;
    int64_t ms, ticks, passes, missed, cycles, budget;
    int32_t tick, power, xtal, sending, wait, have, byte, tx_irq, rx_irq, edge;
    int32_t rx_first, rx_n, tx_n;
    int32_t tx_ms[QUEUE];
    uint8_t rx[QUEUE], tx[QUEUE];
    int64_t sync_at;                                    /* when it last pulled SYNC low, in cycles */
    int32_t plugged, can_flag, can_lost, sync_edge, switch_edge;
    object_t object[33];                                /* 1-32 */
    int32_t text_rx_n, text_rx_first, text_tx_n, text_wait, text_sending, text_tx_irq;
    uint8_t text_rx[80], text_tx[QUEUE];
    uint16_t *mem;
} dsp_t;

/* The parallel cable. Mirrored by _Cable in parallel_link.py. */
typedef struct {
    int64_t busy_until;                                 /* a frame is on the bus until then, 0 = idle */
    int32_t sender, sender_object, frames;
    object_t frame;
    int64_t log_at[LOG];
    uint32_t log_id[LOG];
    int32_t log_from[LOG];
    uint8_t log_data[LOG][8];
} cable_t;

int state_size(void) { return sizeof(dsp_t); }
int cable_size(void) { return sizeof(cable_t); }

static dsp_t **units, *owner;                           /* on the cable; the one that runs, for the I/O callbacks */
static int unit_n;

static uint32_t rd(uc_engine *uc, int r) { uint32_t v = 0; uc_reg_read(uc, r, &v); return v; }
static void wr(uc_engine *uc, int r, uint32_t v) { uc_reg_write(uc, r, &v); }
static void put32(dsp_t *s, uint32_t a, uint32_t v) { s->mem[a] = v; s->mem[a + 1] = v >> 16; }

/* ---- the memory map.  The peripheral registers are I/O pages, not memory hooks: with any of those Unicorn takes the slow path for
 * every access.  Data isn't executable for the same reason: a store to a page that may hold code has to look for it.  2K-word pages. */

enum { DATA = UC_PROT_READ | UC_PROT_WRITE, CODE = UC_PROT_ALL, IO = -1 };
static const struct { uint32_t base; int kind; } map[] = {
    {0, DATA}, {0x5000, IO}, {0x5800, DATA}, {0x7000, IO}, {0x8000, CODE}, {0xA000, DATA}, {0x48000, IO}, {0x48800, DATA},
    {0x5D000, IO}, {0x5D800, DATA}, {0x5E000, IO}, {0x5E800, DATA}, {0x80000, CODE}, {WORDS, 0} };

/* ---- CAN-A.  Its registers are 32 bits wide at every fourth address; the data bytes have an address each. */

/* The lowest object with an interrupt pending, 0 = none. */
static int can_pending(dsp_t *s)
{
    for (int i = 1; i <= 32; i++) {
        if (s->object[i].ctl & PENDING) return i;
    }
    return 0;
}

/* Interface 1 or 2 (`at`) copies between its registers and object `v & 0xFF`. */
static void can_command(dsp_t *s, uint32_t at, uint32_t v)
{
    uint16_t *m = s->mem + at;
    int n = v & 0xFF;
    object_t *o = s->object + n;

    if (n < 1 || n > 32) return;
    if (v & 1 << 23) {                                                                  /* registers to object */
        if (v & 1 << 22) o->mask = m[4] | (uint32_t)m[5] << 16;
        if (v & 1 << 21) o->arb = m[8] | (uint32_t)m[9] << 16;
        if (v & 1 << 20) o->ctl = m[12];
        for (int i = 0; i < 8; i++) {
            if (v & 1 << (i < 4 ? 17 : 16)) o->data[i] = m[16 + i];
        }
        if (v & 1 << 18) o->ctl |= REQUEST | NEW;
        if (v & 1 << 19) o->ctl &= ~PENDING;
        return;
    }
    if (v & 1 << 22) put32(s, at + 4, o->mask);
    if (v & 1 << 21) put32(s, at + 8, o->arb);
    if (v & 1 << 20) put32(s, at + 12, o->ctl);
    for (int i = 0; i < 8; i++) {
        if (v & 1 << (i < 4 ? 17 : 16)) m[16 + i] = o->data[i];
    }
    if (v & 1 << 19) o->ctl &= ~PENDING;
    if (v & 1 << 18) o->ctl &= ~NEW;
}

/* A frame from the bus.  The first object that matches takes it, whether or not the last one was read. */
static void can_receive(dsp_t *s, const object_t *f)
{
    for (int i = 1; i <= 32; i++) {
        object_t *o = s->object + i;
        uint32_t mask = o->ctl & USE_MASK ? o->mask & ID : ID;

        if (!(o->arb & VALID) || o->arb & TRANSMIT || (o->arb ^ f->arb) & mask) continue;
        if (o->ctl & NEW) {
            o->ctl |= LOST;
            s->can_lost++;
        }
        o->arb = (o->arb & ~ID) | (f->arb & ID);
        memcpy(o->data, f->data, 8);
        o->ctl = (o->ctl & ~0xFu) | (f->ctl & 0xF) | NEW | (o->ctl & RX_INT ? PENDING : 0);     /* with the frame's length */
        return;
    }
}

static int can_on(dsp_t *s) { return s->plugged & 1 << WIRES && s->mem[CAN] && !(s->mem[CAN] & 1); }

/* End the frame on the bus, start the next: the lowest identifier wins, and of one unit the lowest object.  A frame nobody else is there to
 * acknowledge is sent again and again. */
static void can_bus(cable_t *c, int64_t now)
{
    uint32_t best = ~0u;

    if (c->busy_until) {
        dsp_t *from = units[c->sender];
        int heard = 0;

        if (now < c->busy_until) return;
        for (int i = 0; i < unit_n && can_on(from); i++) {
            if (i != c->sender && can_on(units[i])) {
                can_receive(units[i], &c->frame);
                heard = 1;
            }
        }
        if (heard) {
            object_t *o = from->object + c->sender_object;
            int at = c->frames++ % LOG;

            o->ctl &= ~(REQUEST | NEW);
            if (o->ctl & TX_INT) o->ctl |= PENDING;
            c->log_at[at] = c->busy_until;
            c->log_id[at] = c->frame.arb & ID;
            c->log_from[at] = c->sender;
            memcpy(c->log_data[at], c->frame.data, 8);
        }
        c->busy_until = 0;
    }
    for (int i = 0; i < unit_n; i++) {
        for (int n = 1; n <= 32 && can_on(units[i]); n++) {
            object_t *o = units[i]->object + n;

            if (o->arb & VALID && o->arb & TRANSMIT && o->ctl & REQUEST) {
                if ((o->arb & ID) < best) {
                    best = o->arb & ID;
                    c->sender = i;
                    c->sender_object = n;
                    c->frame = *o;
                    c->busy_until = now + FRAME;
                }
                break;
            }
        }
    }
}

/* ---- the three wires */

static int pulls(const dsp_t *s, int wire)
{
    uint32_t dir = s->mem[GPIO_B_DIR] | (uint32_t)s->mem[GPIO_B_DIR + 1] << 16, out = s->mem[GPIO_B] | (uint32_t)s->mem[GPIO_B + 1] << 16;

    return dir & drives[wire] && !(out & drives[wire]);
}

/* What this unit reads, and the falling edges of SYNC (timed by eCAP1) and SWITCH (external interrupt 1). */
static void wires(dsp_t *s)
{
    uint32_t in = s->mem[GPIO_B] | (uint32_t)s->mem[GPIO_B + 1] << 16, was = in;
    int64_t at = 0;

    for (int w = 0; w < WIRES; w++) {
        int low = pulls(s, w);

        if (low && w == SYNC) at = s->sync_at;
        for (int i = 0; i < unit_n && s->plugged & 1 << w; i++) {
            if (units[i] != s && units[i]->plugged & 1 << w && pulls(units[i], w)) {
                if (w == SYNC && (!low || units[i]->sync_at < at)) at = units[i]->sync_at;
                low = 1;
            }
        }
        in = low ? in & ~reads[w] : in | reads[w];
    }
    put32(s, GPIO_B, in);
    if (was & ~in & reads[SYNC]) {
        put32(s, ECAP1 + 4, at);
        s->sync_edge = 1;
    }
    if (was & ~in & reads[SWITCH]) s->switch_edge = 1;
}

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
    case CAN + 0x10: put32(s, a, (uint32_t)can_pending(s) << 16); break;                /* the object behind the interrupt, on line 1 */
    case CAN + 0x40: put32(s, a, 0x25); break;          /* CAN-A RAM init done */
    case SCIA + 4: s->mem[a] = (s->mem[a] & 3) | (s->text_sending ? 0 : 0xC0); break;
    case SCIA + 5: s->mem[a] = s->text_rx_n ? 0x40 : 0; break;
    case SCIA + 7:
        if (s->text_rx_n) {
            s->mem[a] = s->text_rx[s->text_rx_first++];
            s->text_rx_n--;
        }
        break;
    case SCIB + 4: s->mem[a] = (s->mem[a] & 3) | (s->sending ? 0 : 0xC0); break;
    case SCIB + 5: s->mem[a] = s->have ? 0x40 : 0; break;
    case SCIB + 7: s->mem[a] = s->byte; s->have = 0; break;
    case ECAP1: case ECAP2: case 0x5280: put32(s, a, s->cycles); break;                /* the captures' counters */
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
            if (r == 4 || r == 5) {
                if (a + i == GPIO_B + 5 && *data & bits & drives[SYNC] >> 16) s->sync_at = s->cycles;
                *data &= ~bits;
            }
        }
    } else if (a == XTAL + 1) {
        if (v & 1) s->xtal = -0x100;
    } else if (a == SCIB + 9) {
        if (s->tx_n < QUEUE) {
            s->tx_ms[s->tx_n] = s->ms;
            s->tx[s->tx_n++] = v;
        }
        s->sending = BYTE;
    } else if (a == SCIA + 9) {
        if (s->text_tx_n < QUEUE) s->text_tx[s->text_tx_n++] = v;
        s->text_sending = CONSOLE_BYTE;
    } else if ((a == CAN + 0x100 || a == CAN + 0x120) && size == 4) {
        can_command(s, a, v);
    } else if (a == CAN + 0x58) {
        if (v & 2) s->can_flag = 0;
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
        v = !(p[0x49] & 15) ? (2.0 * p[0x6B] / period - 1) * s->bus / 2 : 0;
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
    c[3] += s->current / 6.013 * 14.2;                                                  /* but the battery converter's, on its high side */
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
    int period = m[TBPRD], sampling, n, can, text;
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
    if (s->text_sending && !--s->text_sending) s->text_tx_irq = 1;
    if (s->text_wait) s->text_wait--;
    wires(s);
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
    can = !s->can_flag && m[PIEIER9] & 0x20 && m[CAN + 1] & 2 && m[CAN + 0x50] & 2 && can_pending(s);
    text = s->text_rx_n && !s->text_wait;
    if (s->edge || s->rx_irq || s->tx_irq || s->sync_edge || s->switch_edge || can || text || s->text_tx_irq) {
        if ((e = go(uc, s, n / 2))) return e;
        n -= n / 2;
        if (!(rd(uc, UC_C28X_REG_IFR) & PIE_INTS)) {
            if (s->switch_edge && m[PIEIER1] & 8) {
                raise(uc, INT1, TRIGGER);
                s->switch_edge = 0;
            } else if (s->sync_edge && m[PIEIER4] & 1) {
                raise(uc, INT4, SYNC_EDGE);
                s->sync_edge = 0;
            } else if (s->edge && m[PIEIER4] & 2) {
                raise(uc, INT4, GRID_EDGE);
                s->edge = 0;
            } else if (s->rx_irq && m[PIEIER9] & 4) {
                raise(uc, INT9, INT9_VECTORS + 4);
                s->rx_irq = 0;
            } else if (s->tx_irq && m[SCIB + 4] & 1 && m[PIEIER9] & 8) {
                raise(uc, INT9, INT9_VECTORS + 6);
                s->tx_irq = 0;
            } else if (can) {
                raise(uc, INT9, INT9_VECTORS + 10);
                s->can_flag = 1;
            } else if (text && m[PIEIER9] & 1) {
                raise(uc, INT9, INT9_VECTORS);
                s->text_wait = CONSOLE_BYTE;
            } else if (s->text_tx_irq && m[SCIA + 4] & 1 && m[PIEIER9] & 2) {
                raise(uc, INT9, INT9_VECTORS + 2);
                s->text_tx_irq = 0;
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
    unit_n = 0;
    while (s->ms < end && !(e = pass(uc, s))) {
    }
    return e;
}

int dsp_passes(uc_engine *uc, dsp_t *s, int n)
{
    uc_err e = UC_ERR_OK;

    owner = s;
    unit_n = 0;
    while (n-- > 0 && !(e = pass(uc, s))) {
    }
    return e;
}

/* `n` units on one parallel cable, each for `ms` more of its own milliseconds.  The one that is furthest behind runs next, for one PWM period. */
uc_err cable_run(uc_engine **uc, dsp_t **s, int n, cable_t *c, int ms, int *failed)
{
    int64_t end[UNITS];
    uc_err e = UC_ERR_OK;

    for (int i = 0; i < n; i++) end[i] = s[i]->ms + ms;
    units = s;
    unit_n = n;
    for (;;) {
        int next = -1;

        for (int i = 0; i < n; i++) {
            if (s[i]->ms < end[i] && (next < 0 || s[i]->cycles < s[next]->cycles)) next = i;
        }
        if (next < 0) break;
        can_bus(c, s[next]->cycles);
        owner = s[next];
        if ((e = pass(uc[next], owner))) {
            *failed = next;
            break;
        }
    }
    unit_n = 0;
    return e;
}
