#!/usr/bin/env python3
"""lxp-esphome's Update page installs firmware in a factory inverter: a browser, the dongle's real firmware, and ARM and DSP with their bootloaders.

    make test-dongle-upgrade                            # a 12000XP goes from 06/08 to ARM 07, then DSP 09. 15 to 55 minutes by model
    make test-dongle-upgrade ARM=07                     # one file, by version or path. Or DSP=09, or both
    make test-dongle-upgrade MODEL=18kpv                # from 27/28 to ARM 2A, then DSP 2B. MODEL=6000xp: from 14/14 to 15/15
    make test-dongle-upgrade ONLY=clean                 # without the run on a bad line, or ONLY=faults for that one alone

What this needs, and how to get it, is in docs/43. Results, logs and screenshots go to build/dongle_upgrade/. Nothing is recorded in the tree.

    browser (dongle_upgrade_page.mjs) -- HTTP -- lxp-esphome in Espressif's QEMU -- UART, 19200 baud -- ARM and DSP in Unicorn

It is the counterpart of accept_upgrade_factory_only.py: that one asks if the vendor's file installs, and plays the dongle itself. Here the dongle is
the one under test, and the inverter (Unit, with its strict flash models) comes from there. We only carry bytes between the two and keep their clocks
together: QEMU is paused while the inverter's simulation is behind. The dongle is built as its users build it, but with QEMU's Ethernet for Wi-Fi.

Two runs, side by side, each with its own inverter and dongle:
  clean     the page refuses a file for another model, then installs each file. Exactly one 0x23 per file, and both chips unchanged until then. Every
            part of the App is erased once, the bootloaders stay, the contents equal the vendor's file. The page, the dongle's firmware entity and
            HR 9 and 10 say the new version, also after a power cut.
  faults    the same for the first file, on a line that loses and damages frames both ways, and with a dongle that loses power on the way.

Not shown: real flash, wiring, Wi-Fi and power. The assumptions of accept_upgrade_factory_only.py hold here too.
"""
import json
import os
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path[:0] = [HERE, os.path.join(ROOT, "tools")]
import accept_upgrade_factory_only as accept                                            # noqa: E402
import bench                                                                            # noqa: E402
import dsp_link                                                                         # noqa: E402
from accept_upgrade_factory_only import Journal, must                                   # noqa: E402
from modbus_wire import crc                                                             # noqa: E402

OUT = os.path.join(ROOT, "build", "dongle_upgrade")
ESPHOME_DIR = os.environ.get("LXP_ESPHOME_DIR", os.path.join(ROOT, "..", "lxp-esphome"))
QEMU = os.environ.get("QEMU", "qemu-system-xtensa")
PASSWORD = "only-for-this-test"
LOSES_POWER_AT = 70                             # the dongle, at this packet
LIMIT = 75 * 60                                 # seconds for a run


# ---- the dongle

def build(model):
    """lxp-esphome as it is in ESPHOME_DIR, also what isn't committed, for this model. Returns the image."""
    to = os.path.join(OUT, "esphome-" + model)
    os.makedirs(to, exist_ok=True)
    for name in os.listdir(to):
        if name != ".esphome":                                                          # what the last build can be reused from
            path = os.path.join(to, name)
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
    for name in subprocess.check_output(["git", "ls-files", "-z"], cwd=ESPHOME_DIR, text=True).split("\0"):
        if os.path.isfile(os.path.join(ESPHOME_DIR, name)):
            os.makedirs(os.path.dirname(os.path.join(to, name)), exist_ok=True)
            shutil.copy2(os.path.join(ESPHOME_DIR, name), os.path.join(to, name))
    with open(os.path.join(to, "dongle.yaml"), encoding="utf-8") as h:
        text = h.read()
    for key, value in (("model", model), ("hardware", "m5stack-atom-tail485"), ("wifi_mode", "qemu"), ("experimental_firmware_update", "true")):
        text, n = re.subn(r"(?m)^  %s: \S+" % key, "  %s: %s" % (key, value), text, count=1)        # the options come first
        must(n == 1, "%s has no option %s in dongle.yaml" % (ESPHOME_DIR, key))
    for name, content in (("dongle.yaml", text), ("common/wifi_qemu.yaml", "ethernet:\n  type: OPENETH\n"),
                          ("secrets.yaml", 'api_key: "%s="\nwifi_ssid: "x"\nwifi_password: "%s"\nweb_password: "%s"\n' % ("B" * 42 + "A", PASSWORD, PASSWORD))):
        with open(os.path.join(to, name), "w", encoding="utf-8") as h:
            h.write(content)
    log = os.path.join(OUT, "esphome-%s.log" % model)
    with open(log, "w", encoding="utf-8") as h:
        done = subprocess.run([os.environ.get("ESPHOME", "esphome"), "compile", "dongle.yaml"], cwd=to, stdout=h, stderr=h, check=False)
    must(done.returncode == 0, "the dongle's firmware doesn't build: " + os.path.relpath(log))
    return os.path.join(to, ".esphome", "build", model, "build", "firmware.factory.bin")


class Dongle:
    """The ESP32. Its clock only runs while QEMU does."""

    def __init__(self, image, folder):
        self.folder, self.flash, self.port, self.process = folder, os.path.join(folder, "flash.bin"), free_port(), None
        with open(image, "rb") as h:
            data = h.read()
        with open(self.flash, "wb") as h:
            h.write(data + b"\xff" * (0x400000 - len(data)))
        self.power_on()

    def power_on(self):
        uart, qmp = os.path.join(self.folder, "uart"), os.path.join(self.folder, "qmp")
        for path in uart, qmp:
            if os.path.exists(path):
                os.remove(path)
        listener = socket.socket(socket.AF_UNIX)
        listener.bind(os.path.relpath(uart))                                            # relative: the path of a Unix socket must be short
        listener.listen(1)
        listener.settimeout(30)
        with open(os.path.join(self.folder, "qemu.log"), "a", encoding="utf-8") as log:
            self.process = subprocess.Popen(
                [QEMU, "-M", "esp32", "-m", "4M", "-drive", "file=%s,if=mtd,format=raw" % self.flash, "-display", "none", "-monitor", "none",
                 "-nic", "user,model=open_eth,hostfwd=tcp:127.0.0.1:%d-:80" % self.port, "-global", "driver=timer.esp32.timg,property=wdt_disable,value=true",
                 "-serial", "unix:" + os.path.relpath(uart), "-qmp", "unix:%s,server=on,wait=off" % os.path.relpath(qmp)], stdout=log, stderr=log)
        try:
            self.uart = listener.accept()[0]
        except TimeoutError:
            raise accept.Failed("QEMU doesn't start: " + os.path.relpath(log.name)) from None
        self.uart.setblocking(False)
        control = socket.socket(socket.AF_UNIX)
        for _ in range(100):
            try:
                control.connect(os.path.relpath(qmp))
                break
            except OSError:
                time.sleep(.1)
        self.control = control.makefile("rw")
        self.control.readline()
        self.tell("qmp_capabilities")
        self.before, self.since = 0.0, time.time()
        self.started = None                                                             # the ESP32's own start-up text, until the first request

    def tell(self, command):
        self.control.write(json.dumps({"execute": command}) + "\n")
        self.control.flush()
        while not {"return", "error"} & set(json.loads(self.control.readline())):       # events come in between
            pass

    def power_off(self):
        if self.process:
            self.process.kill()
            self.process.wait()

    @property
    def ms(self):
        return 1000 * (self.before + (time.time() - self.since if self.since else 0))

    def pause(self):
        if self.since:
            self.before, self.since = self.ms / 1000, None
            self.tell("stop")

    def go_on(self):
        if not self.since:
            self.tell("cont")
            self.since = time.time()

    def read(self):
        """Bytes for the line. On a real board the start-up text comes out of other pins than the RS485 chip's."""
        try:
            data = self.uart.recv(4096)
        except BlockingIOError:
            must(self.process.poll() is None, "QEMU has ended")
            return b""
        if self.started is not True:
            text = (self.started or b"") + data
            at = re.search(rb"\x01[\x03\x04]\x00", text)
            self.started = True if at else text
            return text[at.start():] if at else b""
        return data


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- the inverter at the dongle's port

class Rig:
    """One inverter, one dongle, and the line between them. files: [(chip, path)] to install, in this order."""

    def __init__(self, image, folder, start, files, faults):
        self.folder, self.files, self.faults, self.begun = folder, files, faults, time.time()
        self.u = accept.Unit(accept.arm_unit(start["arm"]), accept.dsp_file(start["dsp"]), boots=accept.has_boot(start["arm"]))
        self.versions = {c: accept.version(c, start[c]) for c in start}
        self.u.says(*self.versions.values())
        self.u.k.arm.ports["usart3"].tx.clear()
        self.sent, self.hurt, self.installed, self.cut = {}, {"lost": 0, "damaged": 0, "answers damaged": 0}, [], False
        self.frame, self.heard, self.last, self.answer, self.resets = bytearray(), 0, 0, 0, 0
        self.mark()
        self.dongle = Dongle(image, folder)
        self.zero = self.u.k.ms
        self.say("the inverter says %s/%s" % tuple(self.versions.values()))

    def say(self, what):
        print("%6.1f s  %s" % (time.time() - self.begun, what), flush=True)

    def mark(self):
        """The flash contents that the next update starts from."""
        self.before = bytes(self.u.flash.bytes), self.u.dsp.now()
        self.u.flash.log, self.u.dsp.log = Journal(), Journal()

    def request(self, frame):
        """A whole frame from the dongle goes to the inverter, or what the line leaves of it."""
        self.last, n = frame[1], self.sent.get(frame[1], 0) + 1
        self.sent[frame[1]] = n
        if self.last == 0x21:
            self.say("0x21: %d packets, tag %s" % (struct.unpack_from("<H", frame, 16)[0], frame[12:16].decode("latin-1")))
        if self.last == 0x23:
            must(n <= len(self.installed) + 1, "0x23 once more than files")
            must(accept.arm_app(self.u.flash.bytes) == accept.arm_app(self.before[0]) and self.u.dsp.now() == self.before[1], "a flash changed before 0x23")
            self.say("0x23, after %d frames 0x22; both chips unchanged" % self.sent[0x22])
        if self.faults and self.last == 0x22:
            if not self.cut and struct.unpack_from("<H", frame, 12)[0] == LOSES_POWER_AT:
                self.cut = True
                self.say("the dongle loses power at packet %d" % LOSES_POWER_AT)
                self.dongle.power_off()
                self.u.run(3000)
                self.u.k.arm.ports["usart3"].tx.clear()
                self.dongle.power_on()
                self.zero = self.u.k.ms
                return
            if n % 15 == 4:
                self.hurt["lost"] += 1
                return
            if n % 19 == 6:
                self.hurt["damaged"] += 1
                frame[300] ^= 0x10
        self.u.k.arm.send(bytes(frame), "usart3")

    def from_dongle(self):
        data = self.dongle.read()
        if not data:
            return
        if self.frame and self.dongle.ms - self.heard > 100:                            # a gap: whatever that was, a new frame starts
            self.frame.clear()
        self.frame += data
        self.heard = self.dongle.ms
        if len(self.frame) >= 8 and crc(bytes(self.frame[:-2])) == self.frame[-2:]:
            frame, self.frame = self.frame, bytearray()
            self.request(frame)

    def to_dongle(self):
        port = self.u.k.arm.ports["usart3"]
        data = bytearray(b for _, b in port.tx)
        if data:
            port.tx.clear()
            self.answer += len(data)
            if self.faults and self.last == 0x22 and self.answer >= 15 and self.sent[0x22] % 17 == 3:
                data[0] ^= 4
                self.answer = 0
                self.hurt["answers damaged"] += 1
            self.dongle.uart.sendall(data)

    def restarts(self):
        """The ARM or the DSP has restarted: if that ends an update, it must have gone right."""
        u = self.u
        if u.flash.end:
            must(u.flash.end == "reset", "the ARM stopped: " + u.flash.end)
            self.dongle.pause()
            if bytes(u.flash.bytes[accept.M.marker - accept.ARM_BASE:][:4]) == b"LOCB":
                chip, path = self.expected("arm")
                must(not u.flash.log.refused, "the App's own writes were refused: %s" % u.flash.log.refused[:3])
                u.flash.log = Journal()
                self.versions[chip] = accept.version(chip, path)
                accept.arm_install(u, self.before[0], accept.arm_app(accept.arm_file(path)), *self.versions.values())
                self.done(chip)
            else:
                must(u.arm_restart() == ["App"], "the ARM didn't just restart")
                self.say("the ARM restarted")
            u.k.arm.ports["usart3"].tx.clear()
        if u.resets != self.resets:
            self.resets = u.resets
            chip, path = self.expected("dsp")
            accept.dsp_done(u, self.before[1], accept.dsp_file(path))
            must(accept.arm_app(u.flash.bytes) == accept.arm_app(self.before[0]), "the ARM's App changed too")
            self.versions[chip] = accept.version(chip, path)
            self.done(chip)

    def expected(self, chip):
        must(len(self.installed) < len(self.files) and self.files[len(self.installed)][0] == chip, "the %s was updated, but not by us" % chip.upper())
        must(self.sent.get(0x23, 0) == len(self.installed) + 1, "an install without 0x23")
        return self.files[len(self.installed)]

    def done(self, chip):
        self.installed.append(chip)
        self.mark()
        self.say("%s %s is in flash as in the vendor's file, each part erased once, the bootloader unchanged" % (chip.upper(), self.versions[chip]))

    def run(self, user):
        """Until the user has seen the end of it."""
        while user.poll() is None:
            must(time.time() - self.begun < LIMIT, "it takes too long")
            self.from_dongle()
            behind = self.dongle.ms - (self.u.k.ms - self.zero)
            if behind > 40:
                self.dongle.pause()
            elif behind < 8:
                self.dongle.go_on()
            if behind > 0:
                self.u.k.arm.baud = 19200
                self.u.run(5)
            else:
                time.sleep(.002)
            self.to_dongle()
            self.restarts()
        must(user.returncode == 0, "the page or the dongle didn't do what the user expects")
        must(len(self.installed) == len(self.files), "only installed: %s" % self.installed)
        must(self.sent[0x23] == len(self.files), "0x23 sent %d times" % self.sent[0x23])
        must(not self.faults or self.cut and all(self.hurt.values()), "the line was too good: %s" % self.hurt)
        self.dongle.power_off()
        self.u.run(1500)                                                                # an answer that is still on its way
        # The App only answers the vendor's framing again some 20 s after the dongle's plain Modbus.
        self.u.says(*self.versions.values(), wait=60000)
        again = self.u.power_cycle()
        again.says(*self.versions.values())
        self.say("after a power cut it still says %s/%s" % tuple(self.versions.values()) + (". The line: %s" % self.hurt if self.faults else ""))


def one(image, folder, start, files, faults):
    """A run, in a process of its own."""
    rig = user = None
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))                               # so that QEMU and the browser end too
    try:
        rig = Rig(image, folder, start, files, faults)
        now, steps = dict(rig.versions), []
        for chip, path in files:
            now[chip] = accept.version(chip, path)
            steps.append({"chip": chip, "file": path, "version": now[chip], "then": "ARM %(arm)s, DSP %(dsp)s" % now, "entity": "%(arm)s%(dsp)s" % now})
        job = {"url": "http://127.0.0.1:%d/" % rig.dongle.port, "folder": folder, "password": PASSWORD, "steps": steps, "restarts": int(faults),
               "before": "ARM %(arm)s, DSP %(dsp)s" % rig.versions, "foreign": {"file": bench.firmware("arm", "15", "6000xp"), "model": "6000XP"} if accept.M.name != "6000xp" else
               {"file": bench.firmware("arm", "07"), "model": "12000XP"},
               # the page knows that the 12000XP's DSP 09 needs ARM 07
               "early": files[1][1] if [s["version"] for s in steps] == ["07", "09"] and accept.M.name == "12000xp" else None}
        user = subprocess.Popen(["node", os.path.join(HERE, "dongle_upgrade_page.mjs"), json.dumps(job)])
        rig.run(user)
        print("PASSED", flush=True)
        return 0
    except accept.Failed as e:
        print("FAILED: %s" % e, flush=True)
        return 1
    finally:
        if user and user.poll() is None:
            user.terminate()
        if rig:
            rig.dongle.power_off()


def main():
    model = os.environ.get("MODEL", "12000xp")
    if model not in accept.MODELS:
        sys.exit("MODEL: %s, not %s" % (" or ".join(accept.MODELS), model))
    M = accept.M = accept.MODELS[model]
    if sys.argv[1:]:
        return one(**json.loads(sys.argv[1]))
    asked = {c: os.environ.get(c.upper()) for c in ("arm", "dsp")}
    if not any(asked.values()):
        asked = dict(zip(asked, M.releases[-1]))
    files = [(c, v if os.path.exists(v) else accept.bench_file(c, v)) for c, v in asked.items() if v]
    only = os.environ.get("ONLY", "clean,faults").split(",")
    must(set(only) <= {"clean", "faults"}, "ONLY: clean or faults")
    for what, there in [("a file " + path, os.path.exists(path)) for _, path in files] + [
            ("lxp-esphome in LXP_ESPHOME_DIR", os.path.exists(os.path.join(ESPHOME_DIR, "dongle.yaml"))),
            ("Espressif's qemu-system-xtensa in QEMU", shutil.which(QEMU)), ("esphome in ESPHOME", shutil.which(os.environ.get("ESPHOME", "esphome"))),
            ("node", shutil.which("node"))]:
        must(there, "needs %s. docs/43 says how" % what)
    why = dsp_link.available(accept.bench_file("arm", M.releases[-1][0]), accept.any_dsp())
    must(not why, why)
    dsp_link._native(M.dsp_class.NATIVE, M.dsp_class.STATE)                             # compile it once, before the processes start
    # A chip that gets a file starts with the version before. One that doesn't has what belongs to the other's: to the new one's for a DSP file.
    start = {c: accept.previous(c, path) for c, path in files}
    for c, other in ("arm", "dsp"), ("dsp", "arm"):
        if c not in start:
            start[c] = accept.partner(other, dict(files)[other])
    start = {c: start[c] for c in ("arm", "dsp")}
    rev = subprocess.check_output(["git", "describe", "--always", "--dirty"], cwd=ESPHOME_DIR, text=True).strip()
    print("building lxp-esphome %s for the %s" % (rev, model), flush=True)
    image, running = build(model), {}
    for name in only:
        folder = os.path.join(OUT, model + "-" + name)
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)
        job = {"image": image, "folder": folder, "start": start, "files": files[:1] if name == "faults" else files, "faults": name == "faults"}
        with open(os.path.join(folder, "log.txt"), "w", encoding="utf-8") as h:
            running[name] = subprocess.Popen([sys.executable, os.path.abspath(__file__), json.dumps(job)], stdout=h, stderr=h)
    good = True
    for name, process in running.items():
        good &= process.wait() == 0
        folder = os.path.join(OUT, model + "-" + name)
        print("\n%s (%s)" % (name, os.path.relpath(folder)))
        with open(os.path.join(folder, "log.txt"), encoding="utf-8") as h:
            print(h.read(), flush=True)
    return 0 if good else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except accept.Failed as e:
        sys.exit("can't run: %s" % e)
