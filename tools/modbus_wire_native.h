/* The UARTs, CAN1 and the clock of tools/modbus_wire.py in C, for arm_sim_native.c, which includes this. A port of the classes Port, Can and Wire
 * there, method by method; the Python stays the reference, and both must give the same machine (tests/test_idle_skip_factory_only.py). */

enum { WIRE_PORTS = 5, WIRE_QUEUE = 4096, CAN_QUEUE = 1024, CAN_ALL = 0x40006400, CAN_LAST = 0x40006BFF, FLASH_STATUS = 0x4002200C };
enum { CAN_MSR = 4, CAN_TSR = 8, CAN_RF = 0x0C, CAN_IER = 0x14, CAN_MAIL = 0x180, CAN_FIFO = 0x1B0, CAN_FILTER = 0x200, CAN_FRAMES = 4 };
enum { UART_RXNE = 0x20, UART_TC = 0x40, UART_TXE = 0x80 };

/* Mirrored by _Port, _Frame, _Can and _Wire in modbus_wire.py. Its lists rx and tx are copied in and out around each run. */
typedef struct {
    double credit, room, speed;
    int32_t ready, tc, late, irq, rx_n, rx_used, tx_n;
    uint32_t base;
    uint8_t rx[WIRE_QUEUE], tx[WIRE_QUEUE];
    int64_t tx_at[WIRE_QUEUE];
    struct wire *w;
} port_t;
typedef struct { uint32_t id; int32_t len; uint8_t data[8]; int64_t at; } can_frame_t;
typedef struct {
    int32_t on, connected, lost, bad_filter, rx_n, rx_used, tx_n;
    uint32_t done;
    int32_t fifo_n[2], mail_on[3];
    can_frame_t fifo[2][3], mail[3], rx[CAN_QUEUE], tx[CAN_QUEUE];
} can_t;
typedef struct wire {
    int64_t ticks, stop;                                                                /* stop: end the run at this tick */
    double ms, baud;
    uint32_t irqs[4];                                                                   /* enabled in the interrupt controller */
    int32_t timer, beats;
    state_t *s;
    port_t port[WIRE_PORTS];
    can_t can;
} wire_t;

int wire_size(void) { return sizeof(wire_t); }

static uint32_t wget(wire_t *w, uint32_t a) { return reg_now(w->s, a); }
static void wput(wire_t *w, uint32_t a, uint32_t v)
{
    touch(w->s, a);
    memcpy(reg(w->s, a), &v, 4);
}
static int wire_irq(const wire_t *w, int irq) { return irq < 128 && w->irqs[irq / 32] >> irq % 32 & 1; }

/* ArmSim.pend_irq */
static void pend_irq(state_t *s, int vector)
{
    for (int i = 0; i < s->n_irq; i++) {
        if (s->irq[i] == vector) return;
    }
    if (s->n_irq < MAX_IRQ) s->irq[s->n_irq++] = vector;
}

/* ---- Port */

static void port_pend(port_t *p)
{
    uint32_t c = wget(p->w, p->base + 12);

    if (!wire_irq(p->w, p->irq)) return;
    if ((p->ready && c & 0x20) || (c & 0x80 && p->room >= 1) || (c & 0x40 && (p->tc || p->late))) pend_irq(p->w->s, 16 + p->irq);
}

static void port_sr(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    port_t *p = ud;

    if (p->late && !p->tc) {
        p->w->s->idle->dirty = 1;
        p->tc = 1;
        p->late = 0;
    }
    wput(p->w, p->base, (p->room >= 1 ? UART_TXE : 0) | (p->tc ? UART_TC : 0) | (p->ready ? UART_RXNE : 0));
}

static void port_clear(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    if (v & UART_TC) return;
    ((port_t *)ud)->tc = 0;
    port_pend(ud);
}

static void port_dr(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    port_t *p = ud;

    if (!p->ready) return;
    p->w->s->idle->dirty = 1;
    wput(p->w, p->base + 4, p->rx[p->rx_used++]);
    p->ready--;
    port_pend(p);
}

static void port_out(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    port_t *p = ud;

    if (p->tx_n < WIRE_QUEUE) {
        p->tx_at[p->tx_n] = p->w->ticks;
        p->tx[p->tx_n++] = v;
    }
    p->room -= 1;
    if ((wget(p->w, p->base + 12) & 0xC0) == 0x40 && !p->w->s->exc_depth) p->room = 0;
    p->tc = p->late = p->room >= 1;
    port_pend(p);
}

static void port_cr1(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    port_t *p = ud;
    if (wire_irq(p->w, p->irq) && ((v & 0x80 && p->room >= 1) || (v & 0x40 && p->tc))) pend_irq(p->w->s, 16 + p->irq);
}

static void port_tick(port_t *p)
{
    double per = p->w->ms * p->w->baud * p->speed / 10000;

    if (p->room < 1 && 1 <= p->room + per) p->tc = 1;
    p->room = p->room + per < per + 1 ? p->room + per : per + 1;
    if (p->rx_n - p->rx_used > p->ready) {
        p->credit += per;
        while (p->credit >= 1 && p->ready < p->rx_n - p->rx_used) {
            p->credit -= 1;
            p->ready++;
        }
    } else p->credit = 0;
    port_pend(p);
}

/* ---- Can */

static uint32_t can_get(wire_t *w, uint32_t off) { return wget(w, CAN_ALL + off); }
static void can_put(wire_t *w, uint32_t off, uint32_t v) { wput(w, CAN_ALL + off, v); }
static uint32_t can_word(uint32_t id) { return id > 0x7FF ? id << 3 | 4 : id << 21; }

static void can_pend(wire_t *w)
{
    if (w->can.fifo_n[0] && can_get(w, CAN_IER) & 2 && wire_irq(w, 20)) pend_irq(w->s, 36);
    if (w->can.fifo_n[1] && can_get(w, CAN_IER) & 0x10 && wire_irq(w, 21)) pend_irq(w->s, 37);
}

static void can_read(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    wire_t *w = ud;
    can_t *c = &w->can;
    uint32_t off = (a - CAN_ALL) & ~3u;

    if (off == CAN_MSR) can_put(w, off, 0xC00 | (can_get(w, 0) & 3));
    else if (off == CAN_TSR) can_put(w, off, c->done | !c->mail_on[0] << 26 | !c->mail_on[1] << 27 | !c->mail_on[2] << 28);
    else if (off == CAN_RF || off == CAN_RF + 4) can_put(w, off, c->fifo_n[(off - CAN_RF) / 4]);
    else if (off >= CAN_MAIL && off < CAN_FIFO && !(off & 15)) can_put(w, off, (can_get(w, off) & ~1u) | c->mail_on[(off - CAN_MAIL) / 16]);
    else if (off >= CAN_FIFO && off < CAN_FIFO + 32 && c->fifo_n[(off - CAN_FIFO) / 16]) {
        can_frame_t *f = c->fifo[(off - CAN_FIFO) / 16];
        uint32_t d[2];
        memcpy(d, f->data, 8);
        off &= ~15u;
        can_put(w, off, can_word(f->id));
        can_put(w, off + 4, f->len);
        can_put(w, off + 8, d[0]);
        can_put(w, off + 12, d[1]);
    }
}

static void can_write(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t value, void *ud)
{
    wire_t *w = ud;
    can_t *c = &w->can;
    uint32_t off = (a - CAN_ALL) & ~3u, v = (uint32_t)value << 8 * (a & 3);

    if (off == CAN_TSR) c->done &= ~v;
    else if (off == CAN_RF || off == CAN_RF + 4) {
        int n = (off - CAN_RF) / 4;
        if (v & 0x20 && c->fifo_n[n]) {
            memmove(c->fifo[n], c->fifo[n] + 1, --c->fifo_n[n] * sizeof(can_frame_t));
            can_pend(w);
        }
    } else if (off >= CAN_MAIL && off < CAN_FIFO && !(off & 15) && v & 1) {
        int n = (off - CAN_MAIL) / 16;
        uint32_t tir = size == 4 ? v : (can_get(w, off) & ~0xFFFFu) | v, len = can_get(w, off + 4) & 15, d[2] = {can_get(w, off + 8), can_get(w, off + 12)};
        can_frame_t *f = &c->mail[n];
        memset(f, 0, sizeof *f);
        f->id = tir & 4 ? tir >> 3 : tir >> 21;
        f->len = len < 8 ? len : 8;
        memcpy(f->data, d, f->len);
        c->mail_on[n] = 1;
    }
}

/* The FIFO that the acceptance filters choose for this identifier, or -1. */
static int can_match(wire_t *w, uint32_t id)
{
#define FILTER(x) can_get(w, CAN_FILTER + (x))
    for (int n = 0; n < 28; n++) {
        if (!(FILTER(0x1C) >> n & 1)) continue;
        if (FILTER(4) >> n & 1 || !(FILTER(0x0C) >> n & 1)) {                           /* not one 32-bit mask: Python raises it */
            w->can.bad_filter = n + 1;
            w->s->abort = 1;
            return -1;
        }
        if (!((can_word(id) ^ FILTER(0x40 + 8 * n)) & FILTER(0x44 + 8 * n))) return FILTER(0x14) >> n & 1;
    }
    return -1;
}

static void can_tick(wire_t *w)
{
    can_t *c = &w->can;

    if (can_get(w, 0) & 3 || !c->connected) {
        c->rx_used = c->rx_n;
        return;
    }
    for (int i = 0; i < 3; i++) {
        if (!c->mail_on[i]) continue;
        if (c->tx_n < CAN_QUEUE) {
            c->tx[c->tx_n] = c->mail[i];
            c->tx[c->tx_n++].at = w->ticks;
        }
        c->done |= 3u << 8 * i;
        c->mail_on[i] = 0;
    }
    for (int i = 0; i < CAN_FRAMES && c->rx_used < c->rx_n; i++, c->rx_used++) {
        int n = can_match(w, c->rx[c->rx_used].id);
        if (n >= 0 && c->fifo_n[n] < 3) c->fifo[n][c->fifo_n[n]++] = c->rx[c->rx_used];
        else if (n >= 0) c->lost++;
    }
    can_pend(w);
}

/* ---- Wire */

static void no_can(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    uint32_t r = a & ~3u;
    wput(ud, r, r == CAN_ALL + CAN_RF || r == CAN_ALL + CAN_RF + 4 ? 0 : 0xFFFFFFFF);
}

static void flash_status(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud) { wput(ud, FLASH_STATUS, 0x20); }

static void wire_iser(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    for (int i = 0; i < 8 * size; i++) {
        int irq = (a - 0xE000E100u) * 8 + i;
        if (v >> i & 1 && irq < 128) ((wire_t *)ud)->irqs[irq / 32] |= 1u << irq % 32;
    }
}

static void wire_beat(uc_engine *uc, uint64_t a, uint32_t size, void *ud)
{
    wire_t *w = ud;
    if (--w->beats > 0) pend_irq(w->s, 16 + w->timer);
}

static void wire_tick(uc_engine *uc, uint64_t a, uint32_t size, void *ud)
{
    wire_t *w = ud;

    if (++w->ticks == w->stop) w->s->run_end = w->s->insns;
    if (w->timer && wire_irq(w, w->timer)) {
        w->beats = 5;
        pend_irq(w->s, 16 + w->timer);
    }
    for (int i = 0; i < WIRE_PORTS; i++) port_tick(&w->port[i]);
    if (w->can.on) can_tick(w);
}

/* The hooks that Wire.__init__ and its ports add, in the same order. `tick`, `beat`: the SysTick's and the timer's handler. */
int wire_attach_bus(uc_engine *uc, wire_t *w)
{
    uc_err e = w->can.on ? 0 : add(uc, w->s, UC_HOOK_MEM_READ, no_can, w, CAN_ALL, CAN_LAST);
    return e ? e : add(uc, w->s, UC_HOOK_MEM_READ, flash_status, w, FLASH_STATUS, FLASH_STATUS + 3);
}

int wire_attach(uc_engine *uc, wire_t *w, uint32_t tick, uint32_t beat)
{
    uc_hook h;
    uc_err e = add(uc, w->s, UC_HOOK_MEM_WRITE, wire_iser, w, 0xE000E100u, 0xE000E10Fu);

    for (int i = 0; !e && i < WIRE_PORTS; i++) {
        port_t *p = &w->port[i];
        p->w = w;
        (e = add(uc, w->s, UC_HOOK_MEM_READ, port_sr, p, p->base, p->base + 3)) || (e = add(uc, w->s, UC_HOOK_MEM_WRITE, port_clear, p, p->base, p->base + 3)) ||
        (e = add(uc, w->s, UC_HOOK_MEM_READ, port_dr, p, p->base + 4, p->base + 7)) || (e = add(uc, w->s, UC_HOOK_MEM_WRITE, port_out, p, p->base + 4, p->base + 7)) ||
        (e = add(uc, w->s, UC_HOOK_MEM_WRITE, port_cr1, p, p->base + 12, p->base + 15));
    }
    if (!e && w->can.on) {
        (e = add(uc, w->s, UC_HOOK_MEM_READ, can_read, w, CAN_ALL, CAN_ALL + 0x1FF)) || (e = add(uc, w->s, UC_HOOK_MEM_WRITE, can_write, w, CAN_ALL, CAN_ALL + 0x1FF));
    }
    if (!e && w->timer) e = uc_hook_add(uc, &h, UC_HOOK_CODE, wire_beat, w, beat, beat);
    return e ? e : uc_hook_add(uc, &h, UC_HOOK_CODE, wire_tick, w, tick, tick);
}

/* Hooks that only change registers, through wput(): an idle loop may run into them. port_sr and port_dr say themselves when they do more. */
static int wire_pure(void *fn) { return fn == port_sr || fn == port_dr || fn == can_read || fn == no_can || fn == flash_status; }
