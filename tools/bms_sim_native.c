/* The HC32F460 around an EG4 battery's BMS firmware, for tools/bms_sim.py (class Bms explains the model).
 *
 * All peripheral registers are I/O pages over one backing array, so a register that isn't modelled keeps what was written to it. */
#include <stdint.h>
#include <string.h>
#include <unicorn/unicorn.h>
#include "idle_skip.h"
#if __has_include(<unicorn/c28x.h>)
#include <unicorn/c28x.h>                                /* our patch: UC_C28X_HAS_ALLOWED_STORES */
#endif

enum { PERIPH = 0x40000000, PERIPH_SIZE = 0x80000, SCS = 0xE000E000, SCS_SIZE = 0x1000, FLASH_SIZE = 0x80000, SECTOR = 0x2000,
       EFM = 0x10400, REMAP = 0x10500, INTSEL = 0x5105C, OSC = 0x5403C, CAN = 0x70400, SYSTICK = 15, NIRQ = 128, QUEUE = 4096, FRAMES = 1024 };
enum { RAM = 0x1FFF8000, RAM_SIZE = 0x30000, PAGE = 0x1000, RAM_PAGES = RAM_SIZE / PAGE };
enum { TPIF = 8, RIF = 0x80, RXNE = 0x20, TC = 0x40, TXE = 0x80, ORE = 8, TE = 8, RE = 4 };
static const uint32_t UARTS[4] = {0x1D000, 0x1D400, 0x21000, 0x21400};
static const int UART_EVENT[4] = {278, 283, 288, 293};                                 /* error; then receive, transmit empty, complete */
enum { CAN_EVENT = 486 };
#define PCLK1 100e6

/* Mirrored field for field by _Uart, _Frame and _State in bms_sim.py. */
typedef struct {
    int64_t rx_at, tx_at;                       /* when the next byte has arrived, and when the one being sent is out */
    int32_t rx_first, rx_n, tx_n, tdr, shift, overruns;                                 /* tdr, shift: a byte, or -1 */
    int32_t tx_ms[QUEUE];
    uint8_t rx[QUEUE], tx[QUEUE];
} uart_t;
typedef struct { uint32_t id, ctrl; uint8_t data[8]; int64_t ms; } frame_t;
typedef struct {
    int64_t insns, next, tick_at, ms, can_rx_at, can_tx_at;
    int32_t tick, systick, check, active, masked, event, reset, connected, can_first, can_n, can_rbuf, can_lost, sent_n;
    uint32_t pc, erase;
    uint32_t fp[17];
    uart_t uart[4];
    frame_t in[FRAMES], rbuf[10], sent[FRAMES];
    uint8_t *mem, *scs, *flash, *ram;
    idle_t *idle;
    uint64_t written, open;                     /* pages of RAM that the firmware has written to, and those that it may without on_ram() */
} bms_t;

int bms_state_size(void) { return sizeof(bms_t); }

static uint32_t rd(uc_engine *uc, int r) { uint64_t v = 0; uc_reg_read(uc, r, &v); return v; }
static void wr(uc_engine *uc, int r, uint32_t x) { uint64_t v = x; uc_reg_write(uc, r, &v); }
static uint32_t get(const uint8_t *p, int n) { uint32_t v = 0; memcpy(&v, p, n); return v; }
static void put(uint8_t *p, uint32_t v, int n) { memcpy(p, &v, n); }

/* ---- UARTs */

static int64_t byte_time(bms_t *s, uint32_t base)                                       /* in instructions; ten bits */
{
    static const int div[4] = {1, 4, 16, 64};
    uint32_t brr = get(s->mem + base + 8, 4), cr1 = get(s->mem + base + 12, 4);
    double c = PCLK1 / div[s->mem[base + 0x18] & 3] / (cr1 & 0x8000 ? 8 : 16) / ((brr >> 8 & 0xFF) + 1);

    if (cr1 & 1u << 29) c = c * (128 + (brr & 0x7F)) / 256;
    return (int64_t)(10 / c * 1000 * s->tick) + 1;
}

static void uart_start(bms_t *s, int i)
{
    uart_t *u = &s->uart[i];

    if (u->shift < 0 && u->tdr >= 0) {
        u->shift = u->tdr;
        u->tdr = -1;
        u->tx_at = s->insns + byte_time(s, UARTS[i]);
    }
}

static void uart_time(bms_t *s, int i)
{
    uart_t *u = &s->uart[i];
    uint8_t *r = s->mem + UARTS[i];

    if (u->shift >= 0 && s->insns >= u->tx_at) {
        if (u->tx_n < QUEUE) {
            u->tx_ms[u->tx_n] = s->ms;
            u->tx[u->tx_n++] = u->shift;
        }
        u->shift = -1;
        uart_start(s, i);
        s->check = 1;
    }
    if (u->rx_n && s->insns >= u->rx_at) {
        uint8_t b = u->rx[u->rx_first];
        u->rx_first = (u->rx_first + 1) % QUEUE;
        u->rx_n--;
        u->rx_at = s->insns + byte_time(s, UARTS[i]);
        if (r[12] & RE) {
            if (r[0] & RXNE) { r[0] |= ORE; u->overruns++; }
            else { r[6] = b; r[0] |= RXNE; }
            s->check = 1;
        }
    }
}

static int uart_flags(bms_t *s, int i)
{
    uart_t *u = &s->uart[i];
    return (s->mem[UARTS[i]] & (RXNE | ORE)) | (u->tdr < 0 ? TXE : 0) | (u->tdr < 0 && u->shift < 0 ? TC : 0);
}

/* ---- CAN: classic frames, the primary and secondary transmit buffers as one, a receive FIFO of 10 */

static void can_time(bms_t *s)
{
    uint8_t *c = s->mem + CAN;

    if (c[0xA0] & 0x80) return;                                                         /* held in reset */
    if (c[0xA1] & 0x16 && s->connected) {                                               /* nobody there: no acknowledge, it stays pending */
        if (!s->can_tx_at) s->can_tx_at = s->insns + s->tick / 4;                       /* about 125 bits at 500 kbit/s */
        else if (s->insns >= s->can_tx_at) {
            if (s->sent_n < FRAMES) {
                frame_t *f = &s->sent[s->sent_n++];
                memcpy(f, c + 0x50, 16);
                f->ms = s->ms;
            }
            c[0xA5] |= c[0xA1] & 0x10 ? TPIF : 4;
            c[0xA1] &= ~0x16;
            s->can_tx_at = 0;
            s->check = 1;
        }
    }
    if (s->can_n && s->connected && s->insns >= s->can_rx_at) {
        frame_t *f = &s->in[s->can_first];
        s->can_first = (s->can_first + 1) % FRAMES;
        s->can_n--;
        s->can_rx_at = s->insns + s->tick / 4;
        if (s->can_rbuf < 10) s->rbuf[s->can_rbuf++] = *f;
        else s->can_lost++;
        c[0xA5] |= RIF;
        s->check = 1;
    }
}

/* ---- registers */

static bms_t *owner;                                    /* the battery that is running: set by bms_run */

static uint64_t io_read(uc_engine *uc, uint64_t off, unsigned size, void *ud)
{
    bms_t *s = owner;
    uint8_t *m = s->mem;

    if (off >= CAN && off < CAN + 0x50) return get((uint8_t *)&s->rbuf[0] + (off - CAN) % 16, size);
    if (off == CAN + 0xA3) return (m[off] & ~3) | (s->can_rbuf == 10 ? 3 : s->can_rbuf ? 1 : 0);
    if (off == OSC) return 0x69;                                                        /* every oscillator and PLL is stable */
    if (off == EFM + 0x10) {                                                            /* flash controller: ready, operation done */
        if (s->erase != ~0u) {
            memset(s->flash + s->erase, 0xFF, SECTOR);
            s->idle->dirty = 1;
        }
        s->erase = ~0u;
        return get((uint8_t[4]){0x10, 1, 0, 0}, size);
    }
    for (int i = 0; i < 4; i++) {
        if (off == UARTS[i]) return uart_flags(s, i);
        if (off == UARTS[i] + 6) {
            m[UARTS[i]] &= ~RXNE;
            s->idle->dirty = s->check = 1;
        }
    }
    return get(m + off, size);
}

/* For idle_skip.h: is a write to this register no more than that? Not to a UART, CAN, the flash controller or the interrupt selection. */
static int plain(uint32_t off)
{
    for (int i = 0; i < 4; i++) {
        if (off >= UARTS[i] && off < UARTS[i] + 0x1C) return 0;
    }
    return !(off >= CAN && off < CAN + 0x100) && !(off >= EFM && off < EFM + 0x200) && !(off >= INTSEL && off < INTSEL + 4 * 144);
}

static uint32_t reg_now(void *s, uint32_t off) { return get(((bms_t *)s)->mem + off, 4); }

static void io_write(uc_engine *uc, uint64_t off, unsigned size, uint64_t v, void *ud)
{
    bms_t *s = owner;
    uint8_t *m = s->mem;

    if (plain(off)) {
        idle_touch(s->idle, off & ~3u, reg_now(s, off & ~3u));
        if (off >= 0x53800 && off < 0x53860) idle_touch(s->idle, (off & ~15u) + 4, reg_now(s, (off & ~15u) + 4));
    } else s->idle->dirty = 1;
    if (off == EFM || off == REMAP) {                                                   /* unlocked by 0x0123, 0x3210; reads 1 then */
        put(m + off, v == 0x3210, size);
        return;
    }
    if (off >= INTSEL && off < INTSEL + 4 * 144) s->check = 1;
    if (off >= 0x53800 && off < 0x53860) {                                              /* GPIO: data out, set, reset, toggle */
        uint8_t *odr = m + (off & ~15u) + 4;
        switch (off & 15) {
        case 0: return;
        case 8: put(odr, get(odr, 2) | v, 2); return;
        case 10: put(odr, get(odr, 2) & ~v, 2); return;
        case 12: put(odr, get(odr, 2) ^ v, 2); return;
        }
    }
    if (off == CAN + 0xA5) { m[off] &= ~v; s->check = 1; return; }                      /* write 1 to clear */
    if (off == CAN + 0xA3) {
        if (v & 0x10 && s->can_rbuf) memmove(s->rbuf, s->rbuf + 1, --s->can_rbuf * sizeof(frame_t));
        v &= ~0x13;
    }
    if (off == CAN + 0xA1) v |= m[off] & 0x16;                                          /* a request can't be written to 0 */
    if (off == CAN + 0xA0 || off == CAN + 0xA1 || off == CAN + 0xA4) s->next = s->check = 1;
    put(m + off, v, size);
    for (int i = 0; i < 4; i++) {
        uint32_t b = UARTS[i];
        if (off < b || off >= b + 0x1C) continue;
        if (off == b + 4) {
            s->uart[i].tdr = v & 0xFF;
            uart_start(s, i);
        }
        if (off == b + 12 && v & 1u << 19) m[b] &= ~ORE;
        s->next = s->check = 1;
    }
}

static uint64_t scs_read(uc_engine *uc, uint64_t off, unsigned size, void *ud) { return get(owner->scs + off, size); }

static void scs_write(uc_engine *uc, uint64_t off, unsigned size, uint64_t v, void *ud)
{
    uint8_t *m = owner->scs;

    owner->idle->dirty = 1;
    if (off >= 0x100 && off < 0x120) { put(m + off, get(m + off, 4) | v, 4); owner->check = 1; }
    else if (off >= 0x180 && off < 0x1A0) put(m + off - 0x80, get(m + off - 0x80, 4) & ~v, 4);
    else if (off >= 0x200 && off < 0x300) return;                                       /* pending bits: our interrupts are levels */
    else put(m + off, v, size);
    if (off == 0xD0C && (v & 4)) { owner->reset = 1; uc_emu_stop(uc); }                 /* the firmware asks for a reset */
}

/* A word per bit of the peripheral registers. */
static uint64_t bit_read(uc_engine *uc, uint64_t off, unsigned size, void *ud)
{
    return io_read(uc, off / 32, 1, ud) >> (off / 4 % 8) & 1;
}

static void bit_write(uc_engine *uc, uint64_t off, unsigned size, uint64_t v, void *ud)
{
    uint32_t bit = 1u << (off / 4 % 8), old = io_read(uc, off / 32, 1, ud);
    io_write(uc, off / 32, 1, v & 1 ? old | bit : old & ~bit, ud);
}

/* ---- hooks */

static void on_block(uc_engine *uc, uint64_t addr, uint32_t size, void *ud)
{
    bms_t *s = ud;
    s->insns += size / 2;
    if (s->insns >= s->next || (s->check && !s->active && !s->masked)) uc_emu_stop(uc);
    else if (!s->active && !s->check) {
        int64_t round = idle_round(uc, s->idle, addr, s->insns, (int64_t[3]){0}, reg_now, s);
        if (round) s->insns += idle_skip(s->idle, round, s->next - 1 - s->insns);
    }
}

static void on_intr(uc_engine *uc, uint32_t no, void *ud)
{
    ((bms_t *)ud)->event = 1;
    uc_emu_stop(uc);
}

/* A store to flash while the controller is in erase mode erases the 8 KB sector; in program mode it is a plain store.
 * Flash is mapped read-only, which brings us here: a write hook would send every load and store of the firmware down Unicorn's slow path. */
static bool on_flash(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    bms_t *s = ud;
    s->idle->dirty = 1;
    if ((s->mem[EFM + 0xC] & 0x70) == 0x40) s->erase = a & ~(SECTOR - 1);
    return true;                                        /* Unicorn does the store */
}

/* The first store to a page of RAM. All start read-only, and idle_skip.h compares only those that were written to, about 5 of 48: in an idle round
 * nothing but the firmware can write, so the others can't have changed. The page is opened by open_pages(), not in the middle of a block. */
static bool on_ram(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud)
{
    bms_t *s = ud;

    s->idle->dirty = 1;
    for (uint64_t p = (a - RAM) / PAGE; p <= (a + size - 1 - RAM) / PAGE && p < RAM_PAGES; p++) {
        if (s->written >> p & 1) continue;
        s->written |= 1ull << p;
        idle_region(s->idle, RAM + p * PAGE, s->ram + p * PAGE, PAGE);
    }
    return true;                                        /* Unicorn does the store */
}

static uc_err open_pages(uc_engine *uc, bms_t *s)
{
    uc_err e = UC_ERR_OK;

    for (int p = 0; !e && p < RAM_PAGES; p++) {
        if ((s->written & ~s->open) >> p & 1) e = uc_mem_protect(uc, RAM + p * PAGE, PAGE, UC_PROT_READ | UC_PROT_WRITE);
    }
    s->open = s->written;
    return e;
}

int bms_attach(uc_engine *uc, bms_t *s)
{
    uc_hook h;
    uc_err e;

    if ((e = uc_mmio_map(uc, PERIPH, PERIPH_SIZE, io_read, NULL, io_write, NULL))) return e;
    if ((e = uc_mmio_map(uc, 0x42000000, 32 * PERIPH_SIZE, bit_read, NULL, bit_write, NULL))) return e;
    if ((e = uc_mmio_map(uc, SCS, SCS_SIZE, scs_read, NULL, scs_write, NULL))) return e;
    if ((e = uc_mem_map_ptr(uc, 0, FLASH_SIZE, UC_PROT_READ | UC_PROT_EXEC, s->flash))) return e;
    if ((e = uc_hook_add(uc, &h, UC_HOOK_MEM_WRITE_PROT, on_flash, s, 0, FLASH_SIZE - 1))) return e;
    for (uint32_t i = 0; i < RAM_SIZE; i += PAGE) {     /* each on its own, as Unicorn would copy a bigger one to split it. Not executable: stores are faster */
        if ((e = uc_mem_map_ptr(uc, RAM + i, PAGE, UC_PROT_READ, s->ram + i))) return e;
    }
    if ((e = uc_hook_add(uc, &h, UC_HOOK_MEM_WRITE_PROT, on_ram, s, RAM, RAM + RAM_SIZE - 1))) return e;
#ifndef UC_C28X_HAS_ALLOWED_STORES                      /* then such a store may be lost, or the instruction after an IT block: compare all RAM */
    for (int p = 0; p < RAM_PAGES; p++) idle_region(s->idle, RAM + p * PAGE, s->ram + p * PAGE, PAGE);
    s->written = (1ull << RAM_PAGES) - 1;
#endif
    if ((e = uc_hook_add(uc, &h, UC_HOOK_INTR, on_intr, s, 1, 0))) return e;
    return uc_hook_add(uc, &h, UC_HOOK_BLOCK, on_block, s, 1, 0);
}

/* ---- interrupts: one at a time, highest priority first */

static int event_on(bms_t *s, int event)
{
    if (event == CAN_EVENT) return s->mem[CAN + 0xA5] & s->mem[CAN + 0xA4] & 0xFE;
    for (int i = 0; i < 4; i++) {
        int k = event - UART_EVENT[i], cr1 = s->mem[UARTS[i] + 12], f = uart_flags(s, i);
        if (k == 0) return cr1 & 0x20 && f & ORE;
        if (k == 1) return cr1 & f & RXNE;
        if (k == 2) return cr1 & TE && cr1 & f & TXE;
        if (k == 3) return cr1 & TE && cr1 & f & TC;
    }
    return 0;
}

static int next_vector(bms_t *s)
{
    int best = 0, level = 256;

    if (s->systick) { best = SYSTICK; level = s->scs[0xD23]; }
    for (int i = 0; i < NIRQ; i++) {
        if (s->scs[0x100 + i / 8] >> i % 8 & 1 && s->scs[0x400 + i] < level && event_on(s, get(s->mem + INTSEL + 4 * i, 4) & 0x1FF)) {
            best = 16 + i;
            level = s->scs[0x400 + i];
        }
    }
    return best;
}

/* The chip also stacks S0-S15; here they are kept aside, which the firmware can't tell. */
static const int frame_regs[6] = {UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3, UC_ARM_REG_R12, UC_ARM_REG_LR};

static uc_err enter(uc_engine *uc, bms_t *s, int vector)
{
    uint32_t sp = rd(uc, UC_ARM_REG_SP), x = rd(uc, UC_ARM_REG_XPSR), align = (sp - 32) & 4, f[8], to;
    uc_err e;

    for (int i = 0; i < 6; i++) f[i] = rd(uc, frame_regs[i]);
    f[6] = s->pc & ~1u;
    f[7] = (x & ~0x200u) | (align ? 0x200 : 0);
    sp -= 32 + align;
    if ((e = uc_mem_write(uc, sp, f, 32)) || (e = uc_mem_read(uc, get(s->scs + 0xD08, 4) + 4 * vector, &to, 4))) return e;
    for (int i = 0; i < 16; i++) s->fp[i] = rd(uc, UC_ARM_REG_S0 + i);
    s->fp[16] = rd(uc, UC_ARM_REG_FPSCR);
    wr(uc, UC_ARM_REG_SP, sp);
    wr(uc, UC_ARM_REG_LR, 0xFFFFFFF9);
    s->pc = to;
    s->active = vector;
    if (vector == SYSTICK) s->systick = 0;
    return UC_ERR_OK;
}

static uc_err leave(uc_engine *uc, bms_t *s)
{
    uint32_t sp = rd(uc, UC_ARM_REG_SP), f[8];
    uc_err e = uc_mem_read(uc, sp, f, 32);

    if (e) return e;
    for (int i = 0; i < 6; i++) wr(uc, frame_regs[i], f[i]);
    for (int i = 0; i < 16; i++) wr(uc, UC_ARM_REG_S0 + i, s->fp[i]);
    wr(uc, UC_ARM_REG_FPSCR, s->fp[16]);
    wr(uc, UC_ARM_REG_SP, sp + 32 + (f[7] & 0x200 ? 4 : 0));
    wr(uc, UC_ARM_REG_XPSR, (f[7] & ~0x200u) | 1u << 24);
    s->pc = f[6];
    s->active = 0;
    s->check = 1;
    return UC_ERR_OK;
}

/* When something happens next by itself. */
static void schedule(bms_t *s)
{
    s->next = s->tick_at;
#define SOON(on, at) if ((on) && (at) < s->next) s->next = (at)
    for (int i = 0; i < 4; i++) {
        SOON(s->uart[i].shift >= 0, s->uart[i].tx_at);
        SOON(s->uart[i].rx_n, s->uart[i].rx_at);
    }
    SOON(s->can_tx_at, s->can_tx_at);
    SOON(s->can_n && s->connected, s->can_rx_at);
}

int bms_run(uc_engine *uc, bms_t *s, int ms)
{
    int64_t end = s->ms + ms;
    uc_err e;

    owner = s;
    while (s->ms < end && !s->reset) {
        if (s->insns >= s->tick_at) {
            s->tick_at += s->tick;
            s->ms++;
            if ((s->scs[0x10] & 3) == 3) s->systick = s->check = 1;
        }
        for (int i = 0; i < 4; i++) uart_time(s, i);
        can_time(s);
        schedule(s);
        s->masked = rd(uc, UC_ARM_REG_PRIMASK) & 1;
        if (s->check && !s->active && s->masked) {                                      /* look again in 5 us */
            int64_t soon = s->insns + s->tick / 200;
            if (soon < s->next) s->next = soon;
        } else if (s->check && !s->active) {
            int v = next_vector(s);
            s->check = 0;
            if (v && (e = enter(uc, s, v))) return e;
        }
        if (s->written != s->open && (e = open_pages(uc, s))) return e;
        idle_event(s->idle);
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
