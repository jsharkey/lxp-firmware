/* Time and interrupts, for all the DSPs: included after dsp_t, rd() and wr().
 *
 * The budget is in cycles of the chip (tools/dsp_unicorn/README.md), and what a start leaves over or overdraws counts for the next.
 *
 * The interrupt controller (PIE) is in the core: we set PIEIFRx.y, as a peripheral does, and it stays set until the CPU takes that interrupt.
 * One that comes again before is lost, as on the chip. */
enum { PIEIER = 0xCE2, PIEIFR = 0xCE3, INT14 = 1 << 13 };

static uc_err start(uc_engine *uc, int cycles)
{
    wr(uc, UC_C28X_REG_BUDGET, rd(uc, UC_C28X_REG_BUDGET) + cycles);
    return uc_emu_start(uc, 2 * (uint64_t)rd(uc, UC_C28X_REG_PC), 2 * NOWHERE, 0, 0);
}

/* Has the program enabled INTx.y? */
static int enabled(dsp_t *s, int x, int y) { return s->mem[PIEIER + 2 * (x - 1)] >> (y - 1) & 1; }

/* INTx.y happens. Returns 0 if the last one still waits. */
static int irq(dsp_t *s, int x, int y)
{
    uint16_t *flags = s->mem + PIEIFR + 2 * (x - 1), bit = 1 << (y - 1);
    int new = !(*flags & bit);

    *flags |= bit;
    return new;
}

/* The control loop's interrupt: counts */
static void loop_irq(dsp_t *s, int x, int y)
{
    if (irq(s, x, y)) s->passes++;
    else if (enabled(s, x, y)) s->missed++;
}

/* CPU timer 2, which has its own line to the CPU */
static void timer_irq(uc_engine *uc, dsp_t *s)
{
    wr(uc, UC_C28X_REG_IFR, rd(uc, UC_C28X_REG_IFR) | INT14);
    s->ticks++;
}
