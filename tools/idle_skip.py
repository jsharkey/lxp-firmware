"""The Python side of idle_skip.h, which explains it: skipping the idle loops of an emulated ARM, with the same result bit for bit.

LXP_IDLE_SKIP=0 switches it off, to compare. tests/test_idle_skip_factory_only.py does."""
import ctypes
import os
import struct

from unicorn import UC_PROT_ALL


def idle_api(lib):
    """Declare the functions of idle_skip.h in a library that includes it."""
    p = ctypes.c_void_p
    lib.idle_new.restype = p
    lib.idle_free.argtypes = lib.idle_off.argtypes = lib.idle_dirty.argtypes = [p]
    lib.idle_region.argtypes = [p, ctypes.c_uint64, p, ctypes.c_uint32]
    lib.idle_region_gone.argtypes = [p, ctypes.c_uint64]
    lib.idle_counter.argtypes = [p, ctypes.c_uint32]
    lib.idle_stats.argtypes = [p, ctypes.POINTER(ctypes.c_int64)]


def round_counters(code):
    """The RAM words that an endless loop of Thumb code counts its rounds in, as the idle task of an RTOS does:
        ldr a, =X; ldr b, [a]; adds b, b, #1; (ldr a, =X;) str b, [a]; ... b <back to before the first>, all without another way out."""
    h, found = struct.unpack("<%dH" % (len(code) // 2), code[:len(code) & ~1]), set()

    def literal(i):                             # (register, value) of a ldr r, [pc, #n]
        at = (i * 2 + 4 & ~3) + (h[i] & 255) * 4
        return (h[i] >> 8 & 7, struct.unpack_from("<I", code, at)[0]) if h[i] >> 11 == 9 and at + 4 <= len(code) else (None, None)

    for i in range(len(h) - 20):
        a, x = literal(i)
        if a is None or not 0x20000000 <= x < 0x20100000 or h[i + 1] & 0xFFF8 != 0x6800 | a << 3:
            continue
        b, n = h[i + 1] & 7, i + 3
        if h[i + 2] != 0x1C40 | b << 3 | b and h[i + 2] != 0x3001 | b << 8:
            continue
        if literal(n)[1] == x:
            a, n = literal(n)[0], n + 1
        if h[n] != 0x6000 | a << 3 | b:
            continue
        for j in range(n + 1, n + 13):
            if h[j] >> 11 == 28:                # b: back to before the count, but not far
                to = j + 2 + ((h[j] & 0x7FF ^ 0x400) - 0x400)
                if i - 12 <= to <= i:
                    found.add(x)
                break
            if h[j] >> 12 == 13 or h[j] >> 7 == 0x8E or h[j] >> 9 == 0x5E:                 # a branch on a condition, bx, pop with pc
                break
    return found


class Idle:
    """One processor's idle_t, at `ptr`. RAM has to be mapped with ram(), as the comparison reads it directly."""

    def __init__(self, lib):
        self.lib, self.ptr, self.kept = lib, lib.idle_new(), {}
        if os.environ.get("LXP_IDLE_SKIP") == "0":
            lib.idle_off(self.ptr)

    def ram(self, uc, address, size, prot=UC_PROT_ALL):
        self.kept[address] = m = (ctypes.c_uint8 * size)()
        uc.mem_map_ptr(address, size, prot, ctypes.addressof(m))
        self.lib.idle_region(self.ptr, address, ctypes.addressof(m), size)

    def counter(self, address):
        """The word from round_counters(): idle_counter() in idle_skip.h."""
        self.lib.idle_counter(self.ptr, address)

    def gone(self, address):
        """That memory was unmapped."""
        if self.kept.pop(address, None) is not None:
            self.lib.idle_region_gone(self.ptr, address)

    @property
    def stats(self):
        """(skips, instructions skipped, address of the loop)"""
        x = (ctypes.c_int64 * 3)()
        self.lib.idle_stats(self.ptr, x)
        return tuple(x)

    def __del__(self):
        self.lib.idle_free(self.ptr)
