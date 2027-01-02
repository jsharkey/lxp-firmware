/* Skips idle loops of an emulated Cortex-M, exactly: the state afterwards is bit for bit what it would have been. For arm_sim_native.c and
 * bms_sim_native.c.
 *
 * At one block of code, the anchor, outside interrupts: if the registers, all RAM and the peripheral registers written since are what they
 * were on the visit before, and nothing with a side effect happened in between, the machine will go round the same way until the next event.
 * So the engine adds as many whole rounds to its instruction counter as fit before that event, and the rest runs normally.
 *
 * Nothing about the firmware is known. The anchor is found by trial: a bad one costs time, never correctness. The engine has to
 *   - call idle_event() whenever something from outside may have changed the machine, and before each run;
 *   - set `dirty` for whatever acts beyond RAM and plain registers (idle_touch() is for those), or reads something that changes by itself;
 *   - give all RAM that the firmware can write to idle_region();
 *   - put state of its own that matters into `own`.
 *
 * One thing may differ: the idle task of uC/OS-III, in the Apps of the 18kPV, XR 60 and GridBOSS, counts its rounds in a word of RAM, and the OS
 * works out the CPU load from it. idle_counter() names that word; skipping n rounds adds n to it.
 *
 * Looking must stay cheap where there is nothing to find: RAM is only copied once the registers are
 * those of the visit before, and a machine that never repeats is looked at less often. Both only make it skip less, never more. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <unicorn/unicorn.h>

enum { IDLE_REGS = 52, IDLE_TOUCHED = 32, IDLE_REGIONS = 16, IDLE_TRIES = 64, IDLE_MISSES = 64, IDLE_CHUNK = 256,
       IDLE_VAIN = 1024, IDLE_REST = 16 };      /* after so many events without a skip, look only after every 16th */

typedef struct { uint64_t at; uint8_t *now; uint8_t *then; uint32_t size; } idle_region_t;
typedef struct {
    int64_t skips, skipped;                     /* how often, and how many instructions: idle_stats() */
    uint64_t anchor;
    int64_t when, own[3];
    int32_t valid, dirty, tries, misses, n_touched, n_regions, off, copied;             /* copied: the regions' copies are from the visit before */
    uint32_t vain;                              /* events since the last skip */
    uint32_t regs[IDLE_REGS], touched[IDLE_TOUCHED], value[IDLE_TOUCHED];
    idle_region_t region[IDLE_REGIONS];
    uint32_t *count, counter;                   /* an RTOS's count of its idle rounds, which may go up by one: idle_counter() */
} idle_t;

static int idle_ids[IDLE_REGS] = {
    UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_XPSR, UC_ARM_REG_PRIMASK, UC_ARM_REG_BASEPRI, UC_ARM_REG_PSP, UC_ARM_REG_FPSCR};

void *idle_new(void)
{
    for (int i = 0; i < 13; i++) idle_ids[7 + i] = UC_ARM_REG_R0 + i;
    for (int i = 0; i < 32; i++) idle_ids[20 + i] = UC_ARM_REG_S0 + i;
    return calloc(1, sizeof(idle_t));
}

void idle_free(idle_t *d)
{
    for (int i = 0; i < d->n_regions; i++) free(d->region[i].then);
    free(d);
}

/* Memory at address `at` that the firmware can write to; `now` is where Unicorn keeps it. Without room for it, no more skipping. */
void idle_region(idle_t *d, uint64_t at, uint8_t *now, uint32_t size)
{
    uint8_t *then = d->n_regions < IDLE_REGIONS ? malloc(size) : NULL;

    d->valid = 0;
    if (!then) { d->off = 1; return; }
    memcpy(then, now, size);
    d->region[d->n_regions++] = (idle_region_t){at, now, then, size};
}

void idle_region_gone(idle_t *d, uint64_t at)
{
    for (int i = 0; i < d->n_regions; i++) {
        if (d->region[i].at == at) {
            free(d->region[i].then);
            d->region[i] = d->region[--d->n_regions];
            d->valid = 0;
            return;
        }
    }
}

/* The word that an RTOS's idle task counts its rounds in, and that nothing in the round reads but that. Skipping n rounds adds n to it. */
void idle_counter(idle_t *d, uint32_t at) { d->counter = at; }

void idle_off(idle_t *d) { d->off = 1; }

/* Something with a side effect happened in this round. */
void idle_dirty(idle_t *d) { d->dirty = 1; }

void idle_stats(const idle_t *d, int64_t *out) { out[0] = d->skips; out[1] = d->skipped; out[2] = d->anchor; }

static inline void idle_event(idle_t *d)
{
    d->misses += d->tries < IDLE_TRIES;         /* a stretch without a skip counts against the anchor: it may never be reached */
    d->valid = d->tries = 0;
    if (++d->vain > IDLE_VAIN && d->vain % IDLE_REST) d->tries = IDLE_TRIES;
}

/* The plain 32-bit register at `a` holds `value` and is about to be written. */
static inline void idle_touch(idle_t *d, uint32_t a, uint32_t value)
{
    if (!d->valid || d->dirty) return;
    for (int i = 0; i < d->n_touched; i++) {
        if (d->touched[i] == a) return;
    }
    if (d->n_touched == IDLE_TOUCHED) { d->dirty = 1; return; }
    d->touched[d->n_touched] = a;
    d->value[d->n_touched++] = value;
}

/* The regions are the same but for the counter, which went up by one? */
static int idle_ram(idle_t *d)
{
    d->count = NULL;
    for (int n = 0; n < d->n_regions; n++) {
        idle_region_t *g = &d->region[n];
        uint32_t at = d->counter - (uint32_t)g->at, a, b;
        if (!d->counter || d->counter < g->at || at + 4 > g->size) {
            if (memcmp(g->now, g->then, g->size)) return 0;
            continue;
        }
        memcpy(&a, g->then + at, 4);
        memcpy(&b, g->now + at, 4);
        if (b != a + 1 && b != a) return 0;
        if (memcmp(g->now, g->then, at) || memcmp(g->now + at + 4, g->then + at + 4, g->size - at - 4)) return 0;
        if (b != a) d->count = (uint32_t *)(g->now + at);
    }
    return 1;
}

/* The same as on the visit before? If not, makes the copies current for the next visit, as far as that can succeed. */
static int idle_same(uc_engine *uc, idle_t *d, const int64_t own[3], uint32_t (*reg)(void *, uint32_t), void *ud)
{
    uint32_t r[IDLE_REGS];
    int regs, same;

    for (int i = 0; i < IDLE_REGS; i++) {
        r[i] = 0;
        uc_reg_read(uc, idle_ids[i], &r[i]);
    }
    regs = !memcmp(r, d->regs, sizeof r) && !memcmp(own, d->own, sizeof d->own);
    same = regs && d->copied && d->valid && !d->dirty;
    for (int i = 0; same && i < d->n_touched; i++) same = reg(ud, d->touched[i]) == d->value[i];
    same = same && idle_ram(d);
    if (same) return 1;
    d->copied = regs;
    for (int n = 0; regs && n < d->n_regions; n++) {
        idle_region_t *g = &d->region[n];
        for (uint32_t i = 0; i < g->size; i += IDLE_CHUNK) {
            uint32_t size = g->size - i < IDLE_CHUNK ? g->size - i : IDLE_CHUNK;
            if (memcmp(g->then + i, g->now + i, size)) memcpy(g->then + i, g->now + i, size);
        }
    }
    memcpy(d->regs, r, sizeof r);
    memcpy(d->own, own, sizeof d->own);
    return 0;
}

/* From the block hook, for code outside interrupts with nothing pending; `now` is the instruction counter, this block included. Returns the
 * length of one round if the machine is going round in circles, or 0. */
static inline int64_t idle_round(uc_engine *uc, idle_t *d, uint64_t pc, int64_t now, const int64_t own[3], uint32_t (*reg)(void *, uint32_t), void *ud)
{
    if (d->off || d->tries >= IDLE_TRIES) return 0;                                     /* enough until the next event */
    if (pc != d->anchor) {
        if (d->anchor && d->misses < IDLE_MISSES) return 0;
        d->anchor = pc;
        d->misses = d->valid = 0;
    }
    d->tries++;
    if (idle_same(uc, d, own, reg, ud)) {
        d->misses = 0;
        d->tries = IDLE_TRIES;
        return now - d->when;
    }
    d->misses++;
    d->when = now;
    d->valid = 1;
    d->dirty = d->n_touched = 0;
    return 0;
}

static inline int64_t idle_skip(idle_t *d, int64_t round, int64_t room)
{
    int64_t n = round > 0 && room > 0 ? room / round * round : 0;

    if (n > 0) d->vain = 0;
    if (n > 0 && d->count) *d->count += (uint32_t)(n / round);
    d->skips += n > 0;
    d->skipped += n;
    return n;
}
