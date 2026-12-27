# 57 — 6000XP Modbus surface, and two real-panel photos

**Status: ✅ Modbus read limits, constant registers, the address-space sweep and the HR boundary sweep done
(emulated); ✅ two real panel photos checked against the emulated LCD; ✅ IR 153's LCD page found.**

Image: `ccaa-xx12xx_comm_250806` (flat md5 `b7935ab74339cdff8e984a276c377974`; bootloader at `0x08000000`,
App at `0x08005000`; private, `lxp-factory/6000xp/`, see [`reference/README.md`](../reference/README.md)).
Manual: the 6000XP user manual v1.7.3 (private).

This doc is the research trail. The register facts live in the authoritative files under
[`wiring/ARM-UART5-dongle/`](wiring/ARM-UART5-dongle/registers.md), and the front panel itself is
described in [docs/12](12-6000xp.md) and the 6000XP section of
[provenance.md](wiring/ARM-UART5-dongle/provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

> Landed 2026-12-21 from the unmerged branch `claude/eager-wright-5c4m18` (work of 2026-12-19/20).
> That branch had its own segment-LCD tool (`tools/lcd6k.py`) and a front-panel doc. Main had meanwhile
> traced the same panel with `tools/seg6k.py` / `tools/seglcd.py`, so neither of those was landed. Only
> the findings main didn't have are here.

## Modbus surface (black-box, emulated 2026-12)

The factory image answers Modbus on USART3 in the emulator, the same port the 12000XP's black-box
tests use (`tests/arm_sim_modbus.py` `ModbusDsp`, `tests/settings_contract.py` `FactoryBackend`). The
RTOS dongle task on UART5 isn't driven, as on the 12000XP. Both ports share the read handler
(`0x08036180`, the same shape as ceaa-07xx `sub_0801ef68`).

**Read limits:** the same as the 12000XP ([docs/31 Q12](31-factory-quirks.md)):

- functions `0x03` and `0x04` serve up to **127 registers** per request; 128 or more returns exception 2;
- there is no 40-register group rule: `0,41` and `39,2` are both served;
- function `0x03` refuses a request whose `start+count` falls in `[0x0FFF, 0x1388)`;
- the dongle block at 5000+ and register 65535 answer.

**Registers that always read a constant** (static sweep of IR 0-239 and HR 0-259: the getter reads no RAM,
and the read handler doesn't route the register elsewhere):

| space | constant | differs from the 12000XP |
|---|---|---|
| IR | 9, 30, 44-45, 78, 108-112, 114, 139, 171-173, 175-192, 205-209, 214-231, 236-239 (all 0) | IR 3, 64, 67 are served here, constant on the 12000XP |
| HR | 7-8 (`cc`/`aa`, model code), 11, 22 (always 65), 41, 54-58, 67, 74, 76-89, 92-97, 104, 114-118, 121-124, 132, 134-143, 145, 163, 165-167, 171-175, 181-193, 199-200, 202-203, 205-212, 218-219, 230-233, 235-236, 238-252 | HR 246-247 constant here; HR 9 served (firmware version) |

IR 154-169 are not on that list: the read handler serves them from a RAM struct before it calls the getter
(below). A live read of IR 0-599 and HR 0-399 on a fresh boot agrees with the list. On that boot most served
IRs read 0 as well, because no DSP is attached; the non-zero ones were IR 62, 77, 80, 113, 125/126, 174, 581, 584.

### The rest of the address space (sweep of every register to 65535)

The function-`0x04` read handler (`0x08036248`-`0x08036414`) routes six ranges to their own sources and sends
everything else to the getter. The 12000XP handler has the same ranges (`0x0801f16a`-`0x0801f2b0`).

| IR range | served? | what |
|---|---|---|
| 154-169 | yes, by the handler | struct `0x200068ac` +0x44..+0x63; no writer found ([IR 153-235](wiring/ARM-UART5-dongle/topics/diagnostics.md)) |
| 240-399 | no | constant 0 |
| **400-519** | yes, by the handler | **fault history**, 20 × 6 ([IR 400-1119](wiring/ARM-UART5-dongle/topics/event-history.md)) |
| 520-556, 558-589 | yes, by the getter | extended block (12000XP: 521-523, 525-576, 579-598, [IR 521-598](wiring/ARM-UART5-dongle/topics/diagnostics.md)) |
| 600-899 | yes, by the handler | 300-word table, cleared at boot; filled by the DSP ([docs/73](73-dsp-debug-table.md), corrected 2026-12) |
| 900-999, 1120-4999 | no | constant 0 |
| **1000-1119** | yes, by the handler | **warning history**, 20 × 6 |
| 5000-5126 | yes, by the handler | per-pack bank (`sub_0803a288`, [IR 5000-5126](wiring/ARM-UART5-dongle/topics/battery-packs.md)) |
| 5127-65535 | no | constant 0 |

| HR range | served? | what |
|---|---|---|
| 260-600 | no | constant 0 |
| 601-606 | yes, by the getter | 601: u32 at `0x200063cf` (settings store); 602: AFCI channel mask byte `0x200063de`, default 10, as the 12000XP's HR 602 ([AFCI](wiring/ARM-UART5-dongle/topics/arc-fault.md)); 603 and 605: both read `0x200063bd`; 604: byte `0x200074c6`; 606: u32 `0x20006918`. The 12000XP serves 602-610 instead (607-610 are absent here; 601 is new) |
| 607-4094 | no | constant 0 |
| 4095-4999 | — | read guard: function `0x03` with `start+count` in `[0x0FFF, 0x1388)` returns exception 2 |
| 5000-5015 | yes, by the handler | a small table near `0x20003bd4`; not identified |
| 5016-5017 | yes, by the getter | as the 12000XP's (u32 `0x2000d8a8` there) |
| 5018-65535 | no | constant 0 |

"Constant" means the code returns a fixed value. That was shown per register by the getter sweep plus the
handler's range checks. The real-unit 12000XP capture (`tools/lxp_pcap.py`, IR 0-380) agrees: IR 154-169 and
IR 254-380 read 0 there.

The event-history ranges are traced end to end, with injected events, in
[event-history](wiring/ARM-UART5-dongle/topics/event-history.md) and
[docs/31 Q33](31-factory-quirks.md). The same tool found the 18kPV's IR 186-245 echo
([docs/31 Q34](31-factory-quirks.md)).

### Write ranges

The 12000XP's whole-HR boundary sweep (`tests/wrsem_contract.py`, 119 vectors at min-1 / min / max / max+1
on a fresh boot), run against this image, gives the **same verdict on 115**. That includes:

- the not-writable set HR 22, 67, 74, 82, 83, 145, 163, 165 (exception 2);
- the read-only HR 9/10 (exception 4);
- the tighter and one-sided bounds of [docs/31 Q11](31-factory-quirks.md);
- the boot-state gates on HR 113 and HR 144.

The four differences are HR 101 and HR 102 (charge and discharge current): both accept 0-110 and reject 111
and above, where the 12000XP accepts 140. Main had already recorded that limit from `tools/write6k.py`
([docs/31 Q26](31-factory-quirks.md)); this sweep confirms it independently. Registers without a numeric
range (bitfields, time windows, command registers) were not swept, on either model.

## Real-unit check: two 6000XP panel photos

Two photos of running 6000XPs' home screens, supplied by the owner (2026-12) and kept privately in
`lxp-factory/6000xp/photos/` (firmware build not recorded on either). Areas are the manual's (v1.7.3 §11.1,
printed pp.37-38). On the branch (2026-12-19) each value was set in the emulator with `tools/lcd6k.py`, and
the render agreed with the photo. Those renders weren't repeated with `tools/seg6k.py`. The source entry
is in [provenance.md](wiring/ARM-UART5-dongle/provenance.md#6000xp-panel-photos).

**Photo 1** (`6000XP-LCD-home-ccaa-xx12xx-2026-12.jpg`; split-phase, generator input, lithium):

| panel shows | area | register |
|---|---|---|
| `PV1` `353 V` | 2 (PV), item 1: whole volts, no decimal point (3532 × 0.1 V) | IR 1 |
| `BAT.` `53.5 V`, `Li-ion` | 3 (battery), item 1: one decimal for the lithium type | IR 4 |
| `GEN` `0 Hz` | 8 (grid/generator): **no** decimal point at zero (60.01 Hz renders `60.0`) | IR 122 |
| `UPS` `2` `120 V`, `UPS Enable` | 5 (UPS): the L2 voltage | IR 128 |
| `Normal` smiley, empty code field | 4 (codes): no fault or warning bit set | IR 60-63 |
| `5 %` with a small `2`, bottom right | 6 (load %): the L2 figure | — (unserved RAM) |
| clock `12:26:41` | 1 (general information) | HR 12-14 |

The areas show different items at the same moment (PV item 1, UPS L2, the generator frequency): each area
cycles on its own.

**Photo 2** (`6000XP-LCD-home-STA11-bypass-2026-12.jpg`; single-phase 230 V output):

| panel shows | area | register |
|---|---|---|
| `STA : 11` | 1: IR 0 = 0x11 (manual §13.1: 11 = Bypass) | IR 0 |
| `GRIDA` `234 V`, grid → load arrow | 8, grid voltage | IR 12 |
| `Load` `3.25 kW` | 7 (load): 2 dp below 10 kW | — (unserved `0x20006ba4`, as on the 12000XP) |
| `65 %` (no index mark) | 6: the total load % | — (unserved `0x20006bc2`) |
| `UPS Enable` `234 V` | 5, UPS voltage | IR 20 |
| `BAT.` `49.9 V` `Li-ion`; `PV1` `181 V` | 3, item 1; 2, item 1 | IR 4; IR 1 |

Bypass means the grid supplies the load, which matches the screen's grid → load arrow. 3.25 kW at 65 %
suggests the percentage is of 5.0 kW. That is an inference from one photo; the code reads a stored
percentage, so the base isn't visible in the image.

**Area 6 (load %)**, from the branch's trace (renderer `0x0800f6c4`): stored in 0.1 % and drawn as a whole %
(650 → `65`). With HR 1 bit 3 clear it shows the total from `0x20006bc2`. With the bit set it cycles L1
(`0x20006bc4`, index mark 1) and L2 (`0x20006bc6`, index mark 2). **No input register serves any of the
three.** That fits both photos: photo 1's `5 %` has mark 2, photo 2's `65 %` has none.

## IR 153 is drawn on the 6000XP, while AC couple is engaged

✅ Settled 2026-12. Two tools had disagreed, and both were right:

- `tools/lcd6k.py` (branch, not landed) pins area 8's cycle counter (`0x2000748e`) to each value from 0 to 9.
  At 9 it draws IR 153's RAM (`0x20006bb0`) in `kW`, as a tenth item.
- `tools/seg6k.py trace ir 153 154 --pages=14` steps the page tick the way the firmware does. In the boot
  state it finds IR 153 on no page, and area 8 has 9 pages.

**IR 77 bit 2** raises the limit from 9 to 10 (`0x08006d34`). It is set only while AC couple (HR 179 bit 11) is
enabled and its controller has engaged, which the boot state never does. `tools/seg6k.py accouple` engages it
through the firmware's own controller, and the tenth page then shows IR 153. Trace:
[ac-couple-smart-load](wiring/ARM-UART5-dongle/topics/ac-couple-smart-load.md#trace-evidence-6000xp).

## Tools

```bash
python3 tools/hex2bin.py ../lxp-factory/6000xp/ccaa-xx12xx_comm_250806.hex reference/ccaa-xx12xx_comm_250806.bin
python3 tools/hist_inject.py 6000xp      # also 12000xp, 18kpv; exits non-zero on any failed check
```

`tools/hist_inject.py` is read-only: it seeds RAM in the emulator and reads registers through the firmware's
own handlers. Re-run on 2026-12-21 against current `main`: 6000XP 22 checks, 12000XP 21, 18kPV 16, all pass.

## Test coverage

Read-only RE tools only; no unit tests. The event-history coverage note is in
[event-history](wiring/ARM-UART5-dongle/topics/event-history.md#test-coverage).
