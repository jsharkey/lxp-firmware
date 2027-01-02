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
block), "io" (the peripheral and core registers as I/O pages, so that hooks on them
don't slow down every RAM access). With "io" a hook on a register can't read PC: it
raises; leave "io" out for such a trace. Needs a C compiler; the library is built once into build/.
"""
import collections.abc, ctypes, glob, hashlib, os, re, subprocess
import numpy as np
import unicorn
from unicorn import UcError, UC_HOOK_MEM_FETCH_PROT, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_PROT_ALL, UC_PROT_READ, UC_PROT_WRITE
from unicorn.arm_const import UC_ARM_REG_PC
from arm_sim import ArmSim, GPIO, RAM_BASE, RAM_SIZE, PERIPH, PERIPH_SZ, CORE, CORE_SZ
from idle_skip import Idle, idle_api
from tft import Tft, W, H

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARTS = {"block", "gpio", "rtos", "io"}
_PORTS = list(GPIO)                       # "A".."E", 0x400 apart: the C port index
_MAX_IRQ = 256
_ITERS = 50_000                           # loop turns per C call (well under a second)


_MAX_IO = 128
_IO_FN = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_int, ctypes.c_uint64, ctypes.c_int, ctypes.c_int64, ctypes.c_void_p)


class _IoHook(ctypes.Structure):          # io_hook_t
    _fields_ = [("type", ctypes.c_uint64), ("begin", ctypes.c_uint64), ("end", ctypes.c_uint64),
                ("fn", ctypes.c_void_p), ("ud", ctypes.c_void_p), ("pure", ctypes.c_int64)]


class _IoSeen(ctypes.Structure):          # io_seen_t
    _fields_ = [("key", ctypes.c_uint32), ("n", ctypes.c_int8), ("hook", ctypes.c_uint8 * 7)]


class _State(ctypes.Structure):           # state_t
    _fields_ = ([(n, ctypes.c_int64) for n in
                 ("insns", "tick_mark", "tick_interval", "rtos_step", "msp", "exc_event")]
                + [(n, ctypes.c_int32) for n in
                   ("systick_due", "pendsv_set", "exc_depth", "thread_on_psp", "halt", "abort")]
                + [("vector_base", ctypes.c_uint32), ("image_len", ctypes.c_uint32),
                   ("n_irq", ctypes.c_int32), ("irq", ctypes.c_int32 * _MAX_IRQ),
                   ("shadow", ctypes.c_uint32 * len(_PORTS)),
                   ("log_n", ctypes.c_uint32), ("log_cap", ctypes.c_uint32),
                   ("log", ctypes.POINTER(ctypes.c_uint16)),
                   ("periph", ctypes.c_void_p), ("core", ctypes.c_void_p),
                   ("n_io", ctypes.c_int32), ("io", _IoHook * _MAX_IO)]
                + [(n, ctypes.c_int32) for n in ("io_new", "log_off", "running", "stopped")]
                + [(n, ctypes.c_int64) for n in ("run_end", "steady", "starts", "idle_starts")]
                + [("ev_mark", ctypes.c_int64), ("ev", ctypes.c_void_p), ("ev_ud", ctypes.c_void_p)]
                + [("idle", ctypes.c_void_p), ("io_seen", _IoSeen * 256)])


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


def sources(name):
    """tools/NAME.c and the other .c files it includes: a board that differs from another in little."""
    src = os.path.join(_HERE, name + ".c")
    with open(src) as f:
        return [src] + [os.path.join(_HERE, n) for n in re.findall(r'^#include "(\w+\.c)"', f.read(), re.M)]


def parts(name):
    """tools/NAME.c and every file of ours that it includes, directly or not."""
    todo, out = [name + ".c"], []
    while todo:
        n = todo.pop()
        if n not in out:
            out.append(n)
            with open(os.path.join(_HERE, n)) as f:
                todo += [i for i in re.findall(r'^#include "(\w+\.[ch])"', f.read(), re.M)]
    return out


def compile_and_load(name):
    """tools/NAME.c as a library that uses the Unicorn this process has loaded, compiled once into build/."""
    pkg = os.path.dirname(unicorn.__file__)
    # The library Unicorn's own binding has loaded, so both share one copy.
    ucso = sorted(glob.glob(os.path.join(os.environ.get("LIBUNICORN_PATH") or os.path.join(pkg, "lib"), "libunicorn.so*")))
    if not ucso:
        raise RuntimeError("no libunicorn.so in %s" % pkg)
    src = os.path.join(_HERE, name + ".c")
    headers = sorted(glob.glob(os.path.join(_HERE, "*.h"))) + sorted(glob.glob(os.path.join(_include(pkg), "unicorn", "*.h")))
    key = hashlib.sha256(b"".join(open(f, "rb").read() for f in [*sources(name), *headers]) + ucso[0].encode()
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
    lib.hook_gpio.argtypes = lib.hook_engine.argtypes = lib.hook_reads.argtypes = lib.map_io.argtypes = [vp, st]
    lib.free_log.argtypes, lib.free_log.restype = [st], None
    lib.hook_tft.argtypes = [vp, st, tf]
    lib.run_rtos.argtypes = [vp, st, ctypes.c_int64, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
    idle_api(lib)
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
            raise ValueError("LXP_SIM_NATIVE=%r: use 1 or parts of block,gpio,rtos,io" % want)
        self._st = _State()
        self.idle = Idle(_lib())
        self._st.idle = self.idle.ptr
        if self._parts != _PARTS:
            _lib().idle_off(self.idle.ptr)
        self._log_list = []
        self._hook_error = None
        super().__init__(image, symbols)
        self._st.vector_base = self.vector_base()
        self._st.image_len = len(self.data)
        add = self.uc.hook_add

        refused = (unicorn.UC_HOOK_MEM_READ_PROT | unicorn.UC_HOOK_MEM_WRITE_PROT | unicorn.UC_HOOK_MEM_FETCH_PROT | unicorn.UC_HOOK_MEM_READ_UNMAPPED
                   | unicorn.UC_HOOK_MEM_WRITE_UNMAPPED | unicorn.UC_HOOK_MEM_FETCH_UNMAPPED)

        def hook_add(htype, cb, user_data=None, begin=1, end=0, *rest):
            if not htype & ~refused:                   # rare, and a round with one isn't idle
                def noted(*a):
                    _lib().idle_dirty(self.idle.ptr)
                    return cb(*a)
                return add(htype, noted, user_data, begin, end, *rest)
            h = add(htype, cb, user_data, begin, end, *rest)
            if h >= 0:                                 # it watches the code or RAM, and shall see every round of an idle loop
                _lib().idle_off(self.idle.ptr)
            return h
        self.uc.hook_add = hook_add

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

    # Set to False, pins are driven without a line in drive_log: the LCD alone makes 500 of them a millisecond.
    keep_drive_log = property(lambda self: not self._st.log_off, lambda self, v: setattr(self._st, "log_off", not v))

    # ---- RAM ----------------------------------------------------------------
    def _map_ram(self, uc):
        """RAM, and whatever is mapped later, in memory that idle_skip.h can compare. Not executable, which makes stores faster, until
        something runs there."""
        self.idle.ram(uc, RAM_BASE, RAM_SIZE, UC_PROT_READ | UC_PROT_WRITE)
        unmap = uc.mem_unmap

        def mem_map(address, size, perms=UC_PROT_ALL):
            self.idle.ram(uc, address, size, perms)

        def mem_unmap(address, size):
            unmap(address, size)
            self.idle.gone(address)

        def fetch(_uc, _access, address, _size, _value, _ud):
            if not RAM_BASE <= address < RAM_BASE + RAM_SIZE: return False
            uc.mem_protect(RAM_BASE, RAM_SIZE, UC_PROT_ALL)
            return True
        uc.mem_map, uc.mem_unmap = mem_map, mem_unmap
        uc.hook_add(UC_HOOK_MEM_FETCH_PROT, fetch)

    # ---- registers as I/O pages (map_io in the C file) ----------------------
    def _map_io(self, uc):
        if "io" not in self._parts: return super()._map_io(uc)
        st, areas, self._io_fns = self._st, [], []
        for name, base, size in (("periph", PERIPH, PERIPH_SZ), ("core", CORE, CORE_SZ)):
            buf = (ctypes.c_uint8 * size)()
            setattr(st, name, ctypes.addressof(buf))
            areas.append((base, size, buf, memoryview(buf).cast("B")))
        _ck(_lib().map_io(uc._uch, st))
        read, write, add, delete = uc.mem_read, uc.mem_write, uc.hook_add, uc.hook_del
        self._real_hook_add = add

        def area(begin, end):
            """The registers that hold all of begin..end-1, or None."""
            for a in areas:
                if a[0] <= begin and end <= a[0] + a[1]: return a

        def mem_read(address, size):
            a = area(address, address + size)
            return bytearray(a[3][address - a[0]:address - a[0] + size]) if a else read(address, size)

        def mem_write(address, data):
            a = area(address, address + len(data))
            if a: a[3][address - a[0]:address - a[0] + len(data)] = bytes(data)
            else: write(address, data)

        def no_pc(regs, *rest):
            if regs == UC_ARM_REG_PC:
                raise RuntimeError("PC isn't known in a hook on I/O pages: use sim._hook_add_pc, or LXP_SIM_NATIVE=block,gpio,rtos")
            return type(uc).reg_read(uc, regs, *rest)

        def hook_add(htype, cb, user_data=None, begin=1, end=0, *rest):
            # `end` may be one past the last register, as the callers write it
            if htype & ~(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE) or begin > end or not area(begin, end):
                return add(htype, cb, user_data, begin, end, *rest)

            def call(_uc, access, addr, size, value, _ud):
                uc.reg_read = no_pc
                try:
                    cb(uc, access, addr, size, value, user_data)
                except BaseException as e:                     # as Unicorn's binding does
                    if uc._hook_exception is None: uc._hook_exception = e
                    uc.emu_stop()
                finally:
                    del uc.reg_read
            i = next((i for i in range(st.n_io) if not st.io[i].type), st.n_io)
            if i == _MAX_IO: raise UcError(unicorn.UC_ERR_NOMEM)
            fn = _IO_FN(call)
            self._io_fns.append(fn)                    # for good: a hook may remove itself while it runs
            st.io[i] = _IoHook(htype, begin, end, ctypes.cast(fn, ctypes.c_void_p).value, None)
            st.n_io, st.io_new = max(st.n_io, i + 1), 1
            return -1 - i                                      # Unicorn's own handles are pointers

        def hook_del(h):
            if h < 0: st.io[-1 - h].type, st.io_new = 0, 1
            else: delete(h)
        uc.mem_read, uc.mem_write, uc.hook_add, uc.hook_del = mem_read, mem_write, hook_add, hook_del

    def _hook_add_pc(self, htype, cb, user_data=None, begin=1, end=0):
        # One of Unicorn's own hooks: it knows PC, and slows every memory access.
        if "io" not in self._parts: return super()._hook_add_pc(htype, cb, user_data, begin, end)
        return self._real_hook_add(htype, self._guard_hook(cb), user_data, begin, end)

    def _hook_reads(self, uc):
        if "io" not in self._parts: return super()._hook_reads(uc)
        _ck(_lib().hook_reads(uc._uch, self._st))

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
        _ck(_lib().hook_tft(self.uc._uch, self._st, t._st))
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
        left = st.tick_mark - st.insns
        if st.steady and 0 < left <= st.tick_interval:                                  # a run goes on where the last one was within its tick
            st.insns, st.tick_mark = 0, left
        else:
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
