"""The Python side of idle_skip.h, which explains it: skipping the idle loops of an emulated ARM, with the same result bit for bit.

LXP_IDLE_SKIP=0 switches it off, to compare. tests/test_idle_skip_factory_only.py does."""
import ctypes
import os

from unicorn import UC_PROT_ALL


def idle_api(lib):
    """Declare the functions of idle_skip.h in a library that includes it."""
    p = ctypes.c_void_p
    lib.idle_new.restype = p
    lib.idle_free.argtypes = lib.idle_off.argtypes = [p]
    lib.idle_region.argtypes = [p, ctypes.c_uint64, p, ctypes.c_uint32]
    lib.idle_region_gone.argtypes = [p, ctypes.c_uint64]
    lib.idle_stats.argtypes = [p, ctypes.POINTER(ctypes.c_int64)]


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
