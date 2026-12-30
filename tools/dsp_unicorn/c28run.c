/*
 * Run test cases on the Unicorn C28x core.
 *
 *   c28run CASES OUT [REF]     run every case once; with REF, skip the cases that did not finish there
 *   c28run CASES --speed N     run the cases N times over and print the time (no recording)
 *
 * CASES, little-endian u32: 'C28T', nbase, nblob, ncase; nbase + nblob times {word address, words (even), u16 data[]};
 * ncase times {regs[27], blob, flags}. flags bit 0: a single instruction, otherwise run to one of the EXITS.
 * OUT: per case {status (0 finished), regs[27], n, n times {word address, value}}: the words that changed below RAM_WORDS.
 * regs: ACC P XT XAR0-7 SP DP PC RPC ST0 ST1 IER R0H-R7H STF.
 */
#include <unicorn/unicorn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define NREG 27
#define RAM_WORDS 0x20000
#define SPACE (8u << 20)

static const int ids[NREG] = {
    UC_C28X_REG_ACC, UC_C28X_REG_P, UC_C28X_REG_XT, UC_C28X_REG_XAR0, UC_C28X_REG_XAR1, UC_C28X_REG_XAR2,
    UC_C28X_REG_XAR3, UC_C28X_REG_XAR4, UC_C28X_REG_XAR5, UC_C28X_REG_XAR6, UC_C28X_REG_XAR7, UC_C28X_REG_SP,
    UC_C28X_REG_DP, UC_C28X_REG_PC, UC_C28X_REG_RPC, UC_C28X_REG_ST0, UC_C28X_REG_ST1, UC_C28X_REG_IER,
    UC_C28X_REG_R0H, UC_C28X_REG_R1H, UC_C28X_REG_R2H, UC_C28X_REG_R3H, UC_C28X_REG_R4H, UC_C28X_REG_R5H,
    UC_C28X_REG_R6H, UC_C28X_REG_R7H, UC_C28X_REG_STF,
};
static uint64_t exits[] = { 0x7f0 * 2, 0x97f7 * 2 };

static uint32_t *slurp(const char *p)
{
    FILE *f = fopen(p, "rb");
    long n;
    uint32_t *b;

    if (!f) { perror(p); exit(2); }
    fseek(f, 0, SEEK_END); n = ftell(f); rewind(f);
    b = malloc(n + 4);
    if (fread(b, 1, n, f) != (size_t)n) exit(2);
    fclose(f);
    return b;
}

static void ck(uc_err e, const char *what)
{
    if (e) { fprintf(stderr, "%s: %s\n", what, uc_strerror(e)); exit(2); }
}

int main(int argc, char **argv)
{
    uint32_t *in = slurp(argv[1]), *p = in + 4, nbase = in[1], nblob = in[2], ncase = in[3], i, r;
    uint32_t **blob = malloc((nblob + 1) * sizeof(*blob)), *ref = NULL;
    uint16_t *mem = aligned_alloc(4096, SPACE), *base = malloc(RAM_WORDS * 2);
    int speed = !strcmp(argv[2], "--speed");
    FILE *out = speed ? NULL : fopen(argv[2], "wb");
    uc_engine *uc;
    uc_context *ctx;
    struct timespec t0, t1;
    static uint32_t v[2 * RAM_WORDS];

    memset(mem, 0, SPACE);
    for (i = 0; i < nbase; i++, p += 2 + p[1] / 2) memcpy(mem + p[0], p + 2, p[1] * 2);
    for (i = 0; i < nblob; i++, p += 2 + p[1] / 2) blob[i] = p;
    memcpy(base, mem, RAM_WORDS * 2);
    if (!speed && argc > 3) ref = slurp(argv[3]);

    ck(uc_open(UC_ARCH_C28X, UC_MODE_LITTLE_ENDIAN, &uc), "open");
    ck(uc_mem_map_ptr(uc, 0, SPACE, UC_PROT_ALL, mem), "map");
    ck(uc_ctl_exits_enable(uc), "exits");
    ck(uc_ctl_set_exits(uc, exits, 2), "exits");
    uc_context_alloc(uc, &ctx);

    clock_gettime(CLOCK_MONOTONIC, &t0);
    for (r = 0; r < (speed ? (uint32_t)atoi(argv[3]) : 1); r++) {
        uint32_t *q = ref;
        for (i = 0; i < ncase; i++) {
            uint32_t *c = p + i * (NREG + 2), *b = blob[c[NREG]], one = c[NREG + 1] & 1, n = 0, st, w, k;
            uc_err e = UC_ERR_OK;

            st = q ? q[0] : 0;
            if (q) q += 2 + NREG + 2 * q[1 + NREG];
            if (!st) {
                memcpy(mem, base, RAM_WORDS * 2);
                memcpy(mem + b[0], b + 2, b[1] * 2);
                for (k = 0; k < NREG; k++) uc_reg_write(uc, ids[k], &c[k]);
                e = uc_emu_start(uc, c[13] * 2, 0, speed || one ? 0 : 2000000, one);
                if (e) st = 0x100 + e;
                else if (!one && !speed) {      /* the time limit is no error to Unicorn */
                    uc_reg_read(uc, UC_C28X_REG_PC, &k);
                    if (k * 2 != exits[0] && k * 2 != exits[1]) st = 1;
                }
            }
            if (speed) continue;
            fwrite(&st, 4, 1, out);
            for (k = 0; k < NREG; k++) { uint32_t x = 0; uc_reg_read(uc, ids[k], &x); fwrite(&x, 4, 1, out); }
            /* what the case started from */
            static uint16_t start[RAM_WORDS];
            memcpy(start, base, sizeof(start));
            memcpy(start + b[0], b + 2, b[1] * 2);
            for (w = 0; w < RAM_WORDS; w += 1024) {
                if (!memcmp(start + w, mem + w, 2048)) continue;
                for (k = w; k < w + 1024; k++) if (start[k] != mem[k] && n < RAM_WORDS) { v[2 * n] = k; v[2 * n++ + 1] = mem[k]; }
            }
            fwrite(&n, 4, 1, out);
            fwrite(v, 8, n, out);
        }
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    if (speed) printf("%.3f us per case\n", ((t1.tv_sec - t0.tv_sec) * 1e6 + (t1.tv_nsec - t0.tv_nsec) / 1e3) / r / ncase);
    if (out) fclose(out);
    return 0;
}
