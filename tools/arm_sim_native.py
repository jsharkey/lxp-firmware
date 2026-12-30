#!/usr/bin/env python3
"""
arm_sim_native — a C version of arm_sim's hot paths.

The browser app (factory_hmi_app.py) uses it by default; elsewhere it is opt-in.
LXP_SIM_NATIVE=1 makes `ArmSim(...)` return a NativeArmSim: the same class with its per-block hook,
GPIO latch, LCD model and RTOS exception engine running in arm_sim_native.c, so
Unicorn no longer calls into Python for each of them. The C is a port, not a new
model: machine state must come out bit-identical (tests/test_native_sim.py).

LXP_SIM_NATIVE can also name parts, to time them or to find one that differs:
"block" (hooks of the engine), "gpio" (GPIO + LCD), "rtos" (the run loop; needs
block). Needs a C compiler; the library is built once into build/.
"""
import collections.abc, ctypes, glob, hashlib, os, subprocess
import numpy as np
import unicorn
from unicorn import UcError
from arm_sim import ArmSim, GPIO
from tft import Tft, W, H

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARTS = {"block", "gpio", "rtos"}
_PORTS = list(GPIO)                       # "A".."E", 0x400 apart: the C port index
_MAX_IRQ = 256
_ITERS = 50_000                           # loop turns per C call (well under a second)


class _State(ctypes.Structure):           # state_t
    _fields_ = ([(n, ctypes.c_int64) for n in
                 ("insns", "tick_mark", "tick_interval", "rtos_step", "msp", "exc_event")]
                + [(n, ctypes.c_int32) for n in
                   ("systick_due", "pendsv_set", "exc_depth", "thread_on_psp", "halt", "abort")]
                + [("vector_base", ctypes.c_uint32), ("image_len", ctypes.c_uint32),
                   ("n_irq", ctypes.c_int32), ("irq", ctypes.c_int32 * _MAX_IRQ),
                   ("shadow", ctypes.c_uint32 * len(_PORTS)),
                   ("log_n", ctypes.c_uint32), ("log_cap", ctypes.c_uint32),
                   ("log", ctypes.POINTER(ctypes.c_uint16))])


class _TftState(ctypes.Structure):        # tft_t
    _fields_ = ([(n, ctypes.c_int32) for n in
                 ("clk", "data", "dc", "cs", "bits", "cur", "mode", "np",
                  "x0", "x1", "y0", "y1", "x", "y", "madctl")]
                + [("params", ctypes.c_int32 * 4), ("nbytes", ctypes.c_int64),
                   ("gram", ctypes.c_uint8 * (W * H))])


def _include(pkg):
    """Unicorn's C headers: in the installed package, or in the checkout that the binding is used from."""
    for d in (os.path.join(pkg, "include"), os.path.join(pkg, "..", "..", "..", "include")):
        if os.path.exists(os.path.join(d, "unicorn", "unicorn.h")):
            return d
    raise RuntimeError("no unicorn.h near %s" % pkg)


def compile_and_load(name):
    """tools/NAME.c as a library that uses the Unicorn this process has loaded, compiled once into build/."""
    pkg = os.path.dirname(unicorn.__file__)
    # The library Unicorn's own binding has loaded, so both share one copy.
    ucso = sorted(glob.glob(os.path.join(os.environ.get("LIBUNICORN_PATH") or os.path.join(pkg, "lib"), "libunicorn.so*")))
    if not ucso:
        raise RuntimeError("no libunicorn.so in %s" % pkg)
    src = os.path.join(_HERE, name + ".c")
    key = hashlib.sha256(open(src, "rb").read() + ucso[0].encode()
                         + unicorn.__version__.encode()).hexdigest()[:12]
    out = os.path.join(os.path.dirname(_HERE), "build", "%s-%s.so" % (name, key))
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        tmp = "%s.tmp%d" % (out, os.getpid())
        subprocess.run([os.environ.get("HOSTCC", "cc"), "-O2", "-shared", "-fPIC",
                        "-I", _include(pkg), src, ucso[0],
                        "-Wl,-rpath," + os.path.dirname(ucso[0]), "-lm", "-o", tmp], check=True)
        os.replace(tmp, out)
    return ctypes.CDLL(out)


def _build_lib():
    lib = compile_and_load("arm_sim_native")
    vp, st, tf = ctypes.c_void_p, ctypes.POINTER(_State), ctypes.POINTER(_TftState)
    lib.hook_gpio.argtypes = lib.hook_engine.argtypes = [vp, st]
    lib.free_log.argtypes, lib.free_log.restype = [st], None
    lib.hook_tft.argtypes = [vp, tf]
    lib.run_rtos.argtypes = [vp, st, ctypes.c_int64, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
    if (lib.state_size(), lib.tft_size()) != (ctypes.sizeof(_State), ctypes.sizeof(_TftState)):
        raise RuntimeError("arm_sim_native: C and Python struct layouts differ")
    return lib


_LIB = None
def _lib():
    global _LIB
    if _LIB is None:
        _LIB = _build_lib()
    return _LIB


def _ck(err):
    if err: raise UcError(err)


class _IrqQueue(collections.abc.MutableSequence):
    """ArmSim._pending_irqs, stored where the C engine reads it."""
    def __init__(self, st): self._st = st
    def __len__(self): return self._st.n_irq
    def __getitem__(self, i): return list(self._st.irq[:self._st.n_irq])[i]
    def _put(self, items):
        if len(items) > _MAX_IRQ: raise OverflowError("too many pending IRQs")
        self._st.irq[:len(items)] = items
        self._st.n_irq = len(items)
    def __setitem__(self, i, v): x = list(self); x[i] = v; self._put(x)
    def __delitem__(self, i): x = list(self); del x[i]; self._put(x)
    def insert(self, i, v): x = list(self); x.insert(i, v); self._put(x)
    def clear(self): self._st.n_irq = 0
    def __repr__(self): return repr(list(self))


def _field(name, conv=int):
    def get(self): return conv(getattr(self._st, name))
    def put(self, v): setattr(self._st, name, int(v))
    return property(get, put)

def _optional(name):                       # None <-> -1
    def get(self):
        v = getattr(self._st, name); return None if v < 0 else v
    def put(self, v): setattr(self._st, name, -1 if v is None else int(v))
    return property(get, put)


class NativeArmSim(ArmSim):
    """ArmSim with its engine state in a C struct. The attributes the tools save,
    restore and poke keep their names and types."""
    _insns         = _field("insns")
    _tick_mark     = _field("tick_mark")
    _rtos_step     = _field("rtos_step")
    _exc_depth     = _field("exc_depth")
    _systick_due   = _field("systick_due", bool)
    _pendsv_set    = _field("pendsv_set", bool)
    _thread_on_psp = _field("thread_on_psp", bool)
    _halt          = _field("halt", bool)
    _msp           = _optional("msp")
    _tick_interval = _optional("tick_interval")

    def __init__(self, image, symbols=None):
        want = os.environ.get("LXP_SIM_NATIVE", "1")
        self._parts = _PARTS if want == "1" else set(want.split(","))
        if self._parts - _PARTS or self._parts >= {"rtos"} and "block" not in self._parts:
            raise ValueError("LXP_SIM_NATIVE=%r: use 1 or parts of block,gpio,rtos" % want)
        self._st = _State()
        self._log_list = []
        self._hook_error = None
        super().__init__(image, symbols)
        self._st.vector_base = self.vector_base()
        self._st.image_len = len(self.data)

    @property
    def _pending_irqs(self): return _IrqQueue(self._st)
    @_pending_irqs.setter
    def _pending_irqs(self, v): _IrqQueue(self._st)._put(list(v))

    @property
    def _exc_event(self):
        v = self._st.exc_event
        return None if v == 0 else "svc" if v == 1 else v
    @_exc_event.setter
    def _exc_event(self, v):
        self._st.exc_event = 0 if v is None else 1 if v == "svc" else v

    # With the C latch, `shadow` reads as a copy: assign a whole dict to change it.
    @property
    def shadow(self):
        if "gpio" not in self._parts: return self._shadow
        return dict(zip(_PORTS, self._st.shadow))
    @shadow.setter
    def shadow(self, d):
        self._shadow = d
        for i, p in enumerate(_PORTS): self._st.shadow[i] = d[p]

    @property
    def drive_log(self):
        n = self._st.log_n
        if n:
            self._log_list += [(_PORTS[r >> 8], r >> 1 & 15, "HIGH" if r & 1 else "LOW")
                               for r in self._st.log[:n]]
            self._st.log_n = 0
        return self._log_list
    @drive_log.setter
    def drive_log(self, v):
        self._st.log_n = 0
        self._log_list = v

    # ---- hook installation ------------------------------------------------
    def _hook_gpio(self, uc):
        if "gpio" not in self._parts: return super()._hook_gpio(uc)
        _ck(_lib().hook_gpio(uc._uch, self._st))

    def _hook_engine(self):
        if "block" not in self._parts: return super()._hook_engine()
        _ck(_lib().hook_engine(self.uc._uch, self._st))

    def attach_tft(self):
        """The C LCD model, or None to use tft.Tft."""
        if "gpio" not in self._parts: return None
        t = NativeTft()
        _ck(_lib().hook_tft(self.uc._uch, t._st))
        self._tft = t                      # the hook holds a bare pointer to it
        return t

    def _guard_hook(self, cb):
        """The C loop cannot see an exception raised in a Python hook: flag it, so
        the loop returns and _run_rtos raises it (UcErrors are ignored there, as in
        the Python loop)."""
        def guarded(*a):
            try:
                return cb(*a)
            except UcError:
                raise
            except BaseException as e:
                self._hook_error = self._hook_error or e
                self._st.abort = 1
                raise
        return guarded

    # ---- run loop -----------------------------------------------------------
    def _run_rtos(self, start_pc, max_insn):
        # The IT guard keeps per-run state in Python (_emu_start), so a machine
        # that needs it stays on the Python loop.
        if "rtos" not in self._parts or self._it_guard is not None:
            return super()._run_rtos(start_pc, max_insn)
        uc, st = self.uc, self._st
        uc.reg_write(unicorn.arm_const.UC_ARM_REG_PC, start_pc & ~1 | 1)
        st.insns, st.tick_mark, st.systick_due = 0, st.tick_interval, 0
        self._hook_error = None
        err = ctypes.c_int()
        while _lib().run_rtos(uc._uch, st, max_insn, _ITERS, err):
            pass
        if st.abort and self._hook_error is not None:
            st.abort = 0
            raise self._hook_error
        _ck(err.value)
        return self

    def __del__(self):
        # The hooks point into _st, but uc.hook_add's closure keeps self alive for
        # as long as anyone holds the engine; only the C log needs freeing.
        if _LIB is not None and hasattr(self, "_st"): _LIB.free_log(self._st)


class NativeTft(Tft):
    def __init__(self):
        self._st = _TftState(cs=1, x1=W - 1, y1=H - 1)
        self._gram = np.ctypeslib.as_array(self._st.gram).reshape(H, W)

    @property
    def gram(self): return self._gram      # a live view, as Tft.gram is
    @gram.setter
    def gram(self, a): self._gram[:] = a

    @property
    def nbytes(self): return self._st.nbytes

    def apply(self, set_mask, reset_mask):
        raise NotImplementedError("the LCD model runs in C; use LXP_SIM_NATIVE=block")
