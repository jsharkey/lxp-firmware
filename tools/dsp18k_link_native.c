/* The peripherals of the 18kPV's DSP (an F28377D-like chip with a CLA) and the electrical side around them, for tools/dsp18k_link.py.
 * The 12000XP's is dsp_link_native.c, which explains how this kind of model works. Addresses here are the chip's own, except where noted.
 *
 * Unicorn runs the C28x on `mem`, one uint16_t per word address, and the CLA, its second core, on an engine of its own (dsp_cla.h): the
 * App's CLA program does all the ADC reading and the inner control loops, and writes the PWMs. The interpreter here is what that is checked against.
 *
 * The XR 60's board is the same but for what follows from its 100 V battery; dspxr_link_native.c defines XR60 and includes this file. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <unicorn/unicorn.h>
#include <unicorn/c28x.h>

enum { WORDS = 0xC0000, NOWHERE = 0x3FFFFE, SCIA = 0x7200, SCIB = 0x7210, SCIC = 0x7220, PIEIER2 = 0xCE4, PIEIER3 = 0xCE6, PIEIER4 = 0xCE8, PIEIER8 = 0xCF0, PIEIER9 = 0xCF2, TCR2 = 0xC14,
       PWM1 = 0x4000, TBPRD = 0x63, AQCSFRC = 0x49, CMPA = 0x6B, CMPB = 0x6D, ETSEL = 0xA4, TZEINT = 0x8D, TZFLG = 0x93, TZCLR = 0x97, TZOSTCLR = 0x99, TZFRC = 0x9B, OST = 4,
       GPIO = 0x7F00, GPIO_END = 0x7F30, ADC_RESULTS = 0xB00, IACK = 0x763F, MVECT = 0x1400, MIER = 0x1425,
       TIM1 = 0xC08, PLL = 0x5D216, PLLMULT = 0x5D214, SYSCLKDIV = 0x5D222, MSGRAM_INIT = 0x5F474, CAN = 0x4A000, ECAP1 = 0x5000, ECAP3 = 0x5040,
       PWM_TRIPPED = 0xD50, PWM_ZERO = 0xD60, ARM_BYTE_IN = 0xDC4, ARM_BYTE_OUT = 0xDC6, PEER_BYTE_IN = 0xDB8, PEER_BYTE_OUT = 0xDBA,        /* PIE 2.1, 3.1, 9.3, 9.4, 8.5, 8.6 */
       SYNC_EDGE = 0xD74, CAN_FRAME = 0xDCE,                                           /* PIE 4.3, 9.8 */
       PERIOD = 6000,                                                                   /* cycles per PWM period: 50 us */
#ifdef XR60
       BYTE = 5,                                                                        /* passes per serial byte: 38400 baud */
#else
       BYTE = 10,                                                                       /* 19200 baud */
#endif
       PEER_BYTE = 21,                                                                  /* 9600 baud */
       PEER_FRAME = 30 };
enum { A = 0, B = 8, C = 16, D = 24 };                  /* ADC converters */
enum { INT2 = 1 << 1, INT3 = 1 << 2, INT4 = 1 << 3, INT8 = 1 << 7, INT9 = 1 << 8, INT14 = 1 << 13, PIE_INTS = 0xFFF };
#define CLOCK 120e6
#ifdef XR60                                              /* V per ADC count, from FCAA-xx09's 0x82b77 and 0x9514c */
#define PV_VOLT 0.14834
#define HALF_VOLT 0.14985
#define BATTERY_VOLT 0.03355
#define LOWER_VOLT 0.2232
#define BATTERY_AMP 5.33                                 /* counts per A out of the battery */
#define AMP 12.66                                        /* counts per A of a leg's current: the sensor factor at 0x1528 is 1.236 times the 18kPV's */
#define CLAMP 12.69                                      /* counts per A of a clamp on the grid line, from 0x12b11 */
#else
#define PV_VOLT 0.14985
#define HALF_VOLT 0.08325
#define BATTERY_VOLT 0.01592
#define LOWER_VOLT 0.133
#define BATTERY_AMP 4.5
#define AMP 15.65
#define CLAMP 15.87
#endif
#define INSULATION_COUNT 1.525                         /* what the DSP makes of one ADC count in its insulation test */
#ifdef XR60                                              /* the constants of its formula: XR 60 0x93b1c */
#define INSULATION_BUS 180.0
#define INSULATION_OWN 294.0
#else
#define INSULATION_BUS 50.0
#define INSULATION_OWN 201.0
#endif
#define PV_AMP 88.3                                      /* counts per A of a PV input */
#define QUEUE 8192
#define TRACE 1024
#define FRAMES 256

#include "dsp_can_object.h"

/* The parallel cable, for tools/gridboss_bench.py: a GridBOSS is at its other end and on the grid terminal. Without `cable` the port has nothing on it. */
typedef struct { double v[2], i[2]; int64_t low; } trace_t;                             /* the terminal's legs, A out of the inverter, "switch over" is low */
typedef struct { int64_t at; uint32_t id; int32_t len; uint8_t data[8]; } frame_t;

/* Mirrored field for field by _State in dsp18k_link.py. */
typedef struct {
    double grid, lean, hz, battery, bus, bus2, pv1, pv2, pv3, load, temp1, temp2, temp3, temp4, angle, out1, out2, amps1, amps2, watts, own1, own2, sensed, coil, stage, sun1, sun2, sun3, insulation, string1, string2, string3, boost1, boost2, boost3;
    int64_t ms, ticks, passes, missed, cycles, budget, cla_runs, cla_steps;
    int32_t tick, power, sending, wait, have, byte, tx_irq, rx_irq;
    int32_t rx_first, rx_n, tx_n;
    int32_t peer;                                       /* the other CPU on SCI-C, which measures for itself: ms between its frames, 0 = not there */
    int32_t peer_sent, peer_wait, peer_have, peer_rx_irq, peer_sending, peer_tx_irq;
    uint8_t peer_frame[PEER_FRAME + 2];
    int32_t tx_ms[QUEUE];
    uint8_t rx[QUEUE], tx[QUEUE];
    int32_t add[4][32];                                 /* for finding out what an ADC input is: counts added to [mux way][converter * 8 + result] */
    uint32_t mr[4], mstf;                               /* the CLA's registers; they last from one task to the next */
    uint16_t mar[2];
    uint32_t cla_bad;                                   /* 1 << 16 | address of a CLA instruction we don't know */
    int32_t cla_known;                                  /* the CLA's program can't have changed since the last task */
    double term1, term2, siemens1, siemens2, crest;     /* the grid terminal, what hangs on it besides the grid, and the peak of L1 to L2 there */
    int64_t sync_at;                                    /* when the GridBOSS last pulled "cycle starts" low, in cycles */
    int64_t can_until;                                  /* a frame is on its way until then, in cycles; 0 = none */
    int32_t cable, island;                              /* cable: 0 no such port, 1 plugged, 2 unplugged. island: no grid at the terminal, its voltage is the inverter's own or none */
    int32_t can_flag, can_lost, can_sender, sync_was, sync_edge, sync_other;            /* sync_other: the GridBOSS does so now */
    int32_t trace_n, sent_n, due_n, due_first;
    object_t object[33];
    trace_t trace[TRACE];                               /* one per pass */
    frame_t sent[FRAMES], due[FRAMES];                  /* from this DSP, and to it */
    uint16_t *mem;
    void *cla;                                          /* the CLA's engine, or NULL for the interpreter */
} dsp_t;

int state_size(void) { return sizeof(dsp_t); }

static dsp_t *owner;                                    /* the one that runs, for the I/O callbacks */

static uint32_t rd(uc_engine *uc, int r) { uint32_t v = 0; uc_reg_read(uc, r, &v); return v; }
static void wr(uc_engine *uc, int r, uint32_t v) { uc_reg_write(uc, r, &v); }
static uint32_t get32(dsp_t *s, uint32_t a) { return s->mem[a] | (uint32_t)s->mem[a + 1] << 16; }
static void put32(dsp_t *s, uint32_t a, uint32_t v) { s->mem[a] = v; s->mem[a + 1] = v >> 16; }
static void cla_run(dsp_t *s, int task);
static uc_err cla_open(dsp_t *s);

#include "dsp_can.h"

/* ---- the memory map, in 2K-word pages. The App copies its RAM code to 0xB000 and the CLA's to 0x8800. */

enum { DATA = UC_PROT_READ | UC_PROT_WRITE, CODE = UC_PROT_ALL, IO = -1 };
static const struct { uint32_t base; int kind; } map[] = {
    {0, DATA}, {0x4000, IO}, {0x5800, DATA}, {0x7000, IO}, {0x8000, DATA}, {0xB000, CODE}, {0xE000, DATA}, {0x4A000, IO},
    {0x4A800, DATA}, {0x5D000, IO}, {0x5D800, DATA}, {0x5F000, IO}, {0x5F800, DATA}, {0x80000, CODE}, {WORDS, 0} };

/* A CAN register has four addresses. As 16 bits its upper half is at the third of them, as 32 bits we keep it at the second. The data bytes have one each. */
static int can_upper(uint32_t a, int size)
{
    return size == 2 && a >= CAN && a < CAN + 0x200 && (a & 3) == 2 && (a & 0x1F8) != 0x110 && (a & 0x1F8) != 0x130;
}

/* Before the DSP reads `a`: put the register's value in memory. */
static void on_read(dsp_t *s, uint32_t a, int size)
{
    if (a >= GPIO && a < GPIO_END) {                    /* SET, CLEAR and TOGGLE read as 0: the code ORs into them */
        for (int i = 0; i < size / 2; i++) {
            if ((a + i & 7) >= 2) s->mem[a + i] = 0;
            if (a + i == GPIO + 9) {                    /* the masters' wire to parallel units, high at rest: GPIO56 pulls it low, GPIO55 reads it */
                s->mem[a + i] = (s->mem[a + i] & ~0x80) | (s->mem[a + i] >> 1 & 0x80);
                if (s->cable) s->mem[a + i] = (s->mem[a + i] & ~0xA00) | (s->mem[a + i] >> 1 & (s->sync_other ? 0x800 : 0xA00));     /* "cycle starts" and "switch over": GPIO58 and 57, 60 and 59 */
            }
        }
        return;
    }
    if (a >= PWM1 && a < 0x4C00) {
        if ((a & 0xFF) >= TZCLR && (a & 0xFF) <= TZFRC) s->mem[a] = 0;
        return;
    }
    if (s->cable && can_upper(a, size)) s->mem[a] = s->mem[a - 1];
    switch (a) {
    case PLL: s->mem[a] = 1; break;                     /* locked */
    case MSGRAM_INIT: s->mem[a] = 6; break;             /* both CLA message RAMs cleared */
    case CAN + 0x10: if (s->cable) put32(s, a, (uint32_t)can_pending(s) << 16); break;
    case CAN + 0x40: put32(s, a, 0x25); break;
    case ECAP3: if (s->cable) put32(s, a, s->cycles); break;
    case CAN + 0x101: case CAN + 0x121: s->mem[a] = 0; break;
    case CAN + 0x100: case CAN + 0x120: s->mem[a + 1] &= 0x7FFF; s->mem[a] &= 0x7FFF; break;      /* the interfaces are never busy */
    case SCIA + 4: s->mem[a] = (s->mem[a] & 3) | 0xC0; break;                                       /* nothing is connected to it */
    case SCIA + 5: s->mem[a] = 0; break;
    case SCIC + 4: s->mem[a] = (s->mem[a] & 3) | (s->peer_sending ? 0 : 0xC0); break;
    case SCIC + 5: s->mem[a] = s->peer_have ? 0x40 : 0; break;
    case SCIC + 7: s->mem[a] = s->peer_frame[s->peer_sent - 1]; s->peer_have = 0; break;
    case SCIB + 4: s->mem[a] = (s->mem[a] & 3) | (s->sending ? 0 : 0xC0); break;
    case SCIB + 5: s->mem[a] = s->have ? 0x40 : 0; break;
    case SCIB + 7: s->mem[a] = s->byte; s->have = 0; break;
    }
}

/* Before the DSP writes `v` to `a`: what else that does. */
static void on_write(dsp_t *s, uint32_t a, int size, uint32_t v)
{
    if (a >= GPIO && a < GPIO_END) {
        for (int i = 0; i < size / 2; i++) {
            uint32_t r = a + i & 7, bits = v >> 16 * i & 0xFFFF;
            uint16_t *data = &s->mem[(a + i & ~7u) + (r & 1)];

            if (r == 2 || r == 3) *data |= bits;
            if (r == 4 || r == 5) *data &= ~bits;
            if (r >= 6) *data ^= bits;
        }
    } else if (a >= PWM1 && a < 0x4C00) {
        uint16_t *flag = &s->mem[(a & ~0xFFu) + TZFLG];

        if ((a & 0xFF) == TZCLR) *flag &= ~v;
        if ((a & 0xFF) == TZOSTCLR && v) *flag &= ~OST;
        if ((a & 0xFF) == TZFRC && v & OST) *flag |= OST;
    } else if (s->cable && can_upper(a, size)) {
        s->mem[a - 1] = v;
    } else if ((a == CAN + 0x100 || a == CAN + 0x120) && s->cable) {                    /* in halves: the lower one starts it */
        can_command(s, a, size == 4 ? v : v | (uint32_t)s->mem[a + 1] << 16);
    } else if (a == CAN + 0x58) {
        if (v & 2) s->can_flag = 0;
    } else if (a == SCIB + 9) {
        if (s->tx_n < QUEUE) {
            s->tx_ms[s->tx_n] = s->ms;
            s->tx[s->tx_n++] = v;
        }
        s->sending = BYTE;
    } else if (a == SCIC + 9) {
        s->peer_sending = PEER_BYTE;
    } else if (a == SYSCLKDIV) {                        /* then it measures the clock: 2048 crystal periods on timer 2, SYSCLK counted down by timer 1 */
        uint32_t mult = s->mem[PLLMULT], div = v & 63 ? 2 * (v & 63) : 1;

        put32(s, TIM1, 0xF0000000 - (uint32_t)(2048 * ((mult & 0x7F) + (mult >> 8 & 3) / 4.0) / div));
    } else if (a >= 0x5000 && a < 0x50C0 && (a & 0x1F) == 0x18) {                       /* ECCLR clears ECFLG */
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
    return size == 4 ? get32(owner, a) : owner->mem[a];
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
    return e ? e : cla_open(s);
}

/* ---- the CLA: TI's SPRUHM8 chapter 6. One instruction after the other, with the three delay slots of a branch and without the pipeline's other
 * effects. A task runs to its end in no time. */

enum { LVF = 1, LUF = 2, NF = 4, ZF = 8, TF = 0x40, RNDF32 = 0x200, MEALLOW = 0x800 };

static float f32(uint32_t v) { float f; memcpy(&f, &v, 4); return f; }
static uint32_t u32(float f) { uint32_t v; memcpy(&v, &f, 4); return v; }

static uint32_t cla_load(dsp_t *s, uint16_t a, int size)
{
    if (a >= GPIO && a < GPIO_END) on_read(s, a, size);
    return size == 4 ? get32(s, a) : s->mem[a];
}

static void cla_store(dsp_t *s, uint16_t a, int size, uint32_t v)
{
    if (a >= GPIO && a < GPIO_END) on_write(s, a, size, v);
    s->mem[a] = v;
    if (size == 4) s->mem[a + 1] = v >> 16;
}

static uint32_t flags_f(dsp_t *s, uint32_t v)
{
    float f = f32(v);

    s->mstf = (s->mstf & ~(ZF | NF)) | (f == 0 ? ZF : 0) | (f < 0 ? NF : 0);
    return v;
}

static uint32_t flags_i(dsp_t *s, uint32_t v)
{
    s->mstf = (s->mstf & ~(ZF | NF)) | (v == 0 ? ZF : 0) | (v >> 31 ? NF : 0);
    return v;
}

static int condition(const dsp_t *s, int code)
{
    uint32_t f = s->mstf;

    switch (code) {
    case 0: return !(f & ZF);
    case 1: return !!(f & ZF);
    case 2: return !(f & (ZF | NF));
    case 3: return !(f & NF);
    case 4: return !!(f & NF);
    case 5: return !!(f & (ZF | NF));
    case 10: return !!(f & TF);
    case 11: return !(f & TF);
    case 12: return !!(f & LUF);
    case 13: return !!(f & LVF);
    }
    return 1;                                                                           /* UNC, UNCF */
}

/* The operand's address, with the post-increment. -1: no such mode. */
static int32_t address(dsp_t *s, int mode, uint16_t imm)
{
    uint16_t a;

    switch (mode) {
    case 0: return imm;
    case 1: a = s->mar[0]; s->mar[0] += imm; return a;
    case 2: a = s->mar[1]; s->mar[1] += imm; return a;
    case 5: return (uint16_t)(s->mar[0] + imm);
    case 6: return (uint16_t)(s->mar[1] + imm);
    }
    return -1;
}

static int32_t to_int(float f, double lo, double hi) { return isnan(f) || f < lo ? (int32_t)lo : f > hi ? (int32_t)hi : (int32_t)f; }

static uint32_t to_unsigned(float f, double hi) { return isnan(f) || f < 0 ? 0 : f > hi ? (uint32_t)hi : (uint32_t)f; }

/* The arithmetic of the forms with three registers: multiply, add, subtract. */
static uint32_t math(int what, uint32_t b, uint32_t c)
{
    if (isnan(f32(b)) && isnan(f32(c))) return b | 1u << 22;                            /* else the compiler's order of the operands decides */
    return u32(what == 0 ? f32(b) * f32(c) : what == 1 ? f32(b) + f32(c) : f32(b) - f32(c));
}

/* Any instruction but a branch or MSTOP. 0: unknown. */
static int cla_step(dsp_t *s, uint16_t lsw, uint16_t msw)
{
    uint32_t *r = s->mr, v;
    int top = msw >> 12, a, op;
    int32_t at;

    if (top < 7) {                                                                      /* two at once: arithmetic and a load or store */
        uint32_t *f = r + (msw >> 10 & 3), *e = r + (msw >> 8 & 3), *d = r + (msw >> 6 & 3), *m = r + (msw >> 4 & 3), sum;

        if ((at = address(s, msw & 15, lsw)) < 0) return 0;
        if (top == 3) {                                                                 /* MMACF32: the sum takes the product of the instruction before */
            v = cla_load(s, at, 4);
            sum = math(1, r[3], r[2]);
            *d = math(0, *e, *f);
            r[3] = sum;
            *m = v;
            flags_f(s, v);
            return 1;
        }
        if (top < 3) {
            v = cla_load(s, at, 4);
            *d = math(top, *e, *f);
            *m = flags_f(s, v);
        } else {
            cla_store(s, at, 4, *m);
            *d = math(top - 4, *e, *f);
        }
        return 1;
    }
    if (top != 7) return 0;
    if ((msw >> 10) == 0x1C) {                                                          /* MMOV32 MRa,mem32,CNDF */
        int cndf = msw >> 6 & 15;

        if ((at = address(s, msw & 15, lsw)) < 0) return 0;
        if (condition(s, cndf)) {
            r[msw >> 4 & 3] = cla_load(s, at, 4);
            if (cndf == 15) flags_f(s, r[msw >> 4 & 3]);
        }
        return 1;
    }
    op = msw >> 6;
    a = msw >> 4 & 3;
    if (op >= 0x1D0 && op <= 0x1D7) {
        if ((at = address(s, msw & 15, lsw)) < 0) return 0;
        switch (op) {
        case 0x1D0: r[a] = flags_f(s, cla_load(s, at, 4)); cla_store(s, at + 2, 4, r[a]); break;
        case 0x1D1: r[a] = u32((float)(int32_t)cla_load(s, at, 4)); break;
        case 0x1D2: r[a] = u32((float)cla_load(s, at, 4)); break;
        case 0x1D3: cla_store(s, at, 4, r[a]); break;
        case 0x1D4: r[a] = u32((float)(int16_t)cla_load(s, at, 2)); break;
        case 0x1D5: r[a] = u32((float)cla_load(s, at, 2)); break;
        case 0x1D6: r[a] = flags_i(s, cla_load(s, at, 2)); break;
        case 0x1D7: cla_store(s, at, 2, r[a] & 0xFFFF); break;
        }
        return 1;
    }
    if (msw >> 8 == 0x76) {                                                             /* MMOV16 between MARx and memory */
        uint16_t *mar = s->mar + (msw >> 6 & 1);

        if (msw & 0x30) return 0;
        if ((at = address(s, msw & 15, lsw)) < 0) return 0;
        if (msw & 0x80) cla_store(s, at, 2, *mar);
        else *mar = cla_load(s, at, 2);
        return 1;
    }
    if (msw >> 4 == 0x770 || msw >> 4 == 0x774) {                                       /* MSTF, which has the return address too */
        if ((at = address(s, msw & 15, lsw)) < 0) return 0;
        if (msw >> 4 == 0x770) s->mstf = cla_load(s, at, 4);
        else cla_store(s, at, 4, s->mstf);
        return 1;
    }
    if (msw >> 4 >= 0x778 && msw >> 4 <= 0x783) {                                       /* a float's upper half and MRb */
        int what = ((msw >> 4) - 0x778) / 4;

        if (msw >> 4 & 3) return 0;
        r[msw & 3] = math(what, (uint32_t)lsw << 16, r[msw >> 2 & 3]);
        return 1;
    }
    a = msw & 3;
    v = (uint32_t)lsw << 16;
    switch (msw >> 2) {
    case 0x1E10: r[a] = v; return 1;                                        /* MMOVIZ */
    case 0x1E20: r[a] = (r[a] & 0xFFFF0000) | lsw; return 1;                            /* MMOVXI */
    case 0x1E30: flags_f(s, math(2, r[a], v)); return 1;                                /* MCMPF32 */
    case 0x1E40: flags_f(s, math(2, r[a], v)); if (s->mstf & NF) r[a] = v; return 1;    /* MMAXF32 */
    case 0x1E50: flags_f(s, math(2, r[a], v)); if (!(s->mstf & (NF | ZF))) r[a] = v; return 1;
    }
    if (msw >> 6 == 0x1FF) {                                                            /* MMOV16 MARx,(MRa +) #imm */
        if (msw & 12) return 0;
        s->mar[msw >> 5 & 1] = lsw + (msw & 16 ? r[a] : 0);
        return 1;
    }
    if (msw == 0x79C0) {                                                                /* MSETFLG */
        static const uint32_t bit[8] = {LVF, LUF, NF, ZF, 0, 0, TF, RNDF32};

        for (int i = 0; i < 8; i++) {
            if (lsw >> 8 + i & 1) s->mstf = lsw >> i & 1 ? s->mstf | bit[i] : s->mstf & ~bit[i];
        }
        return 1;
    }
    {                                                                                   /* registers only */
        uint32_t *x = r + (lsw & 3), *y = r + (lsw >> 2 & 3), *z = r + (lsw >> 4 & 3), *d = r + (lsw >> 6 & 3), w = *y, t;
        int cndf = lsw >> 4 & 15, shift = (lsw >> 2 & 31) + 1;
        float f = f32(w);

        switch (msw) {
        case 0x7A00: case 0x7A40:                                                       /* MMPYF32 || MADDF32 or MSUBF32 */
            t = math(msw == 0x7A00 ? 1 : 2, r[lsw >> 8 & 3], r[lsw >> 10 & 3]);
            *x = math(0, w, *z);
            *d = t;
            return 1;
        case 0x7A80: *x = condition(s, cndf) ? w ^ 1u << 31 : w; if (cndf == 15) flags_f(s, *x); return 1;
        case 0x7AC0: if (condition(s, cndf)) { *x = w; if (cndf == 15) flags_f(s, *x); } return 1;
        case 0x7B00: if (condition(s, cndf)) { *y = *x; *x = w; } return 1;
        case 0x7B40: *x = flags_i(s, shift == 32 ? -(*x >> 31) : (uint32_t)((int32_t)*x >> shift)); return 1;
        case 0x7B80: *x = flags_i(s, shift == 32 ? 0 : *x >> shift); return 1;
        case 0x7BC0: *x = flags_i(s, shift == 32 ? 0 : *x << shift); return 1;
        case 0x7C00: *x = math(0, w, *z); return 1;
        case 0x7C20: *x = math(1, w, *z); return 1;
        case 0x7C40: *x = math(2, w, *z); return 1;
        case 0x7C60: *x = flags_i(s, w & *z); return 1;
        case 0x7C80: *x = flags_i(s, w | *z); return 1;
        case 0x7CA0: *x = flags_i(s, w ^ *z); return 1;
        case 0x7CC0: *x = flags_i(s, w + *z); return 1;
        case 0x7CE0: *x = flags_i(s, w - *z); return 1;
        case 0x7D00: flags_f(s, math(2, *x, w)); return 1;
        case 0x7D20: flags_f(s, math(2, *x, w)); if (s->mstf & NF) *x = w; return 1;
        case 0x7D40: flags_f(s, math(2, *x, w)); if (!(s->mstf & (NF | ZF))) *x = w; return 1;
        case 0x7D60: *x = to_int(f, -2147483648.0, 2147483647.0); return 1;
        case 0x7D80: *x = u32((float)(int32_t)w); return 1;
        case 0x7DA0: *x = to_unsigned(f, 4294967295.0); return 1;
        case 0x7DC0: *x = u32((float)w); return 1;
        case 0x7DE0: *x = to_int(f, -32768, 32767); return 1;
        case 0x7E00: *x = u32(f - truncf(f)); return 1;
        case 0x7E20: *x = flags_f(s, w & 0x7FFFFFFF); return 1;
        case 0x7E40: *x = u32(1 / sqrtf(f)); return 1;
        case 0x7E60: *x = to_int(nearbyintf(f), -32768, 32767); return 1;
        case 0x7E80: *x = u32((float)(int16_t)w); return 1;
        case 0x7EA0: *x = to_unsigned(f, 65535); return 1;
        case 0x7EC0: *x = to_unsigned(nearbyintf(f), 65535); return 1;
        case 0x7EE0: *x = u32((float)(w & 0xFFFF)); return 1;
        case 0x7F00: *x = u32(1 / f); return 1;
        case 0x7F20: s->mstf = (s->mstf & ~(ZF | NF)) | (*x == w ? ZF : (int32_t)*x < (int32_t)w ? NF : 0); return 1;
        case 0x7F40: s->mstf = condition(s, lsw & 15) ? s->mstf | TF : s->mstf & ~TF; return 1;
        case 0x7F60: case 0x7FA0: return 1;                                             /* MDEBUGSTOP, MNOP */
        case 0x7F90: s->mstf |= MEALLOW; return 1;
        case 0x7FB0: s->mstf &= ~MEALLOW; return 1;
        }
    }
    return 0;
}

static void cla_interpret(dsp_t *s, int task)
{
    uint16_t pc = s->mem[MVECT + task], target = 0;
    int slots = 0;                                                                      /* instructions left until the jump to `target` */

    for (int n = 0; n < 100000; n++) {
        uint16_t lsw = s->mem[pc], msw = s->mem[pc + 1], next = pc + 2;
        int kind = msw >> 4;

        s->cla_steps++;
        if (msw == 0x7F80) return;                                                      /* MSTOP */
        if (kind >= 0x798 && kind <= 0x79A) {
            if (condition(s, msw & 15)) {
                target = kind == 0x79A ? s->mstf >> 12 : pc + lsw;
                if (kind == 0x799) s->mstf = (s->mstf & 0xFFF) | (uint32_t)(uint16_t)(pc + 8) << 12;
                slots = 4;
            }
        } else if (!cla_step(s, lsw, msw)) {
            break;
        }
        pc = next;
        if (slots && !--slots) pc = target;
    }
    s->cla_bad = 1u << 16 | pc;
}

#include "dsp_cla.h"

/* ---- the electrical side */

/* Both off: the leg is not connected to anything. */
static int leg_off(dsp_t *s, uint32_t outer, uint32_t inner)
{
    uint16_t *o = s->mem + outer, *i = s->mem + inner;

    return o[TZFLG] & OST || i[TZFLG] & OST || o[AQCSFRC] & 15;
}

/* What one leg of the bridge gives, averaged over a period, in V. The CLA writes one of the two compare values and leaves the other at its
 * end: the outer switch's for the positive half, the inner one's + a whole period for the negative one. */
static double leg(dsp_t *s, uint32_t outer, uint32_t inner)
{
    uint16_t *o = s->mem + outer, *i = s->mem + inner;

    return (o[CMPA] ? o[CMPA] : i[CMPA] - 1500) / 1500.0 * s->bus / 2;
}

/* The mux on GPIO30 and 31 chooses between four sets of inputs. [way][converter * 8 + result] */
static int bypass(dsp_t *s) { return s->mem[GPIO + 0x11] >> 7 & 1; }
/* GPIO64 and 90: two relays, one after the other, between the inverter and the grid. Off grid both are open. The DSP measures the voltage across both on
 * each leg: its test wants some while one is open and none with both closed. */
static int relays(dsp_t *s) { return (s->mem[GPIO + 0x10] & 1) && s->mem[GPIO + 0x11] >> 10 & 1; }
/* GPIO88 and 89: the inverter on its load terminal, off grid. Alone, the DSP opens the bypass then. With a GridBOSS it keeps it closed, and the inverter
 * feeds the grid terminal through both. */
static int feeds(dsp_t *s) { return relays(s) || (bypass(s) && (s->mem[GPIO + 0x11] >> 8 & 3) == 3); }
/* Volts at the grid terminal, L1 or L2 to neutral. */
static double terminal(dsp_t *s, int leg, double wave)
{
    return s->island ? leg ? s->term2 : s->term1 : (leg ? s->lean - s->grid / 2 : s->grid / 2 + s->lean) * wave;
}
static double leg_load(dsp_t *s) { return s->load / 2 / (120 * 120) + 1e-4; }           /* siemens */
#ifdef XR60
static const double SENSE = 300e-6;                          /* s, the filter of the grid measurement. A guess: the relay test wants 15 V, 0.2 ms gives 12.5 */
#else
static const double SENSE = 200e-6;                          /* s, the filter of the grid measurement. A guess: the relay test needs more than 0.1 ms */
#endif
enum { GFCI_TEST = 127 };                                   /* ADC counts: the middle of what the self-test accepts */

/* Three values as a real FAAB-1B1C reported them over a day and a half: the lower bus is 6.05 times the battery without current, 0.064 V less for each A
 * out of the battery (here per A of `stage`), and the inverter gives 0.96 to 0.98 of what the battery does. */
#ifdef XR60
static const double RATIO = 3.025, SAG = 0.064 * 3.025, LOSS = 0.985;                   /* half the 18kPV's, as the DSP wants 3 (0x9f227) */
#else
static const double RATIO = 6.05, SAG = 0.064 * 6.05, LOSS = 0.985;                     /* LOSS: in each of the two stages */
#endif
static double lower_bus(dsp_t *s) { return s->bus2 ? s->bus2 : RATIO * s->battery - SAG * s->stage; }

/* One step of an inductor from a lower voltage to the bus, with a switch that is on for `duty` of the period, and a diode. Returns the current into the
 * bus, averaged over a period. With little current it comes in pulses, one per period: `least` is their average. */
static double boost(double *amps, double low, double duty, double bus, double henry, double ohm, double dt)
{
    double least = bus > low + 1 ? duty * duty * PERIOD / CLOCK / 2 / henry * low * bus / (bus - low) : 0;

    *amps += (low - (1 - duty) * bus - ohm * *amps) / henry * dt;
    if (*amps > least) return *amps * (1 - duty);
    *amps = least;
    return bus > 1 ? *amps * low / bus : 0;
}

/* The three PV inputs: a string with `pv` V open and `sun` A shorted, a capacitor at the input (`string` is its voltage), and a boost stage to the
 * bus, its switch on for the compare value: PWM 10 A and B, PWM 12 B. Returns their current into the bus. The parts are guesses, and so is the curve:
 * most power at 0.84 of the open voltage. */
static double panels(dsp_t *s, double dt)
{
    static const double HENRY = 1e-3, OHM = 0.05, FARAD = 100e-6, KNEE = 0.06;
    static const struct { int pwm, shift, compare; } IN[3] = {{0x4900, 0, CMPA}, {0x4900, 2, CMPB}, {0x4B00, 2, CMPB}};
    double *open = &s->pv1, *sun = &s->sun1, *v = &s->string1, *amps = &s->boost1, sum = 0;

    for (int i = 0; i < 3; i++) {
        uint16_t *p = s->mem + IN[i].pwm;
        int off = p[TZFLG] & OST || (p[AQCSFRC] >> IN[i].shift & 3) == 1;

        if (open[i] < 1) { v[i] = amps[i] = 0; continue; }
        sum += boost(&amps[i], v[i], off ? 0 : p[IN[i].compare] / 1500.0, s->bus, HENRY, OHM, dt);
        v[i] += (sun[i] * (1 - exp((v[i] - open[i]) / (KNEE * open[i]))) - amps[i]) / FARAD * dt;
        if (v[i] < 0) v[i] = 0;
    }
    return sum * LOSS;
}

/* The battery's side, once per step of output(). A transformer stage (PWM 7 to 9, fixed timing) makes a lower bus from the battery. From
 * there an inductor goes to the DC bus, with two switches on PWM 6: A lifts the lower bus to the bus, to discharge; B brings the bus down to it, to
 * charge. `stage` is the inductor's current, positive out of the battery. Averages over a period. Returns the current into the bus. */
static double stage(dsp_t *s, double dt)
{
    static const double HENRY = 1e-3, OHM = SAG, PULSE = PERIOD / CLOCK / 2e-3;      /* guesses */
    uint16_t *p = s->mem + 0x4500;
    double low = RATIO * s->battery, up, down, least;

    if (!s->mem[0x4600 + CMPA] || p[TZFLG] & OST) return s->stage = 0;
    up = (p[AQCSFRC] & 3) == 1 ? 0 : p[CMPA] / 1500.0;
    down = (p[AQCSFRC] >> 2 & 3) == 1 ? 0 : p[CMPB] / 1500.0;
    if (down > 1) down = 1;
    if (down > 0) {                                                                     /* `least`: with little current it comes in pulses, one per period */
        s->stage += (low - down * s->bus - OHM * s->stage) / HENRY * dt;
        least = s->bus > low + 1 ? down * down * PULSE * (s->bus - low) * s->bus / low : 0;
        if (s->stage < -least) return s->stage * down;
        s->stage = -least;
    } else {
        if (s->stage < 0) s->stage = 0;
        return boost(&s->stage, low, up, s->bus, HENRY, OHM, dt);
    }
    return s->bus > 1 ? s->stage * low / s->bus : 0;
}

/* Half a PWM period of the output side: each leg of the inverter has an inductor to its filter capacitor, own1 or own2, from L1 or L2 to neutral. The
 * grid holds that while relays() is true. The output, out1 and out2, has half of the load each. GPIO87 puts it on the grid, or on the inverter. The values of the parts are guesses that give a calm output. */
static void output(dsp_t *s)
{
    enum { STEPS = 5 };
    static const double HENRY = 0.5e-3, FARAD = 20e-6, OHM = 0.05, BUS = 3e-3, FADE = 1e-3;
    double dt = (double)PERIOD / 2 / CLOCK / STEPS, wave = sqrt(2) * sin(2 * M_PI * s->angle);
    double *v[2] = {&s->out1, &s->out2}, *own[2] = {&s->own1, &s->own2}, *a[2] = {&s->amps1, &s->amps2}, siemens = leg_load(s), power = 0, *term[2] = {&s->term1, &s->term2};

    for (int i = 0; i < 2; i++) {
        uint32_t outer = i ? 0x4100 : 0x4000, inner = i ? 0x4200 : 0x4300;
        int off = leg_off(s, outer, inner);
        double mains = terminal(s, i, wave), hanging = i ? s->siemens2 : s->siemens1;
        double drive = off ? 0 : leg(s, outer, inner);

        for (int n = 0; n < STEPS; n++) {
            *a[i] = off ? 0 : *a[i] + (drive - *own[i] - OHM * *a[i]) / HENRY * dt;
            if (s->island && feeds(s)) {
                *own[i] += (*a[i] - (siemens + hanging) * *own[i]) / FARAD * dt;
                mains = *own[i];
            } else {
                *own[i] = relays(s) ? mains : *own[i] + (*a[i] - (bypass(s) ? 1e-3 : siemens) * *own[i]) / FARAD * dt;
                if (s->island) mains -= mains * dt / FADE;
            }
            *v[i] = bypass(s) ? mains : *own[i];
        }
        *term[i] = mains;
        power += drive * *a[i];
    }
    power *= power > 0 ? 1 / LOSS : LOSS;
    for (int n = 0; n < STEPS; n++) s->bus += (stage(s, dt) + panels(s, dt) - (s->bus > 1 ? power / s->bus : 0) - 1e-5 * s->bus) / BUS * dt;
    if (s->bus < 0) s->bus = 0;
#ifdef XR60
    if (s->bus < lower_bus(s) - 2) s->bus = lower_bus(s) - 2;                           /* the diode between them. Without it a unit that waits long drains its bus: E026 */
#endif
    power = RATIO * s->battery * s->stage * (s->stage > 0 ? 1 / LOSS : LOSS);
    s->watts += (power - s->watts) * PERIOD / 2 / CLOCK / 0.05;
}

static void adc(dsp_t *s)
{
    int way = s->mem[GPIO + 1] >> 14 & 3;                                               /* pins 30 and 31 switch most inputs between four sources */
    double wave = sqrt(2) * sin(2 * M_PI * s->angle), l1 = terminal(s, 0, wave), l2 = terminal(s, 1, wave), grid = l1 - l2, noise, in[32];

    for (int i = 0; i < 32; i++) in[i] = 2048;                                          /* zero, for everything that can be negative */
    in[B + 3] = PV_AMP * s->boost1;                                                     /* DSP 2B insists on 0 at its start */
    in[D + 3] = PV_AMP * s->boost2;
    in[A + 5] = PV_AMP * s->boost3;
    s->sensed += (grid - s->sensed) * PERIOD / 2 / CLOCK / SENSE;
    in[A + 3] += 4.545 * hypot(1, 2 * M_PI * s->hz * SENSE) * s->sensed;                 /* the scale includes what the filter takes */
    in[A] += BATTERY_AMP * RATIO * s->stage * (s->stage > 0 ? 1 / LOSS : LOSS);
    in[D + 4] += 4.555 * (s->out1 - s->out2);
    noise = s->cycles / PERIOD / 8 & 1 ? 1 : -1;                                        /* the CLA's gain of a leg stays 0 until its current isn't (0x82a4) */
    in[A + 4] += AMP * s->amps1 + noise;
    in[B + 4] -= AMP * s->amps2 + noise;
    if (way == 0) {
        in[A + 2] = s->string1 / PV_VOLT;
        in[B + 2] = s->string2 / PV_VOLT;
        in[D + 5] = s->string3 / PV_VOLT;
    }
    if (way == 0 || way == 2) in[B] = s->bus / 2 / HALF_VOLT;                             /* the two halves */
    if (way == 1 || way == 3) in[B] += 4.555 * (way == 3 ? l1 : l2);
    if (way == 0) {
        /* The insulation test (0x8e25e): GPIO93 and then GPIO92 ties one side of the PV to earth through a resistor, and this reading moves. The DSP calculates
         * a resistance from the difference; this is its formula the other way round, for a difference centred on zero. */
        double step = INSULATION_BUS * s->bus * s->insulation / (40000 + INSULATION_OWN * s->insulation) / INSULATION_COUNT;

        in[B + 1] += ((s->mem[GPIO + 0x11] >> 12 & 1) - (s->mem[GPIO + 0x11] >> 13 & 1)) * step / 2;
    }
    if (way == 1) in[D + 5] = s->battery / BATTERY_VOLT;
    if (way == 3) in[B + 1] = lower_bus(s) / LOWER_VOLT;                    /* the battery's side of the transformer */
    if (!relays(s)) {                                                                   /* the voltage across them; 0 once both are closed */
        if (way == 0) in[A + 1] += 4.555 * (l1 - s->own1);
        if (way == 2) in[A + 1] += 4.555 * (l2 - s->own2);
    }
    if (way == 2 && s->mem[GPIO + 0x11] >> 11 & 1) in[B + 1] -= GFCI_TEST * s->coil;              /* GPIO91 sends a test current through the residual current sensor */
    if (way == 2) {                                                                     /* the clamps on the grid line, L1 and L2; from the grid is positive */
        in[A + 2] += CLAMP * ((bypass(s) ? leg_load(s) * s->out1 : 0) - (relays(s) ? s->amps1 : 0));
        in[B + 2] += CLAMP * ((bypass(s) ? leg_load(s) * s->out2 : 0) - (relays(s) ? s->amps2 : 0));
    }
    if (way >= 2) {
        in[D + 1] += 4.555 * s->out1;
        in[D + 2] += 4.555 * s->out2;
    }
    for (int i = 0; i < 32; i++) {
        double v = in[i] + s->add[way][i] + 0.5;

        s->mem[ADC_RESULTS + i / 8 * 32 + i % 8] = v < 0 ? 0 : v > 4095 ? 4095 : (int)v;
    }
}

/* ---- time */

static uc_err go(uc_engine *uc, dsp_t *s, int n)
{
    uc_err e;

    s->budget = n;
    s->cla_known = 0;
    while ((e = uc_emu_start(uc, 2 * (uint64_t)rd(uc, UC_C28X_REG_PC), 2 * NOWHERE, 0, 0)) == UC_ERR_INSN_INVALID) {
        uint32_t pc = rd(uc, UC_C28X_REG_PC);

        if (s->mem[pc] != IACK) break;                                                  /* the one instruction the core doesn't have: starts CLA tasks */
        for (int i = 0; i < 8; i++) {
            if (s->mem[pc + 1] & s->mem[MIER] & 1 << i) cla_run(s, i);
        }
        s->cla_known = 0;
        wr(uc, UC_C28X_REG_PC, pc + 2);
    }
    return e;
}

static void raise(uc_engine *uc, int bits, uint32_t vector)
{
    if (vector) wr(uc, UC_C28X_REG_PIEVECT, vector);
    wr(uc, UC_C28X_REG_IFR, rd(uc, UC_C28X_REG_IFR) | bits);
}

/* What the other CPU says. Known from how the DSP reads it (0x9b7da): four temperatures in 0.1 C, and the grid in 0.1 V. The rest is 0, and how
 * often it sends is a guess: the DSP allows it about 10 rounds of its own task. */
static void peer_frame(dsp_t *s)
{
    double temp[] = {s->temp1, s->temp2, s->temp3, s->temp4};
    static const int at[] = {2, 4, 12, 14};
    uint8_t *f = s->peer_frame;
    uint16_t crc = 0xFFFF;
    int v = (int)((s->island ? s->crest / sqrt(2) : s->grid) * 10 + 0.5);

    memset(f, 0, PEER_FRAME);
    f[0] = 'T';
    f[6] = v >> 8;
    f[7] = v;
    for (int i = 0; i < 4; i++) {
        v = (int)floor(temp[i] * 10 + 0.5);
        f[at[i]] = v >> 8;
        f[at[i] + 1] = v;
    }
    for (int i = 0; i < PEER_FRAME - 2; i++) {
        crc ^= f[i];
        for (int k = 0; k < 8; k++) crc = crc & 1 ? crc >> 1 ^ 0xA001 : crc >> 1;
    }
    f[PEER_FRAME - 2] = crc >> 8;
    f[PEER_FRAME - 1] = crc;
}

/* The parallel cable's share of a pass: a frame in each direction at most, about 150 bits at 500 kbit/s each, and this unit's own wires, which it reads too. */
static void cable(dsp_t *s)
{
    enum { FRAME = 36000 };
    int own = s->mem[GPIO + 9] >> 10 & 1, high = own && !s->sync_other, on = s->cable == 1 && s->mem[CAN] && !(s->mem[CAN] & 1);
    trace_t *t = &s->trace[s->trace_n % TRACE];

    if (s->sync_was && !high) {
        put32(s, ECAP3 + 4, own ? s->sync_at : s->cycles);
        s->sync_edge = 1;
    }
    s->sync_was = high;
    if (s->can_until && s->cycles >= s->can_until) {
        if (s->can_sender) {
            object_t *o = s->object + s->can_sender;
            frame_t *f = &s->sent[s->sent_n];
            if (s->sent_n < FRAMES) {
                f->at = s->ms;
                f->id = o->arb & ID;
                f->len = o->ctl & 15;
                memcpy(f->data, o->data, 8);
                s->sent_n++;
            }
            o->ctl &= ~(REQUEST | NEW);
            if (o->ctl & TX_INT) o->ctl |= PENDING;
        } else {
            frame_t *f = &s->due[s->due_first++ % FRAMES];
            object_t o = {f->id, 0, f->len};
            memcpy(o.data, f->data, 8);
            can_receive(s, &o);
            s->due_n--;
        }
        s->can_until = 0;
    }
    if (on && !s->can_until) {                                                          /* the lowest identifier goes first */
        uint32_t best = s->due_n ? s->due[s->due_first % FRAMES].id : ~0u;
        s->can_sender = 0;
        for (int n = 1; n <= 32; n++) {
            object_t *o = s->object + n;
            if (!(o->arb & VALID && o->arb & TRANSMIT && o->ctl & REQUEST)) continue;
            if ((o->arb & ID) < best) {
                best = o->arb & ID;
                s->can_sender = n;
            }
            break;                                                                      /* of one unit the lowest object */
        }
        if (best != ~0u) s->can_until = s->cycles + FRAME;
    }
    for (int i = 0; i < 2; i++) {
        double out = i ? s->out2 : s->out1;
        t->v[i] = i ? s->term2 : s->term1;
        t->i[i] = (relays(s) ? i ? s->amps2 : s->amps1 : 0) - (bypass(s) ? leg_load(s) * out : 0);
    }
    t->low = !(s->mem[GPIO + 9] >> 12 & 1);
    s->trace_n++;
}

/* One PWM period: two rounds of ADC and CLA, the fast loop's interrupt at the counter's zero, then whichever other interrupt is due. PIE takes one
 * at a time. */
static uc_err pass(uc_engine *uc, dsp_t *s)
{
    uint16_t *m = s->mem;
    double before = s->term1 - s->term2, now;
    int n = (int)(s->tick * (double)PERIOD * 1000 / CLOCK);
    double old = s->angle;
    uc_err e;

    s->cycles += PERIOD;
    if ((int64_t)(s->cycles / CLOCK * 1000) != s->ms) {
        s->ms++;
        if (m[TCR2] & 0x4000) {                                                         /* timer 2's interrupt is on */
            raise(uc, INT14, 0);
            s->ticks++;
        }
    }
    if (s->sending && !--s->sending) s->tx_irq = 1;
    if (s->wait) s->wait--;
    if (s->rx_n && !s->have && !s->wait) {
        s->byte = s->rx[s->rx_first];
        s->rx_first = (s->rx_first + 1) % QUEUE;
        s->rx_n--;
        s->have = s->rx_irq = 1;
        s->wait = BYTE;
    }
    if (s->peer_sending && !--s->peer_sending) s->peer_tx_irq = 1;
    if (s->peer_wait) s->peer_wait--;
    if (s->peer && !s->peer_wait && !s->peer_have) {
        if (s->peer_sent == PEER_FRAME) s->peer_sent = 0;
        if (!s->peer_sent) peer_frame(s);
        s->peer_sent++;
        s->peer_have = s->peer_rx_irq = 1;
        s->peer_wait = s->peer_sent < PEER_FRAME ? PEER_BYTE : s->peer * 20 - PEER_FRAME * PEER_BYTE;
        if (s->peer_wait < PEER_BYTE) s->peer_wait = PEER_BYTE;
    }
    for (int half = 0; half < 2; half++) {
        s->angle += s->hz * PERIOD / 2 / CLOCK;
        if (s->power && m[PWM1 + ETSEL] & 0x800 && m[MIER] & 1) {
            output(s);
            adc(s);
            cla_run(s, 0);
        }
    }
    if (s->cla_bad) return UC_ERR_INSN_INVALID;
    if (s->cable) cable(s);
    now = s->term1 - s->term2;
    s->crest = fabs(now) > s->crest ? fabs(now) : s->crest * (1 - PERIOD / CLOCK / 0.05);
    if (s->island && s->power && before < 0 && now >= 0 && s->crest > 56) {
        put32(s, ECAP1 + 4, s->cycles - (int64_t)(PERIOD * now / (now - before)));
        m[ECAP1 + 0x17] |= 3;
    }
    if (!s->island && old < 1 && s->angle >= 1 && s->power && s->grid > 40) {
        put32(s, ECAP1 + 4, s->cycles - (int64_t)((s->angle - 1) / s->hz * CLOCK));
        m[ECAP1 + 0x17] |= 3;                                                           /* the fast loop polls it. eCAP2: the generator; eCAP3: another unit */
    }
    s->angle -= floor(s->angle);
    if (s->power && m[PWM1 + ETSEL] & 8 && m[PIEIER3] & 1) {
        if (rd(uc, UC_C28X_REG_IFR) & PIE_INTS) {
            s->missed++;
        } else {
            raise(uc, INT3, PWM_ZERO);
            s->passes++;
        }
    }
    if (m[PWM1 + TZEINT] & OST && (m[PWM1 + TZFLG] & (OST | 1)) == OST && m[PIEIER2] & 1) {
        if ((e = go(uc, s, n / 2))) return e;
        n -= n / 2;
        if (!(rd(uc, UC_C28X_REG_IFR) & PIE_INTS)) {
            m[PWM1 + TZFLG] |= 1;                                                       /* no more until the App clears it */
            raise(uc, INT2, PWM_TRIPPED);
        }
    }
    if (s->rx_irq || s->tx_irq) {
        if ((e = go(uc, s, n / 2))) return e;
        n -= n / 2;
        if (!(rd(uc, UC_C28X_REG_IFR) & PIE_INTS)) {
            if (s->rx_irq && m[PIEIER9] & 4) {
                raise(uc, INT9, ARM_BYTE_IN);
                s->rx_irq = 0;
            } else if (s->tx_irq && m[SCIB + 4] & 1 && m[PIEIER9] & 8) {
                raise(uc, INT9, ARM_BYTE_OUT);
                s->tx_irq = 0;
            }
        }
    }
    if (s->sync_edge || (s->cable && !s->can_flag && m[CAN + 1] & 2 && m[CAN + 0x50] & 2 && can_pending(s))) {
        if ((e = go(uc, s, n / 2))) return e;
        n -= n / 2;
        if (!(rd(uc, UC_C28X_REG_IFR) & PIE_INTS)) {
            if (s->sync_edge && m[PIEIER4] & 4) {
                raise(uc, INT4, SYNC_EDGE);
                s->sync_edge = 0;
            } else if (!s->can_flag && can_pending(s) && m[PIEIER9] & 0x80) {
                raise(uc, INT9, CAN_FRAME);
                s->can_flag = 1;
            }
        }
    }
    if (s->peer_rx_irq || s->peer_tx_irq) {
        if ((e = go(uc, s, n / 2))) return e;
        n -= n / 2;
        if (!(rd(uc, UC_C28X_REG_IFR) & PIE_INTS)) {
            if (s->peer_rx_irq && m[PIEIER8] & 0x10) {
                raise(uc, INT8, PEER_BYTE_IN);
                s->peer_rx_irq = 0;
            } else if (s->peer_tx_irq && m[SCIC + 4] & 1 && m[PIEIER8] & 0x20) {
                raise(uc, INT8, PEER_BYTE_OUT);
                s->peer_tx_irq = 0;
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
