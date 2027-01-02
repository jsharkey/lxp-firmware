/* The CLA, the DSP's second core, on a Unicorn engine of its own. For dsp18k_link_native.c, whose interpreter (cla_interpret) stays as the reference.
 *
 * The chip's two cores share memory, and so do the two engines: both are mapped onto `mem`. A task runs to its MSTOP at once, and then
 * cla_cycles says how long it takes; pass() runs it that much later. What differs from the C28x's engine is only that GPIO registers alone have side effects here (cla_load, cla_store).
 *
 * For looking into a surprising result, and never on by itself, LXP_CLA when the DSP is made:
 *   check       Unicorn and the interpreter, for every task: registers and the 64K words that the CLA can reach must be the same, or the DSP stops
 *   interpret   the interpreter alone, five times as slow */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

#ifndef UC_C28X_HAS_CLA
#error "This Unicorn is from before the CLA. Run tools/dsp_unicorn/install.sh"
#endif

/* mr, mstf and mar, which lie in dsp_t as in UC_C28X_REG_CLA_STATE */
enum { REGS = 24 };
_Static_assert(offsetof(dsp_t, mstf) == offsetof(dsp_t, mr) + 16 && offsetof(dsp_t, mar) == offsetof(dsp_t, mr) + 20, "the CLA's registers");
static void *registers(dsp_t *s) { return (char *)s + offsetof(dsp_t, mr); }

enum { CLA_CODE = 0x8800, CLA_END = 0xB000, CLA_REACH = 0x10000 };                      /* LS1 to LS5, the RAM that the C28x loads its program into */

typedef struct {
    uc_engine *uc, *c28x;
    uint32_t perms;                                     /* of its program's RAM on the C28x, without the protection below */
    int check;
    int64_t checked;
    uint16_t code[CLA_END - CLA_CODE];                  /* what has been translated */
    uint16_t before[CLA_REACH], after[CLA_REACH];
} cla_engine_t;

static uint64_t cla_io_read(uc_engine *uc, uint64_t offset, unsigned size, void *page)
{
    return cla_load(owner, (uintptr_t)page + offset / 2, size);
}

static void cla_io_write(uc_engine *uc, uint64_t offset, unsigned size, uint64_t v, void *page)
{
    cla_store(owner, (uintptr_t)page + offset / 2, size, v);
}

/* The C28x loads the CLA's program into RAM, where it then stays: on the chip it can't write there any more. We don't rely on it. That RAM is read-only on
 * the C28x's engine from when it was compared, and a write makes it writable again and has it compared before the next task. */
static bool cla_written(uc_engine *uc, uc_mem_type type, uint64_t at, int size, int64_t v, void *user)
{
    dsp_t *s = user;
    cla_engine_t *c = s->cla;

    s->cla_known = 0;
    return !uc_mem_protect(uc, 2 * CLA_CODE, 2 * (CLA_END - CLA_CODE), c->perms);
}

static uc_err cla_protect(cla_engine_t *c)
{
    uc_mem_region *r;
    uint32_t n, perms = 0;
    uc_err e = uc_mem_regions(c->c28x, &r, &n);

    if (e) return e;
    for (uint32_t i = 0; i < n; i++) {
        if (r[i].begin <= 2 * CLA_CODE && r[i].end >= 2 * CLA_CODE) perms = r[i].perms;
    }
    uc_free(r);
    if (!(perms & UC_PROT_WRITE)) return UC_ERR_OK;
    c->perms = perms;
    return uc_mem_protect(c->c28x, 2 * CLA_CODE, 2 * (CLA_END - CLA_CODE), perms & ~UC_PROT_WRITE);
}

static uc_err cla_open(uc_engine *c28x, dsp_t *s)
{
    static const struct { uint32_t base; int kind; } map[] = {
        {0, DATA}, {GPIO & ~0x7FF, IO}, {(GPIO & ~0x7FF) + 0x800, DATA}, {CLA_CODE, CODE}, {CLA_END, DATA}, {CLA_REACH, 0} };
    const char *how = getenv("LXP_CLA");
    uint32_t yes = 1;
    cla_engine_t *c;
    uc_hook hook;
    uc_err e;

    if (how && !*how) how = NULL;
    if (how && !strcmp(how, "interpret")) {
        fprintf(stderr, "LXP_CLA=interpret: the CLA runs on the old interpreter, for investigating only\n");
        return UC_ERR_OK;
    }
    if (how && strcmp(how, "check")) {
        fprintf(stderr, "LXP_CLA=%s: there is only check and interpret\n", how);
        return UC_ERR_ARG;
    }
    if (!(c = calloc(1, sizeof *c))) return UC_ERR_NOMEM;
    if ((e = uc_open(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN, &c->uc))) { free(c); return e; }
    c->check = how != NULL;
    c->c28x = c28x;
    uc_ctl_set_tcg_buffer_size(c->uc, 16 << 20);
    e = uc_reg_write(c->uc, UC_C28X_REG_CLA, &yes);
    for (int i = 0; !e && map[i].base < CLA_REACH; i++) {
        uint64_t at = 2 * (uint64_t)map[i].base, size = 2 * (uint64_t)map[i + 1].base - at;
        void *base = (void *)(uintptr_t)map[i].base;
        e = map[i].kind == IO ? uc_mmio_map(c->uc, at, size, cla_io_read, base, cla_io_write, base)
                              : uc_mem_map_ptr(c->uc, at, size, map[i].kind, s->mem + map[i].base);
    }
    if (!e) e = uc_hook_add(c28x, &hook, UC_HOOK_MEM_WRITE_PROT, (void *)cla_written, s, 2 * CLA_CODE, 2 * CLA_END - 1);
    if (e) { uc_close(c->uc); free(c); return e; }
    s->cla = c;
    return e;
}

void cla_close(void *cla)
{
    cla_engine_t *c = cla;

    uc_close(c->uc);
    free(c);
}

/* -1: the interpreter runs everything; otherwise how many tasks were run on both */
int64_t cla_checked(const dsp_t *s) { return s->cla ? ((cla_engine_t *)s->cla)->checked : -1; }

static void cla_unicorn(dsp_t *s, int task)
{
    enum { LIMIT = 1000000 };
    cla_engine_t *c = s->cla;
    int words;
    uc_err e = UC_ERR_OK;

    if (!s->cla_known) {                                /* written since, or a new run: others may have changed it between runs */
        if (memcmp(c->code, s->mem + CLA_CODE, sizeof c->code)) {
            memcpy(c->code, s->mem + CLA_CODE, sizeof c->code);
            uc_ctl_flush_tb(c->uc);
        }
        e = cla_protect(c);
        s->cla_known = 1;
    }
    uc_reg_write(c->uc, UC_C28X_REG_CLA_STATE, registers(s));
    wr(c->uc, UC_C28X_REG_BUDGET, LIMIT);
    if (!e) e = uc_emu_start(c->uc, 2 * (uint64_t)s->mem[MVECT + task], 2 * (uint64_t)NOWHERE, 0, 0);
    uc_reg_read(c->uc, UC_C28X_REG_CLA_STATE, registers(s));
    words = LIMIT - (int32_t)rd(c->uc, UC_C28X_REG_BUDGET);
    s->cla_cycles = words / 2;                           /* each instruction has two words and takes a cycle */
    if (e || words >= LIMIT) {
        s->cla_bad = 1u << 16 | (rd(c->uc, UC_C28X_REG_PC) & 0xFFFF);
        fprintf(stderr, "CLA task %d stopped at %#x: %s\n", task + 1, s->cla_bad & 0xFFFF, uc_strerror(e));
    }
}

static void cla_interpreted(dsp_t *s, int task)
{
    int64_t before = s->cla_steps;

    cla_interpret(s, task);
    s->cla_cycles = s->cla_steps - before;
}

static void cla_task(dsp_t *s, int task)
{
    cla_engine_t *c = s->cla;
    uint32_t first[REGS / 4], got[REGS / 4], want[REGS / 4];
    int64_t cycles;

    if (!c || !c->check) {
        if (c) cla_unicorn(s, task); else cla_interpreted(s, task);
        return;
    }
    memcpy(first, registers(s), REGS);
    memcpy(c->before, s->mem, sizeof c->before);
    cla_unicorn(s, task);
    cycles = s->cla_cycles;
    memcpy(got, registers(s), REGS);
    memcpy(c->after, s->mem, sizeof c->after);
    memcpy(registers(s), first, REGS);
    memcpy(s->mem, c->before, sizeof c->before);
    cla_interpreted(s, task);
    memcpy(want, registers(s), REGS);
    c->checked++;
    if (!memcmp(got, want, REGS) && !memcmp(c->after, s->mem, sizeof c->after) && cycles == s->cla_cycles) return;
    fprintf(stderr, "CLA task %d, run %lld: Unicorn and the interpreter differ\n", task + 1, (long long)s->cla_runs);
    if (cycles != s->cla_cycles) fprintf(stderr, "  cycles: %lld and %lld\n", (long long)cycles, (long long)s->cla_cycles);
    for (int i = 0; i < REGS / 4; i++) {
        if (got[i] != want[i]) fprintf(stderr, "  %s: %#x and %#x\n", ((const char *[]){"MR0", "MR1", "MR2", "MR3", "MSTF", "MAR1:MAR0"})[i], got[i], want[i]);
    }
    for (int i = 0, n = 0; i < CLA_REACH && n < 8; i++) {
        if (c->after[i] != s->mem[i]) { n++; fprintf(stderr, "  word %#x: %#x and %#x\n", i, c->after[i], s->mem[i]); }
    }
    s->cla_bad = 1u << 16 | s->mem[MVECT + task];
}

static void cla_run(dsp_t *s, int task)
{
    s->cla_runs++;
    cla_task(s, task);
}

/* For tools/dsp_unicorn/cla_check.py: task 1 once, with a program that the caller has put into memory. 0: it went well. */
int cla_once(dsp_t *s)
{
    owner = s;
    s->cla_bad = s->cla_known = 0;
    cla_run(s, 0);
    return s->cla_bad;
}
