/* ---- The DSPs' CAN port, at `CAN`: CAN-A of the 12000XP and the 6000XP, CAN-B of the 18kPV. For dsp_link_native.c and dsp18k_link_native.c, after
 * their dsp_t, which has mem, object[33] and can_lost. Its registers are 32 bits wide at every fourth address; the data bytes have an address each. */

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
