/* arm_sim_native.c -- the hot paths of tools/arm_sim.py and tools/tft.py in C.
 *
 * Built and loaded by tools/arm_sim_native.py. Every function is a line-for-line
 * port of the Python method named above it, and has to stay one: the emulated
 * machine must end up bit-identical either way. Python stays the reference. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <unicorn/unicorn.h>

#define FLASH_BASE 0x08000000u
#define STOP       0x56000000u
#define SYST_CSR   0xE000E010u
#define SCB_ICSR   0xE000ED04u
#define SCB_VTOR   0xE000ED08u
#define PENDSVSET  (1u << 28)
#define EXC_RET_MSP 0xFFFFFFF9u
#define EXC_RET_PSP 0xFFFFFFFDu
enum { EXC_SVC = 11, EXC_PENDSV = 14, EXC_SYSTICK = 15 };

#define GPIOA  0x40010800u
#define NPORT  5
enum { R_ODR = 0x0c, R_BSRR = 0x10, R_BRR = 0x14 };

#define MAX_IRQ 256
#define EV_SVC  1                 /* else 0 = none, or the EXC_RETURN value */

#define PERIPH  0x40000000u
#define PERIPH_SZ 0x30000u
#define CORE    0xE0000000u
#define CORE_SZ 0x100000u
#define RCC     0x40021000u
#define USART_SR_READY 0xC0u
#define MAX_IO  128

/* A memory hook on I/O registers. Mirrored by _IoHook. */
typedef struct { uint64_t type, begin, end; uc_cb_hookmem_t fn; void *ud; } io_hook_t;

/* Mirrored field for field by _State in arm_sim_native.py. */
typedef struct {
    int64_t insns, tick_mark, tick_interval, rtos_step, msp, exc_event;
    int32_t systick_due, pendsv_set, exc_depth, thread_on_psp, halt, abort;
    uint32_t vector_base, image_len;
    int32_t n_irq, irq[MAX_IRQ];
    uint32_t shadow[NPORT];
    uint32_t log_n, log_cap;
    uint16_t *log;                /* port << 8 | pin << 1 | level */
    uint8_t *periph, *core;       /* the registers, when they are I/O pages (map_io), else NULL */
    int32_t n_io;
    io_hook_t io[MAX_IO];
} state_t;

enum { M_NONE, M_CASET, M_RASET, M_RAMWR, M_MADCTL, M_PARAMS };
#define TFT_W 128
#define TFT_H 160
/* Mirrored by _TftState. */
typedef struct {
    int32_t clk, data, dc, cs, bits, cur, mode, np, x0, x1, y0, y1, x, y, madctl;
    int32_t params[4];
    int64_t nbytes;
    uint8_t gram[TFT_H * TFT_W];
} tft_t;

int state_size(void) { return sizeof(state_t); }
int tft_size(void)   { return sizeof(tft_t); }

static uint32_t rd(uc_engine *uc, int r) { uint64_t v = 0; uc_reg_read(uc, r, &v); return (uint32_t)v; }
static void wr(uc_engine *uc, int r, uint32_t x) { uint64_t v = x; uc_reg_write(uc, r, &v); }
static uc_err r32(uc_engine *uc, uint32_t a, uint32_t *v) { return uc_mem_read(uc, a, v, 4); }
static uc_err w32(uc_engine *uc, uint32_t a, uint32_t v) { return uc_mem_write(uc, a, &v, 4); }

/* ---- I/O pages -------------------------------------------------------------
 * Any Unicorn memory hook, even on one register, sends every load and store of
 * the firmware down Unicorn's slow path. With the registers in I/O pages the
 * hooks on them are kept in s->io instead, and RAM accesses run at full speed.
 * Host accesses must not go through uc_mem_read/write then: that would run the
 * hooks. Use reg() here, and uc.mem_read/mem_write in Python (replaced there). */

/* The host copy of register `a`, or NULL. */
static uint8_t *reg(state_t *s, uint32_t a) {
    if (s->periph && a - PERIPH <= PERIPH_SZ - 4) return s->periph + (a - PERIPH);
    if (s->core && a - CORE <= CORE_SZ - 4) return s->core + (a - CORE);
    return NULL;
}
static uc_err rr32(uc_engine *uc, state_t *s, uint32_t a, uint32_t *v) {
    uint8_t *p = reg(s, a);
    if (!p) return r32(uc, a, v);
    memcpy(v, p, 4);
    return UC_ERR_OK;
}
static uc_err rw32(uc_engine *uc, state_t *s, uint32_t a, uint32_t v) {
    uint8_t *p = reg(s, a);
    if (!p) return w32(uc, a, v);
    memcpy(p, &v, 4);
    return UC_ERR_OK;
}

static void run_hooks(uc_engine *uc, state_t *s, uint64_t type, uc_mem_type t, uint64_t a, int size, int64_t v) {
    for (int i = 0; i < s->n_io; i++) {
        io_hook_t *h = &s->io[i];
        if (h->type & type && a >= h->begin && a <= h->end) h->fn(uc, t, a, size, v, h->ud);
    }
}
static uint64_t io_read(uc_engine *uc, state_t *s, uint64_t a, unsigned size, uint8_t *p) {
    uint64_t v = 0;
    run_hooks(uc, s, UC_HOOK_MEM_READ, UC_MEM_READ, a, size, 0);
    memcpy(&v, p, size);
    return v;
}
static void io_write(uc_engine *uc, state_t *s, uint64_t a, unsigned size, uint64_t v, uint8_t *p) {
    run_hooks(uc, s, UC_HOOK_MEM_WRITE, UC_MEM_WRITE, a, size, v);
    memcpy(p, &v, size);
}
static uint64_t periph_read(uc_engine *uc, uint64_t o, unsigned n, void *s) { return io_read(uc, s, PERIPH + o, n, ((state_t *)s)->periph + o); }
static uint64_t core_read(uc_engine *uc, uint64_t o, unsigned n, void *s)   { return io_read(uc, s, CORE + o, n, ((state_t *)s)->core + o); }
static void periph_write(uc_engine *uc, uint64_t o, unsigned n, uint64_t v, void *s) { io_write(uc, s, PERIPH + o, n, v, ((state_t *)s)->periph + o); }
static void core_write(uc_engine *uc, uint64_t o, unsigned n, uint64_t v, void *s)   { io_write(uc, s, CORE + o, n, v, ((state_t *)s)->core + o); }

/* s->periph and s->core are buffers of PERIPH_SZ and CORE_SZ bytes. */
int map_io(uc_engine *uc, state_t *s) {
    uc_err e = uc_mmio_map(uc, PERIPH, PERIPH_SZ, periph_read, s, periph_write, s);
    return e ? e : uc_mmio_map(uc, CORE, CORE_SZ, core_read, s, core_write, s);
}

/* ---- hooks ---------------------------------------------------------------- */

/* ArmSim._on_block */
static void on_block(uc_engine *uc, uint64_t addr, uint32_t size, void *ud) {
    state_t *s = ud;
    s->insns += size >> 1;
    if (s->insns >= s->tick_mark) {
        s->systick_due = 1;
        s->tick_mark = s->insns + s->tick_interval;
    }
    if (!(s->systick_due || s->pendsv_set || s->n_irq)) return;
    if (s->exc_depth == 0 && !(rd(uc, UC_ARM_REG_PRIMASK) & 1)) uc_emu_stop(uc);
}

/* ArmSim._on_icsr_write */
static void on_icsr(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t v, void *ud) {
    if (v & PENDSVSET) ((state_t *)ud)->pendsv_set = 1;
}

/* ArmSim._on_intr */
static void on_intr(uc_engine *uc, uint32_t intno, void *ud) {
    state_t *s = ud;
    uint32_t pc = rd(uc, UC_ARM_REG_PC);
    s->exc_event = pc >= 0xFFFFFFF0u ? (int64_t)(0xFFFFFFF0u | ((pc & 0xF) | 1)) : EV_SVC;
    uc_emu_stop(uc);
}

void free_log(state_t *s) { free(s->log); s->log = NULL; s->log_n = s->log_cap = 0; }

static void log_drive(state_t *s, int port, int pin, int level) {
    if (s->log_n == s->log_cap) {
        uint32_t cap = s->log_cap ? s->log_cap * 2 : 4096;
        uint16_t *p = realloc(s->log, cap * sizeof *p);
        if (!p) abort();
        s->log = p; s->log_cap = cap;
    }
    s->log[s->log_n++] = port << 8 | pin << 1 | level;
}

/* ArmSim._drive */
static void drive(uc_engine *uc, state_t *s, int port, uint32_t set, uint32_t reset) {
    for (uint32_t m = (set | reset) & 0xFFFF; m; m &= m - 1) {
        int i = __builtin_ctz(m);
        if (set >> i & 1)   { s->shadow[port] |= 1u << i;    log_drive(s, port, i, 1); }
        if (reset >> i & 1) { s->shadow[port] &= ~(1u << i); log_drive(s, port, i, 0); }
    }
    rw32(uc, s, GPIOA + port * 0x400 + R_ODR, s->shadow[port]);
}

/* ArmSim._on_write */
static void on_gpio(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t value, void *ud) {
    state_t *s = ud;
    int port = (a - GPIOA) / 0x400;
    uint32_t off = (a - GPIOA) % 0x400, v = (uint32_t)value, v16 = v & 0xFFFF;
    if (off == R_BSRR) drive(uc, s, port, v16, v >> 16);
    else if (off == R_BRR) drive(uc, s, port, 0, v16);
    else if (off == R_ODR) {
        uint32_t cur = s->shadow[port];
        drive(uc, s, port, v16 & ~cur, ~v16 & cur & 0xFFFF);
        s->shadow[port] = v16;
    }
}

/* ArmSim._on_read */
static void on_read(uc_engine *uc, uc_mem_type t, uint64_t a, int size, int64_t value, void *ud) {
    state_t *s = ud;
    uint32_t base = a & 0xFFFFFF00u, off = a & 0xFF, cur;
    uint32_t set = 0, clear = 0;
    switch (base) {
    case RCC:
        rr32(uc, s, a, &cur);
        if (off == 0x00) set = 1u << 1 | 1u << 17 | 1u << 25 | 1u << 27 | 1u << 29;
        else if (off == 0x04) { clear = 3u << 2; set = (cur & 3) << 2; }
        else if (off == 0x20 || off == 0x24) set = 1u << 1;
        else return;
        break;
    case 0x40012400: case 0x40012800: case 0x40013C00:
        if (off != 0x08) return;
        clear = 1u << 2 | 1u << 3; break;
    case 0x40002800:
        if (off != 0x04) return;
        set = 1u << 3 | 1u << 5; break;
    case 0x40013000: case 0x40003800:
        if (off == 0x08) rw32(uc, s, a, 3);
        return;
    case 0x40013800: case 0x40004400: case 0x40004800: case 0x40004C00: case 0x40005000:
        if (off == 0x00) rw32(uc, s, a, USART_SR_READY);
        return;
    default: return;
    }
    rr32(uc, s, a, &cur);
    rw32(uc, s, a, (cur & ~clear) | set);
}

/* Tft._byte */
static void tft_byte(tft_t *t, int dc, int v) {
    t->nbytes++;
    if (!dc) {
        switch (v) {
        case 0x2A: t->mode = M_CASET; t->np = 0; break;
        case 0x2B: t->mode = M_RASET; t->np = 0; break;
        case 0x2C: t->mode = M_RAMWR; t->x = t->x0; t->y = t->y0; break;
        case 0x36: t->mode = M_MADCTL; t->np = 0; break;
        default:   t->mode = M_PARAMS;
        }
    } else if (t->mode == M_CASET || t->mode == M_RASET) {
        t->params[t->np++] = v;
        if (t->np == 4) {
            int a = t->params[0] << 8 | t->params[1], b = t->params[2] << 8 | t->params[3];
            if (t->mode == M_CASET) { t->x0 = a; t->x1 = b; } else { t->y0 = a; t->y1 = b; }
            t->mode = M_NONE;
        }
    } else if (t->mode == M_MADCTL) {
        t->madctl = v; t->mode = M_NONE;
    } else if (t->mode == M_RAMWR) {
        if (t->y >= 0 && t->y < TFT_H && t->x >= 0 && t->x < TFT_W) t->gram[t->y * TFT_W + t->x] = v;
        if (++t->x > t->x1) { t->x = t->x0; t->y++; }
    }
}

/* Tft._line */
static void tft_line(tft_t *t, int pin, int level) {
    switch (pin) {
    case 12:
        if (level && !t->clk && t->cs == 0) {
            t->cur = (t->cur << 1 | t->data) & 0xFF;
            if (++t->bits == 8) { tft_byte(t, t->dc, t->cur); t->bits = t->cur = 0; }
        }
        t->clk = level; break;
    case 13: t->data = level; break;
    case 14: t->dc = level; break;
    case 15:
        if (level && !t->cs) t->bits = t->cur = 0;
        t->cs = level;
    }
}

/* attach_tft.hook + Tft.apply */
static void on_tft(uc_engine *uc, uc_mem_type ty, uint64_t a, int size, int64_t value, void *ud) {
    static const int order[4] = {15, 14, 13, 12};
    uint32_t off = (a - GPIOA) % 0x400, v = (uint32_t)value, set, reset;
    if (off == R_BSRR) { set = v & 0xFFFF; reset = v >> 16; }
    else if (off == R_BRR) { set = 0; reset = v & 0xFFFF; }
    else return;
    for (int i = 0; i < 4; i++) {
        if (set >> order[i] & 1)   tft_line(ud, order[i], 1);
        if (reset >> order[i] & 1) tft_line(ud, order[i], 0);
    }
}

static uc_err add(uc_engine *uc, state_t *s, int type, void *fn, void *ud, uint64_t b, uint64_t e) {
    uc_hook hh;
    if (s->periph && b <= e && !(type & ~(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE)) && reg(s, b)) {
        if (s->n_io == MAX_IO) return UC_ERR_NOMEM;
        s->io[s->n_io++] = (io_hook_t){type, b, e, (uc_cb_hookmem_t)fn, ud};
        return UC_ERR_OK;
    }
    return uc_hook_add(uc, &hh, type, fn, ud, b, e);
}
int hook_gpio(uc_engine *uc, state_t *s) {
    return add(uc, s, UC_HOOK_MEM_WRITE, on_gpio, s, GPIOA, GPIOA + NPORT * 0x400 - 1);
}
int hook_reads(uc_engine *uc, state_t *s) {
    return add(uc, s, UC_HOOK_MEM_READ, on_read, s, PERIPH, PERIPH + PERIPH_SZ);
}
int hook_tft(uc_engine *uc, state_t *s, tft_t *t) {
    return add(uc, s, UC_HOOK_MEM_WRITE, on_tft, t, GPIOA + 0x400, GPIOA + 0x400 + 0x18);
}
int hook_engine(uc_engine *uc, state_t *s) {
    uc_err e;
    if ((e = add(uc, s, UC_HOOK_INTR, on_intr, s, 1, 0))) return e;
    if ((e = add(uc, s, UC_HOOK_BLOCK, on_block, s, 1, 0))) return e;
    return add(uc, s, UC_HOOK_MEM_WRITE, on_icsr, s, SCB_ICSR, SCB_ICSR + 4);
}

/* ---- the RTOS engine ------------------------------------------------------ */

/* A failed register-block access is what Python raises as a UcError out of
 * run(): record it and unwind. */
#define TRY(x) do { if ((*err = (x))) return 0; } while (0)

/* ArmSim._leave_it_block */
static void leave_it_block(uc_engine *uc) {
    for (int i = 0; i < 8; i++) {
        uint32_t x = rd(uc, UC_ARM_REG_XPSR);
        if (!((x >> 25 & 3) || (x >> 10 & 0x3F))) return;
        if (uc_emu_start(uc, rd(uc, UC_ARM_REG_PC) | 1, 0xFFFFFFFF, 0, 1)) return;
    }
}

/* ArmSim._exc_entry */
static int exc_entry(uc_engine *uc, state_t *s, int vec, uc_err *err) {
    static const int regs[6] = {UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2,
                                UC_ARM_REG_R3, UC_ARM_REG_R12, UC_ARM_REG_LR};
    uint32_t vtor, handler, f[8];
    TRY(rr32(uc, s, SCB_VTOR, &vtor));
    TRY(r32(uc, (vtor ? vtor : s->vector_base) + 4 * vec, &handler));
    if (!handler || handler == 0xFFFFFFFF) return 0;
    if (s->msp < 0) s->msp = rd(uc, UC_ARM_REG_SP);
    leave_it_block(uc);
    uint32_t sp = rd(uc, UC_ARM_REG_SP), xpsr = rd(uc, UC_ARM_REG_XPSR);
    uint32_t align = (sp - 0x20) & 4, newsp = sp - 0x20 - align;
    for (int i = 0; i < 6; i++) f[i] = rd(uc, regs[i]);
    f[6] = rd(uc, UC_ARM_REG_PC);
    f[7] = (xpsr & ~(1u << 9)) | (align ? 0x200 : 0);
    for (int i = 0; i < 8; i++)
        if (w32(uc, newsp + 4 * i, f[i])) { s->halt = 1; return 0; }
    uint32_t exc;
    if (s->thread_on_psp) {
        wr(uc, UC_ARM_REG_PSP, newsp);
        wr(uc, UC_ARM_REG_SP, (uint32_t)s->msp);
        exc = EXC_RET_PSP;
    } else {
        s->msp = newsp;
        wr(uc, UC_ARM_REG_SP, newsp);
        exc = EXC_RET_MSP;
    }
    s->exc_depth++;
    wr(uc, UC_ARM_REG_LR, exc);
    wr(uc, UC_ARM_REG_XPSR, (xpsr & ~0x1FFu) | vec);
    wr(uc, UC_ARM_REG_PC, handler | 1);
    return 1;
}

/* ArmSim._do_exc_return */
static int exc_return(uc_engine *uc, state_t *s, uint32_t exc, uc_err *err) {
    uint32_t f[8];
    s->msp = rd(uc, UC_ARM_REG_SP);
    int to_psp = exc == EXC_RET_PSP;
    uint32_t sp = to_psp ? rd(uc, UC_ARM_REG_PSP) : (uint32_t)s->msp;
    for (int i = 0; i < 8; i++) TRY(r32(uc, sp + 4 * i, &f[i]));
    uint32_t newsp = sp + 0x20 + (f[7] & 0x200 ? 4 : 0), pc = f[6];
    if ((pc & ~1u) < FLASH_BASE || (pc & ~1u) - FLASH_BASE >= s->image_len) { s->halt = 1; return 0; }
    wr(uc, UC_ARM_REG_R0, f[0]); wr(uc, UC_ARM_REG_R1, f[1]);
    wr(uc, UC_ARM_REG_R2, f[2]); wr(uc, UC_ARM_REG_R3, f[3]);
    wr(uc, UC_ARM_REG_R12, f[4]); wr(uc, UC_ARM_REG_LR, f[5]);
    if (s->exc_depth > 0) s->exc_depth--;
    if (to_psp) wr(uc, UC_ARM_REG_PSP, newsp);
    else s->msp = newsp;
    wr(uc, UC_ARM_REG_SP, newsp);
    s->thread_on_psp = to_psp;
    wr(uc, UC_ARM_REG_XPSR, f[7] | 1u << 24);
    wr(uc, UC_ARM_REG_PC, pc | 1);
    return 1;
}

/* ArmSim._pendsv_pending */
static int pendsv_pending(uc_engine *uc, state_t *s, uc_err *err) {
    uint32_t icsr;
    s->pendsv_set = 0;
    TRY(rr32(uc, s, SCB_ICSR, &icsr));
    if (!(icsr & PENDSVSET) || s->exc_depth) return 0;
    TRY(rw32(uc, s, SCB_ICSR, icsr & ~PENDSVSET));
    return 1;
}

/* The loop of ArmSim._run_rtos, for at most `iters` turns so that Python gets
 * to see a Ctrl-C. Returns 1 to be called again, 0 when finished. */
int run_rtos(uc_engine *uc, state_t *s, int64_t max_insn, int iters, uc_err *err) {
    int64_t step = s->tick_interval < s->rtos_step ? s->tick_interval : s->rtos_step;
    *err = UC_ERR_OK;
    while (s->insns < max_insn && !s->halt) {
        if (iters-- <= 0) return 1;
        if (s->exc_depth == 0 && !(rd(uc, UC_ARM_REG_PRIMASK) & 1)) {
            int ok;
            if (s->n_irq) {
                ok = exc_entry(uc, s, s->irq[0], err);
                if (*err) return 0;
                if (ok) { memmove(s->irq, s->irq + 1, --s->n_irq * sizeof s->irq[0]); continue; }
            }
            if (s->systick_due) {
                uint32_t csr;
                TRY(rr32(uc, s, SYST_CSR, &csr));
                s->systick_due = 0;
                if (csr & 1) {
                    TRY(rw32(uc, s, SYST_CSR, csr | 1u << 16));
                    if (csr & 2) {
                        ok = exc_entry(uc, s, EXC_SYSTICK, err);
                        if (*err) return 0;
                        if (ok) continue;
                    }
                }
            }
            ok = pendsv_pending(uc, s, err);
            if (*err) return 0;
            if (ok) {
                ok = exc_entry(uc, s, EXC_PENDSV, err);
                if (*err) return 0;
                if (ok) continue;
            }
        }
        s->exc_event = 0;
        int64_t n = max_insn - s->insns;
        if (n > step) n = step;
        if (n < 1) n = 1;
        s->abort = 0;
        uc_err e = uc_emu_start(uc, rd(uc, UC_ARM_REG_PC) | 1, STOP, 0, n);
        if (!e && s->abort) return 0;            /* a Python hook raised */
        if (s->halt || (rd(uc, UC_ARM_REG_PC) & ~1u) == STOP) return 0;
        if (s->exc_event == EV_SVC) exc_entry(uc, s, EXC_SVC, err);
        else if (s->exc_event) exc_return(uc, s, (uint32_t)s->exc_event, err);
        if (*err) return 0;
    }
    return 0;
}
