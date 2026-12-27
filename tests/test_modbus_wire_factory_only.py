#!/usr/bin/env python3
"""
How the factory ceaa-07xx image answers a Modbus request, whichever register it is about (data/protocol.yaml, 12000XP).

Requests go in byte by byte through the USART3 interrupt while the App's own scheduler runs (tools/modbus_wire.py), so the
address, CRC, length and framing checks under test are the App's own. Factory-specific: our firmware is stricter on purpose.

    python3 tests/test_modbus_wire_factory_only.py reference/ceaa-07xx_vE_260214.bin

The image is proprietary and never committed; without one the tests SKIP. Needs `pip install unicorn`. Takes about two minutes.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in (os.path.join(HERE, "..", "tools"), HERE):
    sys.path.append(d)
from arm_sim_runner import Skip, run_tests                                              # noqa: E402
from modbus_wire import Wire, crc, parse, plain, req, req16                             # noqa: E402

_IMAGE, _BOOTED = [None], []
SN, HR15 = b"1234567890", 15
GOOD, PLAIN = req(3, HR15, 1, SN), plain(3, HR15, 1)
PLAIN_REPLY = bytes.fromhex("01030200017984")


def _wire():
    if not _IMAGE[0] or not os.path.exists(_IMAGE[0]):
        raise Skip("no factory image given (pass a flat .bin as the argument)")
    if not _BOOTED:
        w = Wire("12000xp", ticks=2000, path=_IMAGE[0])
        assert w.ask(req16(2, [0x3231, 0x3433, 0x3635, 0x3837, 0x3039], SN)), "the serial number was not accepted"
        w.write(64, 90)
        w.write(65, 80)
        _BOOTED.extend([w, w.snapshot()])
    w, base = _BOOTED
    w.restore(base)
    return w


def _answers(w, frame=GOOD):
    r = parse(w.ask(frame))
    assert r and r["crc"] and r["words"] == [1], "the control read got %r" % (r,)
    return r


def test_serial_number_and_address():
    w = _wire()
    assert _answers(w, req(3, HR15, 1, b"XXXXXXXXXX"))["sn"] == SN
    assert _answers(w, req(3, HR15, 1, SN, addr=0))["addr"] == 1
    for a in (2, 247, 255):
        assert w.ask(req(3, HR15, 1, SN, addr=a)) == b"", "address %d was answered" % a
    _answers(w)


def test_silence_for_a_bad_crc_and_an_unknown_function():
    w = _wire()
    assert w.ask(GOOD[:-1] + bytes([GOOD[-1] ^ 1])) == b""
    _answers(w)
    for f in (1, 5, 0x17):
        body = bytes([1, f]) + SN + b"\x0f\0\1\0"
        assert w.ask(body + crc(body)) == b"", "function %#x was answered" % f
        _answers(w)


def test_read_limits():
    w = _wire()
    assert w.read(3, 0, 0) == []
    assert len(w.read(3, 0, 127)) == 127
    for reg, n in ((0, 128), (4094, 1), (4997, 2)):
        r = w.read(3, reg, n)
        assert r["exception"] == 2 and r["length"] == 17 and r["func"] == 0x83, (reg, n, r)
    for reg, n in ((4093, 1), (4998, 2), (65530, 10)):
        assert len(w.read(3, reg, n)) == n, (reg, n)
    assert w.read(4, 4094, 1) == [0]


def test_a_multiple_write_stops_at_the_first_refusal():
    w = _wire()
    r = parse(w.ask(req16(64, [50, 251, 60], SN)))
    assert r["exception"] == 3, r
    assert w.read(3, 64, 2) == [50, 80]


def test_standard_modbus_answers_from_the_fourth_request():
    w = _wire()
    assert [w.ask(PLAIN) for _ in range(5)] == [b"", b"", b"", PLAIN_REPLY, PLAIN_REPLY]
    assert w.ask(GOOD) == b"", "the dongle's framing still works"
    for _ in range(6):
        w.ask(PLAIN[:-1] + b"\0")
    _answers(w)
    assert w.ask(PLAIN) == b""


def test_a_cut_request_costs_the_next_one():
    w = _wire()
    w.ask(GOOD[:10], wait=60)
    assert w.ask(GOOD) == b""
    _answers(w)
    w.ask(GOOD[:10], wait=150)
    _answers(w)


def _main(argv):
    args = [a for a in argv[1:] if not a.startswith("-")]
    if args:
        _IMAGE[0] = args[0]
    return run_tests("Modbus on the wire, factory 12000XP", _IMAGE[0] or "<none>", globals())


if __name__ == "__main__":
    sys.exit(_main(sys.argv))
