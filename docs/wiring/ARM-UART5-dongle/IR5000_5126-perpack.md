# IR 5000-5126 — per-pack battery bank (undocumented; `0x4xx`-fed; live-but-unexplained)

> **Dongle Modbus**, input registers (func `0x04`, read-only). **Undocumented** —
> not in the EG4 18kPV-12LV Modbus PDF, not in `modbus_map.h`'s 0-152 map. See the
> [index](registers.md). Recovered from the factory `ceaa-07xx` image; full analysis
> in [`docs/34` §2b](../../34-multi-battery-can.md), live capture + the open feed
> question in [`docs/34` §2d](../../34-multi-battery-can.md#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp).

## Status up front

The factory firmware **serves** a per-pack battery bank on input registers
**5000-5126**, and a production-12000XP capture (same `ceaa`/V2.06 family) shows the
dongle **polling and uploading this window every cycle** alongside IR 0-380, with two
**populated** records (bases 5000/5030) named `Battery_ID_01` / `Battery_ID_02` and a
valid Modbus CRC. So the bank is real, reachable, and non-empty on a live system.

**But how it gets filled on that system is unresolved.** On the inverter side the
bank is fed **only by CAN `0x4xx`** (re-confirmed in the harness: aggregate-only and
the EG4-LL `0x3xx`/`0x37x` frames both leave it all-zero; it is id-keyed to
`0x400|sub<<5|pack`). Yet the capture's packs are EG4-LL `BATT_IN280-Z03T13`, whose
bench image emits **no `0x4xx`** in its static TX table. The ASCII `Battery_ID` is
**not a code literal in any image** (inverter, battery, or ESP32 dongle), and the
dongle is a dumb relay — so the data is battery-sourced runtime/NV data that reached
the inverter as `0x4xx`, most likely via a **master-mode per-pack emitter** a single
bench unit never fires (hypothesis; needs a CAN capture). See [`docs/34` §2d](../../34-multi-battery-can.md#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp).

- **Register addressing, dongle framing, field semantics:** proven (below / §2d).
- **The `0x4xx` → 5000 fill path:** proven in firmware + harness.
- **That `BATT_IN280-Z03T13` emits `0x4xx`:** *not* proven — inferred from the live
  populated bank, not yet seen on the bus.

## Addressing

```
input register = 5000 + 30*pack_slot + field      field = 0..26 (27 u16 per pack)
```

- **30 register slots per pack**, 27 used; four pack slots visible per poll at bases
  **5000 / 5030 / 5060 / 5090**.
- A page index cycles for **>4 packs** (pack index is 5 bits → up to 32 packs page
  through 5000-5126). A slot reads **0** when that pack is not present.
- Served by the getter `sub_08020cc0`, gated by a pack-present bitmask
  (`0x2000a770`) and page count (`0x2000a8ae`), from a per-pack array
  (`0x2000691c`, stride `0x36`). Machine-readable map:
  [`include/inv/perpack_map.h`](../../../include/inv/perpack_map.h).

## Field layout (per pack) — structure and meaning both confirmed

Each field is a **little-endian u16, unscaled** (the parser `sub_080205d4` is a
straight byte copy). Fields are sourced from CAN frames
`id = 0x400 | (subtype<<5) | pack`. The **meaning** column is from the production
capture ([`docs/34` §2d](../../34-multi-battery-can.md#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp));
**bold** meanings are cross-checked against a known-scale aggregate register in the
same capture, the rest are best-read from magnitude.

| field | reg (pack@5000) | CAN id (subtype) | source bytes | meaning (scale) |
|---|---|---|---|---|
| 0-1 | 5000-5001 | `0x400` (0) | b0:1, b2:3 | (zero in capture) |
| 2 | 5002 | `0x400` (0) | b4 (lo) ‖ b7 (hi) — split pair | status/flags (`0xc002`) |
| 3 | 5003 | `0x400` (0) | b5:6 | pack capacity, prob. (Ah; 280 per pack, sum = IR97 560) — *was* "charge-current limit", see provenance |
| 4 | 5004 | `0x420` (1) | b0:1 | **charge-voltage ref (0.1 V, = IR83)** |
| 5 | 5005 | `0x420` (1) | b2:3 | charge-current limit, prob. (0.1 A; 200 per pack, sum = IR81 400) — *was* "discharge" |
| 6 | 5006 | `0x420` (1) | b4:5 | discharge-current limit, prob. (0.1 A; 2000 per pack, sum = IR82 4000) |
| 7 | 5007 | `0x420` (1) | b6:7 | limit, prob. (450 — reads like 45.0 V discharge cut-off, but IR84 = 0; unpinned) |
| 8 | 5008 | `0x440` (2) | b0:1 | **pack voltage (0.01 V; aggregate IR4=0.1 V)** |
| 9 | 5009 | `0x440` (2) | b2:3 | **pack current (signed, 0.1 A)** |
| 10 | 5010 | `0x440` (2) | b4:5 | **SOC (lo) ‖ SOH (hi), % (= IR5)** |
| 11 | 5011 | `0x440` (2) | b6:7 | cycle count, prob. |
| 12 | 5012 | `0x460` (3) | b0:1 | **max cell temp (= IR103)** |
| 13 | 5013 | `0x460` (3) | b2:3 | **min cell temp (= IR104)** |
| 14 | 5014 | `0x460` (3) | b4:5 | **max cell voltage (mV, = IR101)** |
| 15 | 5015 | `0x460` (3) | b6:7 | **min cell voltage (mV, = IR102)** |
| 16 | 5016 | `0x480` (4) | b0:1 | status/flags (differs per pack) |
| 17 | 5017 | `0x480` (4) | b2:3 | firmware/version (`0x0101`) |
| 18 | 5018 | `0x480` (4) | b4:5 | version/protocol (`0x0203`) |
| 19-25 | 5019-5025 | `0x4A0`/`0x4C0` (5,6) | b0:7 / b0:5 | **ASCII pack id** (`"Battery_ID_0N"`) |
| 26 | 5026 | `0x4C0` (6) | b6 (u8, hi 0) | (string tail / zero) |

**Field meaning is confirmed** by the §2d capture — the bolded rows against
known-scale aggregate registers, the rest by magnitude. The ASCII id in fields 19-25
is **not a code literal in any image** (inverter `ceaa-07xx_vE_260214.bin`, battery
`BATT_IN280-Z03T13.bin`, or the ESP32 dongle), so it is battery-sourced runtime/NV
data (a configured pack name), not an ARM/dongle-synthesised label — though the CAN
frame carrying it into the bank is **not yet observed on the bus** (§2d). The
subtype/byte→field mapping is from the inverter's `0x4xx` parser; it holds for data
that arrives as `0x4xx`, which is the bank's only fill path. `perpack_map.h` keeps the
**structural** names (`PP_S<subtype>_W<word>`) as the stable index and now carries the
semantic read in comments.

## Where the data comes from

CAN **`0x4xx`** → parser `sub_080205d4` → per-pack array `0x2000691c[pack]` +
presence bitmask `0x2000a770` / count `0x2000a8ae` → getter `sub_08020cc0` →
input registers 5000-5126 → dongle.

The inverter-side path is proven in firmware + harness with **synthetic** `0x4xx`
frames (`tests/test_arm_sim_factory_only.py::test_per_pack_telemetry_reaches_modbus`).
A production-12000XP capture ([`docs/34` §2d](../../34-multi-battery-can.md#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp))
shows the window **populated and uploaded** with two real packs — proving the bank is
live — but on packs (`BATT_IN280-Z03T13`/EG4-LL) whose **bench image emits no `0x4xx`**
in its static TX table (§2b). So the upstream leg (what makes the live stack emit the
`0x4xx` this path consumes) is **inferred, not observed**: most likely a master-mode
per-pack emitter a single bench unit never fires (§2d). The `0x311-0x321`/`0x370-0x381`
extended frames an EG4-LL *does* send go to internal scalars via `sub_08021b68`, which
the Modbus getters do not read.

## Contrast with the live battery surface

| what | register(s) | live? |
|---|---|---|
| aggregate pack SOC/SOH, V/I/T, limits, faults, cell min/max | [IR 5](IR005-SOC_SOH.md), [IR 81-106](IR081_106-BMS.md) | ✔ yes, any pack (CAN `0x351/355/356/359`) |
| **per-pack** V/SOC/cell detail, one block per stacked pack | **IR 5000-5126** (this doc) | ✔ populated on a live 2-pack stack (§2d); needs CAN `0x4xx`, whose source on that stack is not yet observed |

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)); ccaa-xx12xx (6000XP, method in [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).
> **None of the documents covers this bank:** the Modbus PDF stops well short of
> IR 5000, neither the 12000XP manual nor the 18kPV manual has a per-pack screen or table (searched "pack", "Battery_ID", "cell voltage": only the 12000XP Battery-tab aggregate rows, 12000XP manual p.49), and no factory HMI Data-menu row
> sources the per-pack array (`tools/hmi_data_trace.py` lists none). Everything below
> is therefore **firmware trace** (structure) plus the **live capture** of
> [`docs/34` §2d](../../34-multi-battery-can.md#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp)
> (meaning/scale), re-decoded in this pass. No field is *traced* in the provenance.md
> sense (that needs an HMI end). "Medium" here means: firmware-traced and the live
> value matches a traced aggregate register (IR 4/5/81/82/83/97/101-104) by equality,
> max/min or sum; "low" means magnitude only. provenance.md has no rating signal for this
> case (no HMI, no manual, no Modbus PDF): the live-capture match stands in for the Modbus PDF
> in its "firmware trace + Modbus PDF" medium, and it is **not** a real-unit *display* reading,
> so nothing here can reach high. The capture has two **identical-model**
> packs, so "sum" and "2 × one pack" cannot be told apart for the limit/capacity rows.

### Summary (for downstream register maps)

Registers for the pack at base `B` = 5000 + 30·slot (shown for slot 0).

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 5000-5001 | PP_S0_W0/W1 | (unknown) | — | 1 | 0 | no | low (0 live) | no | low (served: pack table `0x20005298`, gated by `0x20009a9a`; no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5002 | PP_S0_W2 | pack status/flags | bitfield | 1 | 0 | no | low | no | low (served from `0x2000529c` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5003 | PP_S0_W3 | pack capacity (prob.) | Ah | 1 | 0 | no | low (sum matches IR 97) | no | low (served from `0x2000529d` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5004 | PP_S1_W0 | charge-voltage reference | V | 0.1 | 1 | no | medium (firmware trace + live capture = IR 83; no HMI, manual or Modbus PDF) | no | low (served from `0x200052a0` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5005 | PP_S1_W1 | charge-current limit (prob.) | A | 0.1 | 1 | no | low (sum matches IR 81) | no | low (served from `0x200052a2` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5006 | PP_S1_W2 | discharge-current limit (prob.) | A | 0.1 | 1 | no | low (sum matches IR 82) | no | low (served from `0x200052a4` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5007 | PP_S1_W3 | (limit, unpinned) | — | — | — | no | low | no | low (served from `0x200052a6` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5008 | PP_S2_W0 | pack voltage | V | 0.01 | 2 | no | high (Monitor Center Overview p.9 Battery Information "Total Voltage" of each battery; was medium: firmware trace + live capture ≈ IR 4 ×10; no HMI, manual or Modbus PDF) | no | low (served from `0x200052a8` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5009 | PP_S2_W1 | pack current (s16) | A | 0.1 (prob.) | 1 | no | low (0 live, idle) | no | low (served from `0x200052aa` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5010 | PP_S2_W2 | SOC (lo byte) / SOH (hi byte) | % | 1 | 0 | no | high (Monitor Center Overview p.9 Battery Information "SOC" and "SOH" of each battery; was medium: firmware trace + live capture = IR 5; no HMI, manual or Modbus PDF) | no | low (served from `0x200052ac` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5011 | PP_S2_W3 | cycle count (prob.) | count | 1 | 0 | no | high (Monitor Center Overview p.9 Battery Information "Cycle Count"; was medium: firmware trace + live capture max = IR 106; no HMI, manual or Modbus PDF) | no | low (served from `0x200052ae` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5012 | PP_S3_W0 | max cell temperature | °C | 0.1 | 1 | no | high (Monitor Center Overview p.9 Battery Information "Max. Temp" (worded there as the cell number); was medium: firmware trace + live capture max = IR 103; no HMI, manual or Modbus PDF) | no | low (served from `0x200052b0` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5013 | PP_S3_W1 | min cell temperature | °C | 0.1 | 1 | no | high (Monitor Center Overview p.9 Battery Information "Min. Temp" (worded there as the cell number); was medium: firmware trace + live capture min = IR 104; no HMI, manual or Modbus PDF) | no | low (served from `0x200052b2` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5014 | PP_S3_W2 | max cell voltage | V | 0.001 | 3 | no | high (Monitor Center Overview p.9 Battery Information "Max. Volt" (worded there as the cell number); was medium: firmware trace + live capture max = IR 101; no HMI, manual or Modbus PDF) | no | low (served from `0x200052b4` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5015 | PP_S3_W3 | min cell voltage | V | 0.001 | 3 | no | high (Monitor Center Overview p.9 Battery Information "Min. Volt" (worded there as the cell number); was medium: firmware trace + live capture min = IR 102; no HMI, manual or Modbus PDF) | no | low (served from `0x200052b6` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5016 | PP_S4_W0 | status/flags | — | 1 | 0 | no | low | no | low (served from `0x200052b8` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5017 | PP_S4_W1 | firmware/version | — | 1 | 0 | no | low | no | low (served from `0x200052ba` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5018 | PP_S4_W2 | version/protocol | — | 1 | 0 | no | low | no | low (served from `0x200052bc` (pack slot 0); no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |
| IR 5019-5026 | PP_S5/S6 | ASCII pack id (2 chars/reg, low byte first) | text | — | — | no | high (Monitor Center Overview p.9 Battery Information "Battery ID", the name of the battery; was medium: firmware trace + live capture: ASCII pack name; no HMI, manual or Modbus PDF) | no | low (served: ASCII bytes `0x200052be…cd`; no LCD field) | no | low (gated: IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set; the pack table was not followed; 6000XP manual silent) | firmware trace | no | no | no |

### Labels & descriptions

Every row is one pack's field (slot 0 shown; slots 1-3 repeat at +30). No Modbus PDF entry, HMI/LCD row
or model manual covers the bank, so the only vendor source is the Monitor Center Overview's per-battery
list (Monitor tab, *Battery Information*).

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 5008 PP_S2_W0 | Monitor Center Overview p.9 | `Total Voltage` | the battery's total voltage, one entry per battery |
| IR 5009 PP_S2_W1 | Monitor Center Overview p.9 | `Current` | the battery's charge/discharge current |
| IR 5010 PP_S2_W2 | Monitor Center Overview p.9 | `SOC`, `SOH` | the battery's state of charge and state of health |
| IR 5011 PP_S2_W3 | Monitor Center Overview p.9 | `Cycle Count` | how many full charge-discharge cycles the battery has done (under *Show all parameters*) |
| IR 5012 PP_S3_W0 | Monitor Center Overview p.9 | `Max. Temp` | worded as the number of the hottest cell |
| IR 5013 PP_S3_W1 | Monitor Center Overview p.9 | `Min. Temp` | worded as the number of the coolest cell |
| IR 5014 PP_S3_W2 | Monitor Center Overview p.9 | `Max. Volt` | worded as the number of the highest-voltage cell |
| IR 5015 PP_S3_W3 | Monitor Center Overview p.9 | `Min. Volt` | worded as the number of the lowest-voltage cell |
| IR 5019-5026 PP_S5/S6 | Monitor Center Overview p.9 | `Battery ID` | the battery's name |
| IR 5000-5007, 5016-5018 | all | — | silent (no document or screen names them) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 5000-5001 PP_S0_W0/W1 | Unknown pack words from CAN `0x400` bytes 0-3; zero in the live capture. | — (silent) |
| IR 5002 PP_S0_W2 | Pack status/flags word (CAN `0x400` bytes 4 and 7); bit meanings not traced. | — (silent) |
| IR 5003 PP_S0_W3 | Probably the pack's capacity in Ah (280 per pack, summing to IR 97); arithmetic match only. | — (silent) |
| IR 5004 PP_S1_W0 | The pack's charge-voltage reference, 0.1 V (equals IR 83 live). | — (silent) |
| IR 5005 PP_S1_W1 | Probably the pack's charge-current limit, 0.1 A (two packs sum to IR 81); arithmetic match only. | — (silent) |
| IR 5006 PP_S1_W2 | Probably the pack's discharge-current limit, 0.1 A (two packs sum to IR 82); arithmetic match only. | — (silent) |
| IR 5007 PP_S1_W3 | An unidentified limit (450 live; no aggregate register matches). | — (silent) |
| IR 5008 PP_S2_W0 | The pack's own voltage, 0.01 V (finer than the aggregate IR 4's 0.1 V). | adds: the 0.01 V scale |
| IR 5009 PP_S2_W1 | The pack's current, signed; 0.1 A is probable, but scale and sign were not exercised (0 at idle). | adds: signed field; its scale isn't traced |
| IR 5010 PP_S2_W2 | The pack's SOC in the low byte and SOH in the high byte, whole %. | adds: the byte packing |
| IR 5011 PP_S2_W3 | Probably the pack's cycle count (the larger pack value equals IR 106); what counts as one cycle is not traced. | agrees (meaning); its full-cycle definition isn't traced |
| IR 5012 PP_S3_W0 | The pack's highest cell temperature, 0.1 °C (its max across packs equals IR 103); sign not exercised. | corrects: it holds the temperature, not a cell number |
| IR 5013 PP_S3_W1 | The pack's lowest cell temperature, 0.1 °C (its min across packs equals IR 104); sign not exercised. | corrects: it holds the temperature, not a cell number |
| IR 5014 PP_S3_W2 | The pack's highest cell voltage, in mV (tracks IR 101). | corrects: it holds the voltage, not a cell number |
| IR 5015 PP_S3_W3 | The pack's lowest cell voltage, in mV (tracks IR 102). | corrects: it holds the voltage, not a cell number |
| IR 5016 PP_S4_W0 | Per-pack status/flags word (differs between packs); meaning not traced. | — (silent) |
| IR 5017 PP_S4_W1 | Probably the pack firmware version (`0x0101` live). | — (silent) |
| IR 5018 PP_S4_W2 | Probably a version/protocol word (`0x0203` live). | — (silent) |
| IR 5019-5026 PP_S5/S6 | The pack's name as ASCII, two characters per register, low byte first (e.g. `Battery_ID_01`); battery-sourced, not built into any image. IR 5026 is a tail byte, not always 0. | adds: the encoding |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI | 12000XP manual | firmware trace / live | rating |
|---|---|---|---|---|---|---|
| addressing | 5000 + 30·slot + field, 27 u16 per pack | silent | silent | silent | getter `sub_08020cc0`; live packs at 5000 and 5030, 5060+ zero, IR 96 = 2 | high for structure (static + harness + live agree), no document |
| PP_S1_W0 (5004) | unit / scale | — | — | — | live 560 / 560 = IR 83 560 (0.1 V, very high in [IR081_106](IR081_106-BMS.md)) | medium |
| PP_S2_W0 (5008) | unit / scale | — | — | — | live 5430 / 5429 vs IR 4 = 542 (0.1 V) → 0.01 V | medium |
| PP_S2_W1 (5009) | unit / sign | — | — | — | live 0 / 0 at idle; aggregate IR 98 also 0 — scale and sign not exercised | low |
| PP_S2_W2 (5010) | packing | — | — | — | live `0x6464` = 100 % / 100 %, IR 5 = 100 % SOC & SOH | medium |
| PP_S2_W3 (5011) | meaning | — | — | — | live 9 / 8; IR 106 = 9 = max of the two | medium |
| PP_S3_W0/W1 (5012/5013) | unit / scale | — | — | — | live 80 & 70 / 60 & 60; IR 103 = 80 = max, IR 104 = 60 = min (0.1 °C, very high on the aggregate) | medium (sign not exercised) |
| PP_S3_W2/W3 (5014/5015) | unit / scale | — | — | — | live 3402-3403 & 3376-3377 / 3399-3400 & 3379-3380; IR 101 / 102 track the max / min | medium |
| PP_S0_W3 (5003) | meaning | — | — | — | live 280 / 280; IR 97 = 560 Ah = sum; packs are a 280 Ah model | low (arithmetic only) |
| PP_S1_W1 / W2 (5005 / 5006) | meaning | — | — | — | live 200 / 200 and 2000 / 2000; IR 81 = 400, IR 82 = 4000 = sums | low (arithmetic only) |
| PP_S1_W3 (5007) | meaning | — | — | — | live 450 / 450; no aggregate match (IR 84 = 0) | low |
| PP_S5/S6 (5019-5026) | encoding | — | — | — | live LE byte pairs spelling the pack name, last char in 5025 (`'1'`/`'2'`); 5026 = 0 / `0x0100` | medium for "ASCII id"; low for 5026 |

### Trace evidence

- **Modbus end:** getter `sub_08020cc0` serves 5000-5126 from the per-pack array `0x2000691c` (stride `0x36`), gated by presence bitmask `0x2000a770` and page count `0x2000a8ae` ([`perpack_map.h`](../../../include/inv/perpack_map.h)). (`tools/ramxref.py` finds no literal reference to `0x2000691c`/`0x2000a770`; the array is reached through a computed base.)
- **Fill path:** CAN `0x4xx` → parser `sub_080205d4` (straight byte copy) — proven with synthetic frames in the harness (`test_per_pack_telemetry_reaches_modbus`).
- **HMI end:** none — no Data-menu table row sources this array, so no field can be HMI-traced.
- **Live:** steady-state capture, 73 polls of the 5000 window; values above are the modal ones.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 5000 5127`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

**Served, with the same layout as the 12000XP.** The func-04 handler (`sub_0801c5a8`) answers
IR 5000-5126 by re-running the IR serializer with start 5000. Anything from 500 to 4999, or above
5126, gets exception 3. (IR 186-245 echo HR 186-245 and IR 246-499 read 0; see
[IR 153-235](IR153_235-beyond-spec.md#18kpv).)
- **Layout:** the per-pack table starts at `0x20005298`, with a **0x36-byte stride**. Slots are at 5000 / 5030 / 5060 / 5090, with 27 registers used per slot and 5027-5029 empty. The first register of each slot is gated by `0x20009a9a`.
- **Fields:** they come from consecutive table words in the same order the 12000XP doc lists (pack voltage at slot +8 = `0x200052a8`, SOC/SOH bytes at +10, cell min/max at +12…+15, the ASCII id at +19…+26).
- **Ratings:** no LCD page shows the per-pack data (no shadow filler reads the table at `0x20005298`), and the 18kPV manual and the Modbus PDF do not cover it, so the rows stay *low*. The match with the 12000XP is structural, not an 18kPV source.

### Terminology / discrepancies

- **Corrected meanings this pass:** field 3 was "charge-current limit, prob."; its value (280) matches the pack capacity and sums to IR 97. Field 5 was "discharge-current limit, prob."; it sums to IR 81 (charge limit). Field 6 was an unnamed limit; it sums to IR 82 (discharge limit). These are arithmetic matches on two identical packs, so still "prob."
- Field 26 was described as "u8, hi 0"; pack 1 reads `0x0100` live, so the high byte is not always 0.
- Field 16 reads `0x0103` / `0x0202` on pack 0 (alternating) and 0 on pack 1 — per-pack status, meaning unknown.
- The structural names (`PP_S<subtype>_W<word>`) are ours; there is no vendor name for any field.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **IR 5008** `PP_S2_W0`, 12000XP: Monitor Center Overview p.9 Battery Information "Total Voltage" of each battery.
- **IR 5010** `PP_S2_W2`, 12000XP: Monitor Center Overview p.9 Battery Information "SOC" and "SOH" of each battery.
- **IR 5011** `PP_S2_W3`, 12000XP: Monitor Center Overview p.9 Battery Information "Cycle Count".
- **IR 5012** `PP_S3_W0`, 12000XP: Monitor Center Overview p.9 Battery Information "Max. Temp" (worded there as the cell number).
- **IR 5013** `PP_S3_W1`, 12000XP: Monitor Center Overview p.9 Battery Information "Min. Temp" (worded there as the cell number).
- **IR 5014** `PP_S3_W2`, 12000XP: Monitor Center Overview p.9 Battery Information "Max. Volt" (worded there as the cell number).
- **IR 5015** `PP_S3_W3`, 12000XP: Monitor Center Overview p.9 Battery Information "Min. Volt" (worded there as the cell number).
- **IR 5019-5026** `PP_S5/S6`, 12000XP: Monitor Center Overview p.9 Battery Information "Battery ID", the name of the battery.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 5000-5007, 5030-5037:** [`test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_per_pack_telemetry_reaches_modbus` (**factory image only** — these are dormant across the EG4 battery line, so there is no ours-side behaviour to hold to a shared contract).

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 5000-5001 | PP_S0_W0/W1 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5002 | PP_S0_W2 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5003 | PP_S0_W3 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5004 | PP_S1_W0 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5005 | PP_S1_W1 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5006 | PP_S1_W2 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5007 | PP_S1_W3 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5008 | PP_S2_W0 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5009 | PP_S2_W1 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5010 | PP_S2_W2 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5011 | PP_S2_W3 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5012 | PP_S3_W0 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5013 | PP_S3_W1 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5014 | PP_S3_W2 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5015 | PP_S3_W3 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5016 | PP_S4_W0 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5017 | PP_S4_W1 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5018 | PP_S4_W2 | gated pack reader `sub_0803a288` (not followed) | — | silent |
| IR 5019-5026 | PP_S5/S6 | gated pack reader `sub_0803a288` (not followed) | — | silent |
