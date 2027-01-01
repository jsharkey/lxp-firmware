/*
 * Interrupts, TRAP, IDLE and peripheral hooks of the Unicorn C28x core, on
 * hand assembled code.  Every address given to Unicorn is a word address * 2.
 */
#include <stdio.h>
#include <string.h>
#include <unicorn/unicorn.h>

#define B(word) ((uint64_t)(word) * 2)
#define NONE 0x3ffffe   /* an "until" that is never reached */

static int failed;
#define CHECK(got, want) do { long g = (got), w = (want); \
    if (g != w) { failed = 1; printf("line %d: %s = %#lx, want %#lx\n", __LINE__, #got, g, w); } } while (0)
#define OK(call) CHECK(call, UC_ERR_OK)

static uint32_t reg(uc_engine *uc, int r) { uint32_t v = 0; uc_reg_read(uc, r, &v); return v; }
static void set(uc_engine *uc, int r, uint32_t v) { uc_reg_write(uc, r, &v); }
static uint16_t rd(uc_engine *uc, uint32_t w) { uint16_t v = 0; OK(uc_mem_read(uc, B(w), &v, 2)); return v; }
static uint32_t rd32(uc_engine *uc, uint32_t w) { uint32_t v = 0; OK(uc_mem_read(uc, B(w), &v, 4)); return v; }
static void code(uc_engine *uc, uint32_t w, const uint16_t *c, int n) { OK(uc_mem_write(uc, B(w), c, n * 2)); }
#define CODE(uc, w, ...) do { const uint16_t c_[] = { __VA_ARGS__ }; code(uc, w, c_, sizeof(c_) / 2); } while (0)

static uc_engine *new(void)
{
    uc_engine *uc;
    uint32_t vec = 0x200;

    OK(uc_open(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN, &uc));
    OK(uc_mem_map(uc, 0, 0x4000, UC_PROT_ALL));         /* words 0 to 0x1fff */
    set(uc, UC_C28X_REG_VECBASE, 0x1000);
    OK(uc_mem_write(uc, B(0x1002), &vec, 4));           /* INT1 */
    vec = 0x210; OK(uc_mem_write(uc, B(0x1004), &vec, 4));  /* INT2 */
    vec = 0x220; OK(uc_mem_write(uc, B(0x1800), &vec, 4));  /* a PIE vector */
    vec = 0x230; OK(uc_mem_write(uc, B(0x1000 + 2 * 20), &vec, 4)); /* USER1 */
    set(uc, UC_C28X_REG_SP, 0x401);
    CODE(uc, 0x200, 0x0a00, 0x7602);                    /* INC @0; IRET */
    CODE(uc, 0x210, 0x0a01, 0x7602);                    /* INC @1; IRET */
    CODE(uc, 0x220, 0x0a02, 0x7602);                    /* INC @2; IRET */
    CODE(uc, 0x230, 0x0a03, 0x0200, 0x7602);            /* INC @3; MOVB ACC,#0; IRET */
    return uc;
}

struct irq { int blocks, every, raised; };

static void block(uc_engine *uc, uint64_t addr, uint32_t size, void *u)
{
    struct irq *q = u;

    if (++q->blocks % q->every == 0) {
        set(uc, UC_C28X_REG_IFR, reg(uc, UC_C28X_REG_IFR) | 1);
        q->raised++;
    }
}

static void interrupts(void)
{
    uc_engine *uc = new();
    uc_hook h;
    struct irq q = { .every = 7 };

    /* MOVW DP,#1; OR IER,#1; CLRC INTM; 1: ADDB ACC,#1; SB 1b */
    CODE(uc, 0x100, 0x761f, 1, 0x7623, 1, 0x2910, 0x0901, 0x6fff);
    OK(uc_hook_add(uc, &h, UC_HOOK_BLOCK, block, &q, 1, 0));
    OK(uc_emu_start(uc, B(0x100), B(NONE), 0, 30000));
    printf("%d interrupts raised, loop ran %u times\n", q.raised, reg(uc, UC_C28X_REG_ACC));
    CHECK(q.raised > 1000, 1);
    /* the last one may still be pending or running */
    int n = rd(uc, 0x40);
    CHECK(q.raised - n <= 1, 1);
    /* 3 set-up instructions, 2 per handler, 2 per time round the loop */
    int left = 30000 - 3 - 2 * n - 2 * (int)reg(uc, UC_C28X_REG_ACC);
    CHECK(left >= -2 && left <= 2, 1);
    OK(uc_close(uc));
}

static void entry_and_return(void)
{
    uc_engine *uc = new();
    static const int saved[] = { UC_C28X_REG_ACC, UC_C28X_REG_P, UC_C28X_REG_XT, UC_C28X_REG_DP,
        UC_C28X_REG_SP, UC_C28X_REG_ST0, UC_C28X_REG_ST1, UC_C28X_REG_IER };
    uint32_t before[8];
    int i;

    CODE(uc, 0x100, 0x7700, 0x7700, 0x7625);            /* NOP; NOP; ESTOP0 */
    set(uc, UC_C28X_REG_ACC, 0x12345678);
    set(uc, UC_C28X_REG_P, 0x9abcdef0);
    set(uc, UC_C28X_REG_XT, 0x11112222);
    set(uc, UC_C28X_REG_XAR0, 0x3333);
    set(uc, UC_C28X_REG_XAR1, 0x4444);
    set(uc, UC_C28X_REG_DP, 1);
    set(uc, UC_C28X_REG_ST0, 0xa5a5);
    set(uc, UC_C28X_REG_IER, 3);

    /* INTM = 1 masks it, and so does IER */
    set(uc, UC_C28X_REG_IFR, 3);
    set(uc, UC_C28X_REG_ST1, reg(uc, UC_C28X_REG_ST1) | 1);
    OK(uc_emu_start(uc, B(0x100), B(0x102), 0, 0));
    CHECK(reg(uc, UC_C28X_REG_IFR), 3);
    set(uc, UC_C28X_REG_ST1, reg(uc, UC_C28X_REG_ST1) & ~1u);
    set(uc, UC_C28X_REG_IER, 4);
    OK(uc_emu_start(uc, B(0x100), B(0x102), 0, 0));
    CHECK(reg(uc, UC_C28X_REG_IFR), 3);
    set(uc, UC_C28X_REG_IER, 3);
    for (i = 0; i < 8; i++) {
        before[i] = reg(uc, saved[i]);
    }

    /* Both pending: INT1 goes first.  Stop at its handler and look at the stack. */
    OK(uc_emu_start(uc, B(0x100), B(0x200), 0, 0));
    CHECK(reg(uc, UC_C28X_REG_PC), 0x200);
    CHECK(reg(uc, UC_C28X_REG_IFR), 2);
    CHECK(reg(uc, UC_C28X_REG_IER), 2);
    CHECK(reg(uc, UC_C28X_REG_ST1) & 3, 3);             /* INTM, DBGM */
    CHECK(reg(uc, UC_C28X_REG_SP), 0x401 + 1 + 14);
    CHECK(rd32(uc, 0x402), 0x1111a5a5);                 /* T:ST0 */
    CHECK(rd32(uc, 0x404), 0x12345678);                 /* ACC */
    CHECK(rd32(uc, 0x406), 0x9abcdef0);                 /* P */
    CHECK(rd32(uc, 0x408), 0x44443333);                 /* AR1:AR0 */
    CHECK(rd32(uc, 0x40a) >> 16, 1);                    /* DP:ST1 */
    CHECK(rd(uc, 0x40c), 3);                            /* IER before */
    CHECK(rd32(uc, 0x40e), 0x100);                      /* return address */

    /* Let both handlers run to the end; the return enables INT2 */
    CHECK(uc_emu_start(uc, B(0x200), B(NONE), 0, 0), UC_ERR_EXCEPTION);
    CHECK(rd(uc, 0x40), 1);
    CHECK(rd(uc, 0x41), 1);
    CHECK(reg(uc, UC_C28X_REG_IFR), 0);
    for (i = 0; i < 8; i++) {
        CHECK(reg(uc, saved[i]), before[i]);
    }

    /* TRAP #20 and back */
    CODE(uc, 0x120, 0x0034, 0x7625);
    CHECK(uc_emu_start(uc, B(0x120), B(NONE), 0, 0), UC_ERR_EXCEPTION);
    CHECK(rd(uc, 0x43), 1);
    for (i = 0; i < 8; i++) {
        CHECK(reg(uc, saved[i]), before[i]);
    }

    /* IDLE stops; the next start takes the interrupt that wakes it */
    CODE(uc, 0x130, 0x7621, 0x0901, 0x7625);            /* IDLE; ADDB ACC,#1; ESTOP0 */
    OK(uc_emu_start(uc, B(0x130), B(NONE), 0, 0));
    CHECK(reg(uc, UC_C28X_REG_PC), 0x131);
    CHECK(reg(uc, UC_C28X_REG_ACC), 0x12345678);
    set(uc, UC_C28X_REG_IFR, 1);
    CHECK(uc_emu_start(uc, B(reg(uc, UC_C28X_REG_PC)), B(NONE), 0, 0), UC_ERR_EXCEPTION);
    CHECK(rd(uc, 0x40), 2);
    CHECK(reg(uc, UC_C28X_REG_ACC), 0x12345679);
    OK(uc_close(uc));
}

struct access { char rw; uint64_t offset; unsigned size; uint64_t value; };
static struct access seen[16];
static int nseen;

static uint64_t io_read(uc_engine *uc, uint64_t offset, unsigned size, void *u)
{
    uint64_t v = size == 4 ? 0xcafe0000 | offset : 0x1200 | offset;

    seen[nseen++] = (struct access){ 'r', offset, size, v };
    return v;
}

static void io_write(uc_engine *uc, uint64_t offset, unsigned size, uint64_t value, void *u)
{
    seen[nseen++] = (struct access){ 'w', offset, size, value };
}

static uint32_t hook_pc[16];
static uint64_t hook_addr[16];
static int nhook;

static void mem(uc_engine *uc, uc_mem_type type, uint64_t addr, int size, int64_t value, void *u)
{
    hook_pc[nhook] = reg(uc, UC_C28X_REG_PC);
    hook_addr[nhook++] = addr;
}

static void peripherals(void)
{
    static const struct access want[] = {
        { 'r', 0x0a, 2, 0x120a }, { 'r', 0x0c, 4, 0xcafe000c }, { 'w', 0x10, 4, 0xcafe000c },
        { 'w', 0x16, 2, 0x000c }, { 'r', 0x18, 2, 0x1218 }, { 'w', 0x18, 2, 0x1219 },
    };
    static const uint32_t pc[] = { 0x102, 0x103, 0x104, 0x105, 0x106, 0x106 };
    uc_engine *uc = new();
    uc_hook h;
    int i;

    /* registers at words 0x6000 to 0x67ff */
    OK(uc_mmio_map(uc, B(0x6000), 0x1000, io_read, NULL, io_write, NULL));
    OK(uc_hook_add(uc, &h, UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, mem, NULL, B(0x6000), B(0x6800) - 1));
    /* MOVW DP,#0x180; MOV AL,@5; MOVL ACC,@6; MOVL @8,ACC; MOV @11,AL; INC @12; ESTOP0 */
    CODE(uc, 0x100, 0x761f, 0x180, 0x9205, 0x0606, 0x1e08, 0x960b, 0x0a0c, 0x7625);
    CHECK(uc_emu_start(uc, B(0x100), B(NONE), 0, 0), UC_ERR_EXCEPTION);
    CHECK(nseen, 6);
    CHECK(nhook, 6);
    for (i = 0; i < 6; i++) {
        CHECK(seen[i].rw, want[i].rw);
        CHECK(seen[i].offset, want[i].offset);
        CHECK(seen[i].size, want[i].size);
        CHECK(seen[i].value, want[i].value);
        CHECK(hook_addr[i], B(0x6000) + want[i].offset);
        CHECK(hook_pc[i], pc[i]);
    }
    OK(uc_close(uc));
}

/* MOVDL XT,loc32 copies the long to the next one up, and to XT.  XT's old value is lost. */
static void movdl(void)
{
    static const uint32_t mem[] = { 0x12345678, 0x9abcdef0 };
    uc_engine *uc = new();

    OK(uc_mem_write(uc, B(0x40), mem, 8));
    set(uc, UC_C28X_REG_DP, 1);
    set(uc, UC_C28X_REG_XT, 0x55555555);
    set(uc, UC_C28X_REG_PC, 0x100);
    CODE(uc, 0x100, 0xa600);                            /* MOVDL XT,@0 */
    OK(uc_emu_start(uc, B(0x100), B(0x101), 0, 1));
    CHECK(reg(uc, UC_C28X_REG_XT), 0x12345678);
    CHECK(rd32(uc, 0x40), 0x12345678);
    CHECK(rd32(uc, 0x42), 0x12345678);
    OK(uc_close(uc));
}

/* AND ACC,#0xff00<<16: the low half goes too.  The 6000XP's images use it. */
static void and_high(void)
{
    uc_engine *uc = new();

    CODE(uc, 0x100, 0x5608, 0xff00, 0x7625);
    set(uc, UC_C28X_REG_ACC, 0x92345678);
    CHECK(uc_emu_start(uc, B(0x100), B(NONE), 0, 0), UC_ERR_EXCEPTION);
    CHECK(reg(uc, UC_C28X_REG_ACC), 0x92000000);
    CHECK(reg(uc, UC_C28X_REG_ST0) >> 4 & 3, 2);        /* N, not Z */
    OK(uc_close(uc));
}

/* Stops before the block that the budget doesn't cover, and goes on from there; with blocks on two small pages. */
static void budget(void)
{
    uc_engine *uc;

    OK(uc_open(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN, &uc));
    OK(uc_ctl_set_page_size(uc, 512));
    OK(uc_mem_map(uc, 0, 0x200, UC_PROT_READ | UC_PROT_WRITE));
    OK(uc_mem_map(uc, 0x200, 0x400, UC_PROT_ALL));      /* words 0x100 to 0x2ff */
    CODE(uc, 0x1fe, 0x0a00, 0x0a00, 0x0a00, 0x6ffe);    /* INC @0, three times; SB -2, to the second */
    set(uc, UC_C28X_REG_BUDGET, 4);
    OK(uc_emu_start(uc, B(0x1fe), B(NONE), 0, 0));      /* the first four words fit, the loop's three don't */
    CHECK(reg(uc, UC_C28X_REG_PC), 0x1fe + 1);
    CHECK(rd(uc, 0), 3);
    CHECK((int32_t)reg(uc, UC_C28X_REG_BUDGET), 0);
    set(uc, UC_C28X_REG_BUDGET, 31);
    OK(uc_emu_start(uc, B(0x1ff), B(NONE), 0, 0));      /* ten rounds */
    CHECK(rd(uc, 0), 3 + 20);
    CHECK((int32_t)reg(uc, UC_C28X_REG_BUDGET), 1);
    OK(uc_close(uc));
}

static void poke(uc_engine *uc, uint32_t at, uint16_t v) { OK(uc_mem_write(uc, B(at), &v, 2)); }

/* Three interrupts at once: the PIE keeps them, sends a group's next one only after PIEACK, and none that isn't enabled. */
static void pie(void)
{
    enum { ACK = 0x2821 };                              /* MOV @0x21,#16bit: PIEACK with DP 0x33 */
    uc_engine *uc = new();

    poke(uc, 0xCE0, 1);                                 /* PIECTRL */
    poke(uc, 0xCE2 + 4, 0x41);                          /* INT3.1 and 3.7 */
    poke(uc, 0xCE2 + 16, 1);                            /* INT9.1 */
    poke(uc, 0xD60, 0x210);
    poke(uc, 0xD6C, 0x220);
    poke(uc, 0xDC0, 0x230);
    CODE(uc, 0x210, 0x761f, 0x33, ACK, 4, 0x761f, 1, 0x0a00, 0x7602);               /* INC @0 */
    CODE(uc, 0x220, 0x761f, 1, 0x0a01, 0x7602);                                     /* INC @1, and no PIEACK */
    CODE(uc, 0x230, 0x761f, 0x33, ACK, 0x100, 0x761f, 1, 0x9200, 0x9602, 0x7602);   /* @2 = @0 */
    CODE(uc, 0x100, 0x761f, 1, 0x7623, 0x104, 0x2910, 0x7700, 0x6fff);              /* OR IER,#0x104; CLRC INTM; 1: NOP; SB 1b */
    set(uc, UC_C28X_REG_PIE, 1);
    poke(uc, 0xCE3 + 4, 0x43);                          /* 3.2 isn't enabled */
    poke(uc, 0xCE3 + 16, 1);
    OK(uc_emu_start(uc, B(0x100), B(NONE), 0, 200));
    CHECK(rd(uc, 0x40), 1);
    CHECK(rd(uc, 0x41), 1);
    CHECK(rd(uc, 0x42), 1);                             /* after 3.1 */
    CHECK(rd(uc, 0xCE3 + 4), 2);
    CHECK(reg(uc, UC_C28X_REG_PIE), 1 | 4 << 16);
    poke(uc, 0xCE3 + 4, 3);
    set(uc, UC_C28X_REG_PIE, reg(uc, UC_C28X_REG_PIE));
    OK(uc_emu_start(uc, B(reg(uc, UC_C28X_REG_PC)), B(NONE), 0, 200));
    CHECK(rd(uc, 0x40), 1);                             /* waits for 3.7's PIEACK */
    poke(uc, 0xCE1, 4);
    OK(uc_emu_start(uc, B(reg(uc, UC_C28X_REG_PC)), B(NONE), 0, 200));
    CHECK(rd(uc, 0x40), 2);
    CHECK(reg(uc, UC_C28X_REG_PIE), 1);
    OK(uc_close(uc));
}

/* What code costs, counted by hand from SPRU430F */
static void cost(const char *what, int want, uint32_t at, uint32_t chip, const uint16_t *code, int words)
{
    uc_engine *uc;
    int got;

    OK(uc_open(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN, &uc));
    OK(uc_mem_map(uc, 0, 0x4000, UC_PROT_ALL));
    OK(uc_mem_map(uc, B(0x80000), 0x4000, UC_PROT_ALL));
    OK(uc_mem_write(uc, B(at), code, 2 * words));
    set(uc, UC_C28X_REG_SP, 0x400);
    set(uc, UC_C28X_REG_XAR4, 3);
    set(uc, UC_C28X_REG_CYCLES, chip);
    set(uc, UC_C28X_REG_BUDGET, 1000);
    OK(uc_emu_start(uc, B(at), B(at + words), 0, 0));
    got = 1000 - (int32_t)reg(uc, UC_C28X_REG_BUDGET);
    if (got != want) printf("%s: %d cycles\n", what, got);
    CHECK(got, want);
    OK(uc_close(uc));
}
#define COST(what, want, at, chip, ...) cost(what, want, at, chip, (uint16_t[]){__VA_ARGS__}, sizeof((uint16_t[]){__VA_ARGS__}) / 2)

static void cycles(void)
{
    enum { FLASH = 1 | 5 << 8 | 8 << 16 };              /* 5 wait states, 8 words per fetch */

    COST("3 NOP", 3, 0x200, 1, 0x7700, 0x7700, 0x7700);
    COST("MOV @7,AL; MOV AH,@7 (4.4)", 5, 0x200, 1, 0x9607, 0x9307);
    COST("with a NOP between", 5, 0x200, 1, 0x9607, 0x7700, 0x9307);
    COST("MOVZ AR0,@7; MOV AH,*XAR0 (4.4)", 5, 0x200, 1, 0x5807, 0x93c0);
    COST("with two NOPs between", 5, 0x200, 1, 0x5807, 0x7700, 0x7700, 0x93c0);
    COST("RPT #9 || ADD", 11, 0x200, 1, 0xf609, 0x0507);
    COST("SB, taken", 7, 0x200, 1, 0x6f02, 0x7700);
    COST("MOVB ACC,#0; SB NEQ, not taken; NOP", 6, 0x200, 1, 0x0200, 0x6002, 0x7700);
    COST("NOP; BANZ, three times round", 18, 0x200, 1, 0x7700, 0x000c, 0xffff);
    COST("SB in flash, taken", 12, 0x80000, FLASH, 0x6f02, 0x7700);
    COST("8 MOVs of two words in flash", 12, 0x80000, FLASH, 0x2807, 1, 0x2807, 1, 0x2807, 1, 0x2807, 1, 0x2807, 1, 0x2807, 1, 0x2807, 1, 0x2807, 1);
}

int main(void)
{
    and_high();
    movdl();
    interrupts();
    pie();
    cycles();
    entry_and_return();
    peripherals();
    budget();
    puts(failed ? "FAILED" : "all passed");
    return failed;
}
