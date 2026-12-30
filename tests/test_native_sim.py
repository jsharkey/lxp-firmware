#!/usr/bin/env python3
"""
test_native_sim — tools/arm_sim_native.c must be the Python engine, only faster.

Runs one image twice, on the Python hooks and on the C ones (LXP_SIM_NATIVE=1),
feeding both the same keys, and compares the whole machine after every leg: CPU
registers, all mapped memory, the RTOS engine's state, the GPIO latch and drive
log, and the LCD. Any difference is a bug in the C.

    python3 tests/test_native_sim.py [image]     # default build/firmware.bin
"""
import contextlib, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), d) for d in (".", "../tools")]
from arm_sim_runner import run_tests, Skip
from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UcError
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_XPSR
from factory_hmi import FactoryHmi, _CACHE_REGS
from arm_sim import ArmSim, GPIO

_IMAGE = [None]
ENGINE = ("_insns", "_tick_mark", "_systick_due", "_pendsv_set", "_exc_depth", "_thread_on_psp",
          "_msp", "_halt", "_pending_irqs", "shadow")


@contextlib.contextmanager
def native(on):
    old = os.environ.get("LXP_SIM_NATIVE")
    os.environ["LXP_SIM_NATIVE"] = "1" if on else "0"
    try:
        yield
    finally:
        if old is None: del os.environ["LXP_SIM_NATIVE"]
        else: os.environ["LXP_SIM_NATIVE"] = old


def _pair():
    out = []
    for on in (False, True):
        with native(on):
            try: out.append(FactoryHmi(_IMAGE[0] or "build/firmware.bin", verbose=False))
            except (OSError, RuntimeError) as e:
                raise Skip("cannot build the C engine or load the image: %s" % e)
    assert type(out[0].sim) is ArmSim and type(out[1].sim) is not ArmSim
    return out


def _state(h):
    s, uc = h.sim, h.sim.uc
    d = {n: uc.reg_read(c) for n, c in _CACHE_REGS.items()}
    d["XPSR"] = uc.reg_read(UC_ARM_REG_XPSR)
    for a in ENGINE:
        v = getattr(s, a)
        d[a] = v if isinstance(v, (int, dict, type(None))) else list(v)
    d["drive_log"] = list(s.drive_log)
    d["lcd"] = (h.tft.nbytes, h.tft.gram.tobytes())
    for b, e, _p in uc.mem_regions():
        d["mem 0x%08x" % b] = bytes(uc.mem_read(b, e - b + 1))
    return d


def _same(py, c, when):
    a, b = _state(py), _state(c)
    bad = [k for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]
    assert not bad, "%s: C differs from Python in %s" % (when, ", ".join(bad))


def test_boot_and_key_press_are_bit_identical():
    py, c = _pair()
    for h in (py, c): h.sim.run_reset(max_insn=1_000_000)
    _same(py, c, "boot")
    for leg in range(3):
        for h in (py, c): h.sim.run(777_777)           # an odd budget: stops mid-block
        _same(py, c, "run %d" % leg)
    for level in (0, 1):
        for h in (py, c):
            h.sim.set_input("PA11", level)
            h.sim.run(600_000)
        _same(py, c, "key %d" % level)
    assert c.sim._insns and c.tft.nbytes, "the run never reached the LCD"


def test_drive_log_can_be_read_and_cleared_midway():
    py, c = _pair()
    seen = []
    for h in (py, c):
        h.sim.run_reset(max_insn=200_000); first = list(h.sim.drive_log)
        h.sim.run(400_000); both = list(h.sim.drive_log)
        h.sim.clear_drives(); empty = list(h.sim.drive_log)
        h.sim.run(400_000); seen.append((first, both, empty, list(h.sim.drive_log)))
    assert seen[0] == seen[1]
    first, both, empty, _rest = seen[1]
    assert first and both[:len(first)] == first and not empty


def test_python_hook_errors_surface():
    """An error in a Python hook ends run(); a UcError there is ignored. Both as before."""
    for err, raised in ((ValueError("boom"), True), (UcError(1), False)):
        got = []
        for h in _pair():
            def hook(*a): raise err
            h.sim.uc.hook_add(UC_HOOK_MEM_WRITE, hook, begin=GPIO["B"], end=GPIO["B"] + 0x18)
            try: h.sim.run_reset(max_insn=300_000); got.append(None)
            except Exception as e: got.append(e)
            got.append(h.sim._insns)
        assert got[:2] == got[2:], got
        assert (got[0] is err) == raised, got


def test_register_hooks_see_the_same_accesses():
    """Python hooks on registers, which the C engine keeps outside Unicorn: same accesses, values and order; removable; the host's own
    reads and writes don't trigger them."""
    seen = []
    for h in _pair():
        uc, log, port = h.sim.uc, [], GPIO["B"]
        one = lambda _u, *a: log.append(("one", *a))
        def two(u, access, addr, size, value, ud):
            log.append(("two", access, addr, size, value, ud, bytes(u.mem_read(addr & ~3, 4))))
        uc.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, one, begin=port, end=port + 0x3FF)
        second = uc.hook_add(UC_HOOK_MEM_WRITE, two, "x", port, port + 0x18)
        uc.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, one, begin=0xE000E000, end=0xE000EFFF)
        h.sim.run_reset(max_insn=150_000)
        n = len(log)
        uc.mem_write(port + 0x10, bytes(uc.mem_read(port + 0x10, 4)))
        assert len(log) == n, "a host access ran the hooks"
        uc.hook_del(second)
        h.sim.run(150_000)
        assert n and len(log) > n and not [x for x in log[n:] if x[0] == "two"]
        seen.append(log)
    assert seen[0] == seen[1], "C differs from Python"


def test_pc_in_a_register_hook_is_refused_not_wrong():
    _py, c = _pair()
    c.sim.uc.hook_add(UC_HOOK_MEM_WRITE, lambda u, *a: u.reg_read(UC_ARM_REG_PC), begin=GPIO["B"], end=GPIO["B"] + 0x18)
    try: c.sim.run_reset(max_insn=300_000)
    except RuntimeError as e: assert "LXP_SIM_NATIVE" in str(e), e
    else: raise AssertionError("PC was read")
    c.sim.uc.reg_read(UC_ARM_REG_PC)                        # fine outside the hook


def test_reset_watch_reports_the_same_pc():
    """watch_system_reset() records where the reset was asked from, on both engines."""
    code, got = 0x20008000, []
    for on in (False, True):
        with native(on): sim = ArmSim.from_image(_IMAGE[0] or "build/firmware.bin")
        rec, uc = sim.watch_system_reset(), sim.uc
        uc.mem_write(code, bytes.fromhex("00bf0160fee7"))   # nop; str r1, [r0]; b .
        uc.reg_write(UC_ARM_REG_R0, 0xE000ED0C); uc.reg_write(UC_ARM_REG_R1, 0x05FA0004)
        uc.emu_start(code | 1, 0, count=100)
        got.append((rec.requested, rec.value, rec.pc))
    assert got[0] == got[1] == (True, 0x05FA0004, code + 2), got


def test_irq_queue_behaves_like_the_list():
    _py, c = _pair()
    s = c.sim
    s.pend_irq(55); s.pend_irq(55); s.pend_irq(20)
    assert list(s._pending_irqs) == [55, 20] and s._pending_irqs
    assert s._pending_irqs.pop(0) == 55 and list(s._pending_irqs) == [20]
    s._pending_irqs = [1, 2]
    s._pending_irqs.clear()
    assert not s._pending_irqs


def _main(argv):
    args = [a for a in argv[1:] if not a.startswith("-")]
    if args: _IMAGE[0] = args[0]
    return run_tests("C engine == Python engine", _IMAGE[0] or "build/firmware.bin", globals())


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
