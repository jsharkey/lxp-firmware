#!/usr/bin/env python3
"""Run functions of a TI C28x DSP image from Python, in Ghidra's p-code emulator (tools/ghidra/EmuServer.java).

    from dsp_emu import DspSim
    d = DspSim()                    # starts Ghidra headless, about 10 s
    d.w(0x12814, 0x10); d.call(0x9c7ff, al=8); d.r(0x12dc0, 50)

Needs a Ghidra project with the DSP image imported (docs/56 "Ghidra setup used"); the image itself is proprietary and
stays in lxp-factory. Environment:
    GHIDRA_HOME       Ghidra with the C28x module installed
    DSP_PROJECT       project folder/name/program, e.g. ~/gh/proj/xr/fcaa09.bin
    C28X_SCRIPTS      the module's ghidra_scripts folder (optional)
The C28x module needs tools/ghidra/c28x-module-fixes.patch, or divisions, some shifts and byte stores come out wrong. Check a new
setup with `python3 tools/dsp_emu.py`, on an 18kPV or XR 60 DSP project: it divides and compares a few floats.
Only the CPU and RAM are emulated: no peripherals, interrupts, CLA or second core. Reads of a peripheral register
return what the project holds there, usually 0. RAM starts empty unless the caller runs the startup code.
"""
import os
import socket
import subprocess


class DspError(Exception):
    pass


class DspSim:
    def __init__(self):
        home, proj = os.environ["GHIDRA_HOME"], os.path.expanduser(os.environ["DSP_PROJECT"])
        folder, name, prog = proj.rsplit("/", 2)
        here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ghidra")
        srv = socket.create_server(("127.0.0.1", 0))
        srv.settimeout(120)
        # a private copy of the project: Ghidra locks it, so parallel runs need one each
        import shutil
        import tempfile
        self.tmp = tempfile.mkdtemp(prefix="dsp_emu_")
        for f in (name + ".gpr", name + ".rep"):
            src = os.path.join(folder, f)
            (shutil.copytree if os.path.isdir(src) else shutil.copy)(src, os.path.join(self.tmp, f))
        path = ";".join(p for p in (here, os.environ.get("C28X_SCRIPTS")) if p)
        self.log = open(os.path.join(self.tmp, "ghidra.log"), "w")
        self.proc = subprocess.Popen(
            [os.path.join(home, "support", "analyzeHeadless"), self.tmp, name, "-process", prog, "-noanalysis", "-readOnly",
             "-scriptPath", path, "-postScript", "EmuServer.java", str(srv.getsockname()[1])],
            stdout=self.log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        try:
            c, _ = srv.accept()
        except TimeoutError:
            self.proc.kill()
            raise DspError("Ghidra did not start, see " + self.log.name)
        self.f = c.makefile("rw", newline="\n")
        self.f.readline()

    def cmd(self, *a):
        self.f.write(" ".join(x if isinstance(x, str) else "%x" % x for x in a) + "\n")
        self.f.flush()
        r = self.f.readline().strip()
        if r.startswith("!") or (not r and self.proc.poll() is not None):
            raise DspError(r or "Ghidra stopped, see " + self.log.name)
        return r

    def w(self, addr, *v):
        self.cmd("w", addr, *[x & 0xffff for x in v])

    def wl(self, addr, v):
        self.w(addr, v, v >> 16)

    def r(self, addr, n=None):
        v = [int(x, 16) for x in self.cmd("r", addr, n or 1).split()]
        return v if n else v[0]

    def rl(self, addr):
        a, b = self.r(addr, 2)
        return a | b << 16

    def reg(self, name, v=None):
        return int(self.cmd("q", name), 16) if v is None else self.cmd("g", name, v)

    def call(self, fn, al=0, ah=0, xar4=None, xar5=None, limit=200000):
        """Call FN and return ACC. Arguments follow the TI C28x convention: AL, AH, XAR4, XAR5."""
        self.reg("ACC", (al & 0xffff) | (ah & 0xffff) << 16)
        for n, v in (("XAR4", xar4), ("XAR5", xar5)):
            if v is not None:
                self.reg(n, v)
        acc, self.steps = (int(x, 16) for x in self.cmd("call", fn, limit).split())
        return acc

    def hook(self, *fns):
        """Calls to these functions return at once and do nothing."""
        for f in fns:
            self.cmd("hook", f)

    def snapshot(self):
        self.cmd("snap")

    def restore(self):
        self.cmd("rest")

    def close(self):
        import shutil
        try:
            self.f.write("quit\n")
            self.f.flush()
            self.proc.wait(20)
        except (OSError, subprocess.TimeoutExpired):
            self.proc.kill()
        self.log.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


def selftest():
    """Run DIVF32, MAXF32 and MINF32 from free RAM. Needs an image of a DSP with a floating-point unit (18kPV, XR 60)."""
    import struct

    def bits(x):
        return struct.unpack("<I", struct.pack("<f", x))[0]
    bad = 0
    with DspSim() as d:
        # RaH, RbH, RcH = R0H, R1H, R2H; MAXF32/MINF32 are RaH = max/min(RaH, RbH). NOPs for the pipeline, then LRETR.
        for name, op, want in (("DIVF32", (0xE274, 0x88), lambda a, b: a / b), ("MAXF32", (0xE696, 0x08), max),
                               ("MINF32", (0xE697, 0x08), min)):
            d.w(0x1F000, *op, *[0x7700] * 6, 0x0006)
            for a, b in ((10.0, 4.0), (1.0, 3.0), (-7.0, 2.0)):
                d.reg("R0H", bits(99.0 if name == "DIVF32" else a))
                d.reg("R1H", bits(a if name == "DIVF32" else b))
                d.reg("R2H", bits(b))
                try:
                    d.call(0x1F000)
                    got = d.reg("R0H")
                except DspError as e:
                    got = str(e)
                ok = got == bits(want(a, b))
                bad += not ok
                print("%s %g, %g: %s" % (name, a, b, "ok" if ok else "WRONG: %s" % (got if isinstance(got, str) else hex(got))))
    return bad


if __name__ == "__main__":
    raise SystemExit(selftest() > 0)
