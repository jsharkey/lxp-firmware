# Per-pack battery data

> **Dongle Modbus** (`IR` input registers, `HR` holding registers). [Index](../registers.md) · [by register](../generated/by-register.md) · [by field](../generated/by-field.md) · [method and rating scale](../provenance.md)

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

⚠️ **Different on some firmware** ([by firmware](../generated/by-firmware.md)): 18kPV IR 5000-5026, 5030-5056, 5060-5086, 5090-5116; 6000XP IR 5000-5026, 5030-5056, 5060-5086, 5090-5116; XR 60 IR 5026, 5056, 5086, 5116.

<!-- End of the generated part. -->

## Fields

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| IR 5000+30k | PP_S0_W0 | Pack: active protections | The battery pack's active protections, with the bits of its CAN frame 0x359. **12000XP:** Bits: 1 overvoltage, 2 undervoltage, 3 too hot, 4 too cold, 7 discharge current too high, 8 charge current too high, 11 battery fault. Older EG4 packs never report undervoltage or a fault here. **18kPV:** Bits: 1 overvoltage, 2 undervoltage, 3 too hot, 4 too cold, 7 discharge current too high, 8 charge current too high, 11 battery fault. Older EG4 packs never report undervoltage or a fault here. Only battery brands 1 and 6 fill the pack registers, and only with a battery that calls itself EG4-LL or HINAESS. With brand 0 they all read 0. **6000XP:** Bits: 1 overvoltage, 2 undervoltage, 3 too hot, 4 too cold, 7 discharge current too high, 8 charge current too high, 11 battery fault. Older EG4 packs never report undervoltage or a fault here. **XR 60:** Only battery brands 0, 1, 3 and 6 fill the pack registers, and only with a battery name that the App knows, such as EG4-LL. | firmware trace + battery firmware |
| IR 5001+30k | PP_S0_W1 | Pack: active alarms | The battery pack's active alarms, with the bits of its CAN frame 0x359. **12000XP:** Bits: 1 overvoltage, 3 hot, 4 cold, 7 discharge current high, 8 charge current high, 11 pack not answering (newer packs). Newer EG4 packs set bit 2 together with bit 1 on overvoltage, and no EG4 pack reports undervoltage. On older packs a voltage warning also sets bit 3. **18kPV:** Bits: 1 overvoltage, 3 hot, 4 cold, 7 discharge current high, 8 charge current high, 11 pack not answering (newer packs). Newer EG4 packs set bit 2 together with bit 1 on overvoltage, and no EG4 pack reports undervoltage. On older packs a voltage warning also sets bit 3. **6000XP:** Bits: 1 overvoltage, 3 hot, 4 cold, 7 discharge current high, 8 charge current high, 11 pack not answering (newer packs). Newer EG4 packs set bit 2 together with bit 1 on overvoltage, and no EG4 pack reports undervoltage. On older packs a voltage warning also sets bit 3. | firmware trace + battery firmware |
| IR 5002+30k | PP_S0_W2 | Pack: count and permits | How many packs the stack has, and whether this pack may be charged and discharged. Bits 0-7: Number of packs; Bit 14: Discharging allowed; Bit 15: Charging allowed. **12000XP:** Newer EG4 packs always send 0xC0 in the high byte and a communication state in the low byte, not a pack count. **18kPV:** Newer EG4 packs always send 0xC0 in the high byte and a communication state in the low byte, not a pack count. **6000XP:** Newer EG4 packs always send 0xC0 in the high byte and a communication state in the low byte, not a pack count. **XR 60:** Newer EG4 packs always send 0xC0 in the high byte and a communication state in the low byte, not a pack count. | firmware trace + battery firmware |
| IR 5003+30k | PP_S0_W3 | Pack: capacity | The battery pack's capacity. **12000XP:** Rarely, the first pack shows the whole bank's capacity for one reading. | firmware trace + battery firmware |
| IR 5004+30k | PP_S1_W0 | Pack: charge voltage | The voltage the battery pack asks to be charged to. Fixed per cell count. | firmware trace |
| IR 5005+30k | PP_S1_W1 | Pack: charge-current limit | The battery pack's charge-current limit. | firmware trace + battery firmware |
| IR 5006+30k | PP_S1_W2 | Pack: discharge-current limit | The battery pack's discharge-current limit. | firmware trace + battery firmware |
| IR 5007+30k | PP_S1_W3 | Pack: discharge cut-off voltage | The battery pack's discharge cut-off voltage. Fixed per cell count. | firmware trace + battery firmware |
| IR 5008+30k | PP_S2_W0 | Pack: voltage | The battery pack's own voltage, finer than Vbat (IR 4). 0 means the slot is empty. | firmware trace |
| IR 5009+30k | PP_S2_W1 | Pack: current | The battery pack's current. Positive is charging. | firmware trace + battery firmware |
| IR 5010+30k | PP_S2_W2 | Pack: state of charge and health | The battery pack's state of charge and state of health. Bits 0-7: State of charge; Bits 8-15: State of health. | firmware trace |
| IR 5011+30k | PP_S2_W3 | Pack: cycle count | The battery pack's cycle count. | firmware trace + battery firmware |
| IR 5012+30k | PP_S3_W0 | Pack: highest cell temperature | The battery pack's highest cell temperature, in steps of 1 °C. How it shows a negative value isn't tested. | firmware trace |
| IR 5013+30k | PP_S3_W1 | Pack: lowest cell temperature | The battery pack's lowest cell temperature, in steps of 1 °C. How it shows a negative value isn't tested. | firmware trace |
| IR 5014+30k | PP_S3_W2 | Pack: highest cell voltage | The battery pack's highest cell voltage. | firmware trace |
| IR 5015+30k | PP_S3_W3 | Pack: lowest cell voltage | The battery pack's lowest cell voltage. | firmware trace |
| IR 5016+30k | PP_S4_W0 | Pack: hottest and coldest sensor | Which temperature sensors read highest and lowest, counted from 1. Bits 0-7: Hottest sensor; Bits 8-15: Coldest sensor. | firmware trace + battery firmware |
| IR 5017+30k | PP_S4_W1 | Pack: highest and lowest cell | Which cells have the highest and lowest voltage, counted from 1. Bits 0-7: Highest cell; Bits 8-15: Lowest cell. | firmware trace + battery firmware |
| IR 5018+30k | PP_S4_W2 | Pack: firmware version | The battery's firmware version: 0x0203 is Z02T03. Bits 0-7: Number after T; Bits 8-15: Number after Z. | firmware trace + battery firmware |
| IR 5019-5026+30k | PP_S5/S6 | Pack: name | The battery pack's name in ASCII, two characters per register, the first in the low byte. Some batteries send their serial number, so treat it as private. The high byte of the last register isn't text: it is the pack number, from 0. **XR 60:** The high byte of the last register is the pack number, from 0. From App 0x08 it is the 16th character instead. | firmware trace |

<!-- End of the generated part. -->

Slot `k` = 0 … 3, one battery pack each ([paging](#paging) with more than 4).

## Behavior

- **One block of 30 registers per pack**, 27 used. The fields listed are for the pack at base 5000; the others are at
  **5030 / 5060 / 5090**: register = 5000 + 30 × slot + field.
- **A slot reads 0** when its pack isn't present. With more than 4 packs, the slots page through them on every model
  ([Paging](#paging)).
- **Each slot says which pack it holds:** the high byte of its last register (IR 5026 / 5056 / 5086 / 5116) is the pack
  number, from 0. The inverter writes it, not the battery. ⚠️ **Not on the XR 60 from App `0x08`** ✅: the 16th character of the
  name is there instead. Slot `k` still holds pack 4 × page + `k`, so with up to four packs the slot is the number
  (`tools/verlab/xp/xr_08.py pack`).
- **The meanings come from both ends:** a live 12000XP capture compared with aggregate registers, and the
  [battery firmware that builds the frames](#what-the-battery-sends). No panel and no Modbus PDF row names the fields; the Monitor
  Center names nine of them.
- **The 18kPV, 6000XP and XR 60 serve the same layout.**
- **For the aggregate battery** use [IR 5](battery.md) and [IR 81-106](bms.md), which work with any pack.
- **EG4 batteries fill it on request.** Every inverter image polls with an all-zero CAN frame `0x405`, and the master pack answers
  with seven `0x4xx` frames per pack ([details](#what-the-battery-sends)).
- **There are also holding registers at 5000** (XR 60, 18kPV, 12000XP), which are something else ([HR 5000-5017](#holding-registers-5000-5017)).

### Paging

| | 12000XP (`ceaa-07xx`) | 6000XP (`ccaa-xx12xx`) | 18kPV (`FAAB-1Bxx`) | XR 60 (`FCAA-07xx`) |
|---|---|---|---|---|
| what shows the next 4 packs | serving IR 5000 when the last per-pack register served was 5001-5126 | the same | any read that starts in 5000-5126 | as the 18kPV |
| repeated reads at 5008 | stay on the page | stay on the page | turn the page | turn the page |
| most packs ever visible | 28 (32 are stored; the page index wraps at 28) | 28 | 32 | 32 |
| blank pages in the lap | none | none | with some pack counts, e.g. 1 in 3 with 8 packs | as the 18kPV |
| a single pack | shown | shown | reads 0 | reads 0 |
| page position | one for the whole ARM: standard-Modbus and dongle-framed reads move the same one | the same | the same | one index; only the dongle framing was tried |

- **To follow every pack,** read all four slots in one request (5000-5119), file each by its pack number, and repeat. An empty
  slot reads pack number 0 too, so test the pack voltage first. Another reader, such as the Wi-Fi dongle, takes pages away from
  you, so vary the interval between reads.
- **All slots read 0 while the battery reports more packs (IR 96) than are sending `0x4xx`** (12000XP, emulated: 6 reported,
  3 sending). An empty bank doesn't prove there are no packs.
- **Evidence:** ✅ emulated on all four images by `python3 tools/perpack_probe.py`: synthetic CAN frames through each image's own
  parser, then reads through its own Modbus handlers, with 8, 28 and 32 packs. The frames carry 0 where the pack number goes,
  so it can only come from the firmware. That the dongle and RS485 *ports* share the position is inferred from the single RAM
  index; the probe varies the framing, not the port. ⚠️ No capture has more than two packs.
- **A single pack reading 0** on the 18kPV and XR 60 is from the emulator (two or more packs show); a real unit may differ.
- **Other versions (static only):** the pack-number store is the same in `FAAB-11xx`, `-1Exx`, `-20xx` and `-21xx`, and the wrap at
  28 is in `ccaa-xx15xx` and `ceaa-06xx`.

### What the battery sends

The frames come from the battery's own firmware. ✅ `python3 tools/perpack_fields.py` runs the builder of two EG4 images
(`IN280-Z03T13`, the pack model in the live capture, and `LL100-Z02T19`), passes its frames to each inverter image's own parser, and reads
the same words back over Modbus on all four models.

- **The request:** the inverter sends CAN id `0x405` with eight zero bytes. ✅ All four images contain that sender. 📖 The battery answers
  one all-zero `0x405` with one full set. The 12000XP and 6000XP send `0x307` instead for lithium brands 2 and 17 (HR 0 bits 10-14);
  the 18kPV and XR 60 send it every 600 passes of their battery task. ✅ So does the 12000XP with brand 1, once a minute: IR 5000-5026 stay 0 for the
  first minute, then hold what the battery's own firmware answers ([docs/86](../../../86-live-battery-firmware.md)).
- **The answer:** the master sends `0x400 | subtype << 5 | pack` for itself (pack 0) and each slave.
- 📖 A builder for the same seven ids is in all eight EG4 battery images we have: `AW280`, `IN280`, `LL100`, `SC100`, `LP100`, `WM314`, `LA100`, `EC100`.
- **Sign of the current** (IR 5009): 📖 the same internal register and ÷10 as the total the battery sends in `0x356` (IR 98), where positive is
  charging. Not checked on a battery under load.
- **Units** come from the battery's `0x351` builder, which reads the same internal registers with the same scaling for the two current limits,
  and from how the builder converts the others.

| register | what the battery puts there |
|---|---|
| IR 5004, 5007 | constants for the cell count: 56.0 / 45.0 V (16 cells), 53.5 / 42.5 V (15), 28.0 / 23.2 V (8), 14.0 / 10.0 V (4) |
| IR 5005, 5006 | its charge / discharge current limit in A × 10 |
| IR 5008, 5009 | voltage in 10 mV; current in 10 mA ÷ 10 |
| IR 5012, 5013 | whole °C × 10, so they move in steps of 1 °C |
| IR 5019-5026 | 16 characters. `IN280-Z03T13` sends its stored serial number when that starts with 25 to 39, otherwise `Battery_ID_` and the pack number from 01. The inverter keeps 15 characters |

`WM314`, and the same family by layout, differs a little: IR 5002's low byte is a communication state, not a pack count.

#### Protection and alarm bits

IR 5000 (protection) and IR 5001 (alarm) use the bit order of CAN `0x359`. Which battery conditions reach them was read from the bit masks:

| bit | meaning | sent by the two images run |
|---|---|---|
| 1 | over-voltage | yes |
| 2 | under-voltage | no, although other EG4 images send it |
| 3 | over-temperature | yes |
| 4 | under-temperature | yes |
| 7 | discharge over-current | protection yes; alarm on `LL100` only |
| 8 | charge over-current | protection yes; alarm on `LL100` only |
| 11 | system error | `WM314` family only |

❓ The meanings are those of the common low-voltage battery protocol for `0x359`; the masks fit them.

### Holding registers 5000-5017

**These are not the input registers above.** Function 03 at 5000 reads a separate block on the XR 60 and 18kPV. The 6000XP answers
zeros there. The 12000XP reads zeros without packs, but accepts writes.

| register | XR 60 |
|---|---|
| HR 5000-5015 | one percentage per pack, two packs per register, low byte first: HR 5000 = packs 0 and 1, HR 5015 = packs 30 and 31. Each byte accepts 0-100, or 255 for not set (the default) |
| HR 5016, 5017 | two 16-bit words; any value except 0 is accepted |

- ✅ Reads, limits and byte positions were run on the XR 60 (`tools/xr60_trace.py sochold`).
- 📖 A write is passed on to the batteries: HR 5000-5015 in CAN `0x501`-`0x504` (eight packs each), HR 5016/5017 in `0x505`.
- 📖 The XR 60 also copies each pack's SOC into this block, so the percentages are probably SOC values (❓), such as a calibration
  target. No EG4 battery image we have reads these frames.
- 📖 18kPV: the function-03 handler has the same block and the image has the `0x501`/`0x502` senders. It wasn't run.
- ✅ **12000XP App `0x07`** (corrected 2026-12: this said it had no such block): a write is accepted with the same limits and goes out in the same CAN frames, for
  battery brands 0, 1, 6 and 19 (brand 0 emulated, the others static). Reading gives the packs' SOC, not what was written (static). Evidence:
  [`test_board_facts.py`](../../../../tests/test_board_facts.py), `test_hr_5000_writes_go_to_the_batteries`.
- ⚠️ **Don't write them.** What a battery does with them isn't known.

## 12000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 5000+30k | PP_S0_W0 | bits | 1 | 0 | no | medium | no |
| IR 5001+30k | PP_S0_W1 | bits | 1 | 0 | no | medium | no |
| IR 5002+30k | PP_S0_W2 | bits | 1 | 0 | no | medium | no |
| IR 5003+30k | PP_S0_W3 | Ah | 1 | 0 | no | high | no |
| IR 5004+30k | PP_S1_W0 | V | 0.1 | 1 | no | medium | no |
| IR 5005+30k | PP_S1_W1 | A | 0.1 | 1 | no | medium | no |
| IR 5006+30k | PP_S1_W2 | A | 0.1 | 1 | no | medium | no |
| IR 5007+30k | PP_S1_W3 | V | 0.1 | 1 | no | medium | no |
| IR 5008+30k | PP_S2_W0 | V | 0.01 | 2 | no | high | no |
| IR 5009+30k | PP_S2_W1 | A | 0.1 (signed) | 1 | no | high | no |
| IR 5010+30k | PP_S2_W2 | % | 1 | 0 | no | high | no |
| IR 5011+30k | PP_S2_W3 | count | 1 | 0 | no | high | no |
| IR 5012+30k | PP_S3_W0 | °C | 0.1 | 1 | no | high | no |
| IR 5013+30k | PP_S3_W1 | °C | 0.1 | 1 | no | high | no |
| IR 5014+30k | PP_S3_W2 | V | 0.001 | 3 | no | high | no |
| IR 5015+30k | PP_S3_W3 | V | 0.001 | 3 | no | high | no |
| IR 5016+30k | PP_S4_W0 | — | 1 | 0 | no | high | no |
| IR 5017+30k | PP_S4_W1 | — | 1 | 0 | no | high | no |
| IR 5018+30k | PP_S4_W2 | — | 1 | 0 | no | high | no |
| IR 5019-5026+30k | PP_S5/S6 | ASCII | — | — | no | high | no |

<!-- End of the generated part. -->

> Firmware: `ceaa-07xx`.

The factory firmware **serves** this bank, and a production-12000XP capture (same `ceaa`/V2.06 family) shows the dongle
**polling and uploading it every cycle** alongside IR 0-380. Two records are **populated** (bases 5000/5030), named
`Battery_ID_01` / `Battery_ID_02`, with a valid Modbus CRC. The bank isn't in the EG4 18kPV-12LV Modbus PDF or in
`modbus_map.h`'s 0-152 map. It was recovered from the factory `ceaa-07xx` image: full analysis in
[`docs/34` §2b](../../../34-multi-battery-can.md), live capture in
[`docs/34` §2d](../../../34-multi-battery-can.md#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp).

### Addressing

```
input register = 5000 + 30*pack_slot + field      field = 0..26 (27 u16 per pack)
```

- **30 register slots per pack**, 27 used; four pack slots visible per poll at bases
  **5000 / 5030 / 5060 / 5090**.
- A page index cycles for **>4 packs** ([Paging](#paging)). The pack index is 5 bits, so 32 packs are stored, but only 28 are
  ever shown. A slot reads **0** when that pack is not present.
- Served by the getter `sub_08020cc0`, gated by a pack-present bitmask
  (`0x2000a770`) and page count (`0x2000a8ae`), from a per-pack array
  (`0x2000691c`, stride `0x36`). Machine-readable map:
  [`include/inv/perpack_map.h`](../../../../include/inv/perpack_map.h).
- Those addresses are the 05-series image's. In `ceaa-07xx`: getter `0x080232b4`, parser `0x08022bc8`, array `0x20009790`,
  page index `0x2000db29`, presence mask `0x2000d8a4`.

### Field layout (per pack) — structure and meaning both confirmed

Each field is a **little-endian u16, unscaled** (the parser `sub_080205d4` is a
straight byte copy). Fields are sourced from CAN frames
`id = 0x400 | (subtype<<5) | pack`. The **meaning** column is from the production
capture ([`docs/34` §2d](../../../34-multi-battery-can.md#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp));
**bold** meanings are cross-checked against a known-scale aggregate register in the
same capture, the rest come from the [battery firmware](#what-the-battery-sends) and fit the capture.

| field | reg (pack@5000) | CAN id (subtype) | source bytes | meaning (scale) |
|---|---|---|---|---|
| 0-1 | 5000-5001 | `0x400` (0) | b0:1, b2:3 | protection bits, alarm bits (zero in capture) |
| 2 | 5002 | `0x400` (0) | b4 (lo) ‖ b7 (hi) — split pair | pack count (lo) ‖ charge / discharge permits (hi) (`0xc002`) |
| 3 | 5003 | `0x400` (0) | b5:6 | pack capacity (Ah; 280 per pack, sum = IR97 560) |
| 4 | 5004 | `0x420` (1) | b0:1 | **charge-voltage ref (0.1 V, = IR83)** |
| 5 | 5005 | `0x420` (1) | b2:3 | charge-current limit (0.1 A; 200 per pack, sum = IR81 400) |
| 6 | 5006 | `0x420` (1) | b4:5 | discharge-current limit (0.1 A; 2000 per pack, sum = IR82 4000) |
| 7 | 5007 | `0x420` (1) | b6:7 | discharge cut-off voltage (0.1 V; 450 = 45.0 V) |
| 8 | 5008 | `0x440` (2) | b0:1 | **pack voltage (0.01 V; aggregate IR4=0.1 V)** |
| 9 | 5009 | `0x440` (2) | b2:3 | pack current (signed; 0.1 A; 0 live) |
| 10 | 5010 | `0x440` (2) | b4:5 | **SOC (lo) ‖ SOH (hi), % (= IR5)** |
| 11 | 5011 | `0x440` (2) | b6:7 | cycle count |
| 12 | 5012 | `0x460` (3) | b0:1 | **max cell temp (= IR103)** |
| 13 | 5013 | `0x460` (3) | b2:3 | **min cell temp (= IR104)** |
| 14 | 5014 | `0x460` (3) | b4:5 | **max cell voltage (mV, = IR101)** |
| 15 | 5015 | `0x460` (3) | b6:7 | **min cell voltage (mV, = IR102)** |
| 16 | 5016 | `0x480` (4) | b0:1 | number of the hottest (lo) ‖ coolest (hi) sensor |
| 17 | 5017 | `0x480` (4) | b2:3 | number of the highest (lo) ‖ lowest (hi) cell |
| 18 | 5018 | `0x480` (4) | b4:5 | battery firmware version (`0x0203` = Z02T03) |
| 19-25 | 5019-5025 | `0x4A0`/`0x4C0` (5,6) | b0:7 / b0:5 | **ASCII pack id** (`"Battery_ID_0N"`) |
| 26 | 5026 | `0x4C0` (6) | b6 (lo); hi = pack index from the CAN id | last ID character (lo) ‖ **pack number, from 0** (hi) |

The subtype/byte→field mapping is from the inverter's `0x4xx` parser. `perpack_map.h` keeps the **structural** names
(`PP_S<subtype>_W<word>`) as the stable index and carries the meanings in comments.

### Where the data comes from

CAN **`0x4xx`** → parser `sub_080205d4` → per-pack array `0x2000691c[pack]` +
presence bitmask `0x2000a770` / count `0x2000a8ae` → getter `sub_08020cc0` →
input registers 5000-5126 → dongle.

- **Proven:** the addressing, the dongle framing and the `0x4xx` → 5000 fill path (firmware + harness, with synthetic
  frames: `tests/test_arm_sim_factory_only.py::test_per_pack_telemetry_reaches_modbus`).
- **Also proven (emulated):** the live packs' battery image builds these frames ([what the battery sends](#what-the-battery-sends)). Nobody
  has watched the CAN bus of a real stack.

### Contrast with the live battery surface

| what | register(s) | live? |
|---|---|---|
| aggregate pack SOC/SOH, V/I/T, limits, faults, cell min/max | [IR 5](battery.md), [IR 81-106](bms.md) | ✔ yes, any pack (CAN `0x351/355/356/359`) |
| **per-pack** V/SOC/cell detail, one block per stacked pack | **IR 5000-5126** (this doc) | ✔ populated on a live 2-pack stack (§2d); needs CAN `0x4xx`, which EG4 batteries send when polled |

### Why these ratings

No document but the Monitor Center covers this bank. The Modbus PDF stops well short of IR 5000. Neither the 12000XP manual
nor the 18kPV manual has a per-pack screen or table (searched "pack", "Battery_ID", "cell voltage": only the 12000XP
Battery-tab aggregate rows, 12000XP manual p.49). No factory HMI Data-menu row sources the array (`tools/hmi_data_trace.py`
lists none), so no field is *traced* in the provenance.md sense.

- **high:** firmware trace + live capture + the `Battery` panel of the site's live-data page for this model.
- **medium:** firmware trace, and the live value matches a traced aggregate register or what the battery firmware builds. provenance.md has no signal for this
  case; the live match stands in for the Modbus PDF. It is not a real-unit *display* reading.
- **low:** the capture doesn't exercise the field, and the bit meanings are inferred.
- **Battery firmware** counts as evidence up to medium ([rule](../provenance.md#battery-firmware-owner-decision-2026-12)).

Addressing has no document either, but the static read, harness and live capture agree on it. Live values are pack 1 / pack 2.

| field | Monitor Center | basis |
|---|---|---|
| IR 5000-5001 | **medium:** battery firmware + our trace name the protection and alarm bits. They read 0 on the live stack ([docs/76](../../../76-raising-confidence.md)) |
| IR 5002 | — | **medium:** battery firmware + live `0xc002` = 2 packs, both permits; IR 96 = 2 |
| IR 5003 | **high:** the Monitor Center's battery page for this model + our trace. Live 280 / 280; IR 97 = 560 Ah is the sum ([docs/76](../../../76-raising-confidence.md)) |
| IR 5004 | — | **medium:** firmware trace + live 560 / 560 = IR 83 (0.1 V, very high in [bms](bms.md)) |
| IR 5005, 5006 | — | **medium:** battery firmware + live 200 / 200 and 2000 / 2000; IR 81 = 400 and IR 82 = 4000 are the sums |
| IR 5007 | — | **medium:** battery firmware sends 450 for a 16-cell pack; live 450 / 450. IR 84 = 0 there |
| IR 5008 | "Total Voltage" | **high:** live 5430 / 5429 against IR 4 = 542 (0.1 V), so 0.01 V |
| IR 5009 | "Current" | **high** (the `Battery` panel of the site's live-data page gives it in A; the battery firmware gives 0.1 A, signed). Live 0 / 0 at idle, so neither scale nor sign has been seen on a real unit |
| IR 5010 | "SOC" and "SOH" | **high:** live `0x6464` = 100 % / 100 %, as IR 5 |
| IR 5011 | "Cycle Count" | **high:** live 9 / 8; IR 106 = 9 is the larger |
| IR 5012, 5013 | "Max. Temp", "Min. Temp" (worded as the cell number) | **high:** live 80 & 70 / 60 & 60; IR 103 = 80 is the max and IR 104 = 60 the min (0.1 °C, very high on the aggregate). Sign not exercised |
| IR 5014, 5015 | "Max. Volt", "Min. Volt" (worded as the cell number) | **high:** live 3402-3403 & 3376-3377 / 3399-3400 & 3379-3380; IR 101 / 102 track the max / min |
| IR 5016-5018 | — | **high** (Monitor Center `Battery` panel of the site's live-data page: `Min/Max Temp / Cell n`, `Min/Max Volt / Cell n` and the pack's firmware version; battery firmware + live: 5016 = `0x0103` / `0x0202` / 0, 5017 = `0x0101`, 5018 = `0x0203`, all possible sensor, cell and version numbers) |
| IR 5019-5026 | "Battery ID", the name of the battery | **high** for the ASCII name: live byte pairs, low byte first, spell it, last character in 5025 (`'1'`/`'2'`). IR 5026's high byte is the pack number: written by the parser (emulated), and 0 / 1 on the live packs |

## 18kPV

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 5000+30k | PP_S0_W0 | bits | 1 | 0 | no | medium | no |
| IR 5001+30k | PP_S0_W1 | bits | 1 | 0 | no | medium | no |
| IR 5002+30k | PP_S0_W2 | bits | 1 | 0 | no | medium | no |
| IR 5003+30k | PP_S0_W3 | Ah | 1 | 0 | no | medium | no |
| IR 5004+30k | PP_S1_W0 | V | 0.1 | 1 | no | medium | no |
| IR 5005+30k | PP_S1_W1 | A | 0.1 | 1 | no | medium | no |
| IR 5006+30k | PP_S1_W2 | A | 0.1 | 1 | no | medium | no |
| IR 5007+30k | PP_S1_W3 | V | 0.1 | 1 | no | medium | no |
| IR 5008+30k | PP_S2_W0 | V | 0.01 | 2 | no | high | no |
| IR 5009+30k | PP_S2_W1 | A | 0.1 (signed) | 1 | no | high | no |
| IR 5010+30k | PP_S2_W2 | % | 1 | 0 | no | high | no |
| IR 5011+30k | PP_S2_W3 | count | 1 | 0 | no | high | no |
| IR 5012+30k | PP_S3_W0 | °C | 0.1 | 1 | no | high | no |
| IR 5013+30k | PP_S3_W1 | °C | 0.1 | 1 | no | high | no |
| IR 5014+30k | PP_S3_W2 | V | 0.001 | 3 | no | high | no |
| IR 5015+30k | PP_S3_W3 | V | 0.001 | 3 | no | high | no |
| IR 5016+30k | PP_S4_W0 | — | 1 | 0 | no | high | no |
| IR 5017+30k | PP_S4_W1 | — | 1 | 0 | no | high | no |
| IR 5018+30k | PP_S4_W2 | — | 1 | 0 | no | high | no |
| IR 5019-5026+30k | PP_S5/S6 | ASCII | — | — | no | high | no |

<!-- End of the generated part. -->

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 5000 5127` ([method](../provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

**Served, with the same layout as the 12000XP.** The func-04 handler (`sub_0801c5a8`) answers IR 5000-5126 by re-running the IR
serializer with start 5000. Anything from 500 to 4999, or above 5126, gets exception 3. (IR 186-245 echo HR 186-245 and
IR 246-499 read 0; see [IR 153-235](diagnostics.md#18kpv).)

### Where the data comes from (18kPV)

The per-pack table starts at `0x20005298`, with a **0x36-byte stride**. Slots are at 5000 / 5030 / 5060 / 5090, with 27 registers
used per slot and 5027-5029 empty. `0x20009a9a` is the page index ([Paging](#paging)). Slot 0 on the first page:

| reg | served from |
|---|---|
| IR 5000-5001 | `0x20005298` |
| IR 5002 | `0x2000529c` |
| IR 5003 | `0x2000529d` |
| IR 5004-5018 | one u16 each, `0x200052a0` + 2 × (reg − 5004), up to `0x200052bc` (so pack voltage, IR 5008, is `0x200052a8`) |
| IR 5019-5026 | ASCII bytes `0x200052be…cc`; the last byte, `0x200052cd`, is the pack number |

CAN `0x4xx` fills it, as on the 12000XP: the parser `sub_0802e564` takes the pack from the low 5 bits of the id and stores it as
the pack number (`0x0802eb72`, subtype 6). A new set is served once pack 0's subtype 6 comes round again.

The words come in the 12000XP's order: pack voltage at slot +8, SOC/SOH bytes at +10, cell min/max at +12…+15, the ASCII id at
+19…+26.

### Why these ratings (18kPV)

- **high** (IR 5008-5026): the battery panel of the site's live-data page for this model shows each of these per pack
  ([labels](#labels-by-source)), on top of the evidence below.
- **medium** (IR 5002-5007): the [battery firmware](#what-the-battery-sends) gives the meaning and unit, and its frames read back unchanged through
  the 18kPV's own parser and Modbus handler (✅ emulated) ([rule](../provenance.md#battery-firmware-owner-decision-2026-12)).
- **low** (IR 5000-5001): the bit meanings are inferred from the common battery protocol.
- **Not very high:** no LCD page shows the per-pack data (no shadow filler reads the table), and the 18kPV manual and the Modbus PDF don't cover it.

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 5000+30k | PP_S0_W0 | bits | 1 | 0 | no | medium | no |
| IR 5001+30k | PP_S0_W1 | bits | 1 | 0 | no | medium | no |
| IR 5002+30k | PP_S0_W2 | bits | 1 | 0 | no | medium | no |
| IR 5003+30k | PP_S0_W3 | Ah | 1 | 0 | no | high | no |
| IR 5004+30k | PP_S1_W0 | V | 0.1 | 1 | no | medium | no |
| IR 5005+30k | PP_S1_W1 | A | 0.1 | 1 | no | medium | no |
| IR 5006+30k | PP_S1_W2 | A | 0.1 | 1 | no | medium | no |
| IR 5007+30k | PP_S1_W3 | V | 0.1 | 1 | no | medium | no |
| IR 5008+30k | PP_S2_W0 | V | 0.01 | 2 | no | high | no |
| IR 5009+30k | PP_S2_W1 | A | 0.1 (signed) | 1 | no | high | no |
| IR 5010+30k | PP_S2_W2 | % | 1 | 0 | no | high | no |
| IR 5011+30k | PP_S2_W3 | count | 1 | 0 | no | high | no |
| IR 5012+30k | PP_S3_W0 | °C | 0.1 | 1 | no | high | no |
| IR 5013+30k | PP_S3_W1 | °C | 0.1 | 1 | no | high | no |
| IR 5014+30k | PP_S3_W2 | V | 0.001 | 3 | no | high | no |
| IR 5015+30k | PP_S3_W3 | V | 0.001 | 3 | no | high | no |
| IR 5016+30k | PP_S4_W0 | — | 1 | 0 | no | high | no |
| IR 5017+30k | PP_S4_W1 | — | 1 | 0 | no | high | no |
| IR 5018+30k | PP_S4_W2 | — | 1 | 0 | no | high | no |
| IR 5019-5026+30k | PP_S5/S6 | ASCII | — | — | no | high | no |

<!-- End of the generated part. -->

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](../provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).

IR 5000-5127 go to the pack reader `sub_0803a288`, which serves 0 until pack-table state (`0x20007308`, `0x2000730e`) is set. CAN
`0x4xx` frames fill the table as on the 12000XP (emulated for every word, [Paging](#paging)). The units above are the battery firmware's.

### Why these ratings (6000XP)

- **high** (IR 5008-5026): [rule A](../provenance.md#6000xp-lift-rules-owner-decision-2026-12), kind 2, from the 12000XP. The same battery frames, sent through each image's own CAN
  path, read back alike in both (`tools/perpack_fields.py`). No page was fetched for a 6000XP. The site's names are under [labels](#labels-by-source). This is on top of the evidence below.
- **medium** (IR 5002-5007): the [battery firmware](#what-the-battery-sends) gives the meaning and unit, and its frames read back unchanged through
  the 6000XP's own parser and Modbus handler (✅ emulated) ([rule](../provenance.md#battery-firmware-owner-decision-2026-12)).
- **low** (IR 5000-5001): the bit meanings are inferred from the common battery protocol.
- **Not very high:** the 6000XP manual is silent, and no row is shown on the emulated segment LCD (`tools/seg6k.py`).

## XR 60

<!-- Generated from data/ by tools/dongle_data.py. Edit the data, not this part. -->

| reg | field | unit | scale | decimals | traced | confidence | home |
|---|---|---|---|---|---|---|---|
| IR 5000+30k | PP_S0_W0 | — | — | — | no | low | no |
| IR 5001+30k | PP_S0_W1 | — | — | — | no | low | no |
| IR 5002+30k | PP_S0_W2 | — | — | — | no | low | no |
| IR 5003+30k | PP_S0_W3 | Ah | 1 | 0 | no | high | no |
| IR 5004+30k | PP_S1_W0 | V | 0.1 | 1 | no | medium | no |
| IR 5005+30k | PP_S1_W1 | A | 0.1 | 1 | no | medium | no |
| IR 5006+30k | PP_S1_W2 | — | — | — | no | low | no |
| IR 5007+30k | PP_S1_W3 | — | — | — | no | low | no |
| IR 5008+30k | PP_S2_W0 | V | 0.01 | 2 | no | high | no |
| IR 5009+30k | PP_S2_W1 | A | 0.1 (signed) | 1 | no | high | no |
| IR 5010+30k | PP_S2_W2 | % | 1 | 0 | no | high | no |
| IR 5011+30k | PP_S2_W3 | count | 1 | 0 | no | high | no |
| IR 5012+30k | PP_S3_W0 | °C | 0.1 | 1 | no | high | no |
| IR 5013+30k | PP_S3_W1 | °C | 0.1 | 1 | no | high | no |
| IR 5014+30k | PP_S3_W2 | V | 0.001 | 3 | no | high | no |
| IR 5015+30k | PP_S3_W3 | V | 0.001 | 3 | no | high | no |
| IR 5016+30k | PP_S4_W0 | — | 1 | 0 | no | high | no |
| IR 5017+30k | PP_S4_W1 | — | 1 | 0 | no | high | no |
| IR 5018+30k | PP_S4_W2 | — | 1 | 0 | no | high | no |
| IR 5019-5026+30k | PP_S5/S6 | ASCII | — | — | no | high | no |

<!-- End of the generated part. -->

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual, the EG4 Connect app and the Monitor Center; the XR 60 has no LCD, so nothing is traced, and the app or the Monitor Center can make a rating high ([method](../provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| IR 5000-5001 | the table at `0x20007ff4` |
| IR 5002 | the table at `0x20007ff4` |
| IR 5003 | the table at `0x20007ff4` |
| IR 5004 | the table at `0x20007ff4` |
| IR 5005 | the table at `0x20007ff4` |
| IR 5006 | the table at `0x20007ff4` |
| IR 5007 | the table at `0x20007ff4` |
| IR 5008 | the table at `0x20007ff4` |
| IR 5009 | the table at `0x20007ff4` |
| IR 5010 | the table at `0x20007ff4` |
| IR 5011 | the table at `0x20007ff4` |
| IR 5012 | the table at `0x20007ff4` |
| IR 5013 | the table at `0x20007ff4` |
| IR 5014 | the table at `0x20007ff4` |
| IR 5015 | the table at `0x20007ff4` |
| IR 5016 | the table at `0x20007ff4` |
| IR 5017 | the table at `0x20007ff4` |
| IR 5018 | the table at `0x20007ff4` |
| IR 5019-5026 | the table at `0x20007ff4` |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| IR 5008 to IR 5018 | **high:** Monitor Center (XR 60) has a battery panel for a real XR 60 ([demo unit](../provenance.md#a-model-with-no-screen-owner-decision-2026-12)): volts (0.01 V), amps (0.1 A), SOC, SOH, cycles, the highest and lowest cell voltage and temperature with their numbers, and the firmware version. They agree with the same battery's IR 98 and 101-106. The panel gives no register numbers: that these are the words it reads rests on the layout, which the site uses for every model, and on a battery's words reading back unchanged (✅ emulated) |
| IR 5003, IR 5019 | **high:** the Monitor Center shows them for a real unit, and our trace ties them to the register ([docs/76](../../../76-raising-confidence.md)) |
| IR 5004, IR 5005 | **medium:** run on the image; the site's data names the same two limits ([docs/76](../../../76-raising-confidence.md)) |
| IR 5000-5002, IR 5006-5007, IR 5020-5026 | **low:** the words an EG4-LL battery builds read back unchanged (✅ emulated), so the layout is the other models'. No XR 60 document names them, and battery firmware doesn't count here ([rule](../provenance.md#battery-firmware-owner-decision-2026-12)). The firmware itself uses the low byte of IR 5010 as a percentage (📖) |

## Evidence

### Labels by source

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
| IR 5009 PP_S2_W1 | Monitor Center live-data page, battery panel | `Current` | the pack's current, in A |
| IR 5016 PP_S4_W0 | same panel | `Min/Max Temp / Cell n` | the sensor number after each of the pack's two temperatures |
| IR 5017 PP_S4_W1 | same panel | `Min/Max Volt / Cell n` | the cell number after each of the pack's two voltages |
| IR 5018 PP_S4_W2 | same panel | firmware version | such as 2.04, a number either side of the dot |
| IR 5000-5007 | all | — | silent (no document or screen names them; the panel's `Full Cap` is for the whole bank) |

| field | our description vs the Monitor Center |
|---|---|
| IR 5008 PP_S2_W0 | adds: the 0.01 V scale |
| IR 5009 PP_S2_W1 | adds: signed field, 0.1 A from the battery firmware |
| IR 5010 PP_S2_W2 | adds: the byte packing |
| IR 5011 PP_S2_W3 | agrees (meaning); its full-cycle definition isn't traced |
| IR 5012 PP_S3_W0 | corrects: it holds the temperature, not a cell number |
| IR 5013 PP_S3_W1 | corrects: it holds the temperature, not a cell number |
| IR 5014 PP_S3_W2 | corrects: it holds the voltage, not a cell number |
| IR 5015 PP_S3_W3 | corrects: it holds the voltage, not a cell number |
| IR 5016, 5017 | corrects the Overview: its "cell number" wording belongs to these two registers |
| IR 5018 PP_S4_W2 | agrees |
| IR 5019-5026 PP_S5/S6 | adds: the encoding |

The Monitor Center is silent on: IR 5000-5001 PP_S0_W0/W1, IR 5002 PP_S0_W2, IR 5003 PP_S0_W3, IR 5004 PP_S1_W0, IR 5005 PP_S1_W1, IR 5006 PP_S1_W2, IR 5007 PP_S1_W3.

### Trace evidence (12000XP)

- **Modbus end:** getter `sub_08020cc0` serves 5000-5126 from the per-pack array `0x2000691c` (stride `0x36`), gated by presence bitmask `0x2000a770` and page count `0x2000a8ae` ([`perpack_map.h`](../../../../include/inv/perpack_map.h)). (`tools/ramxref.py` finds no literal reference to `0x2000691c`/`0x2000a770`; the array is reached through a computed base.)
- **Fill path:** CAN `0x4xx` → parser `sub_080205d4` (straight byte copy) — proven with synthetic frames in the harness (`test_per_pack_telemetry_reaches_modbus`).
- **HMI end:** none — no Data-menu table row sources this array, so no field can be HMI-traced.
- **Live:** steady-state capture, 73 polls of the 5000 window; the live values in the [ratings](#why-these-ratings) are the modal ones. Packs at 5000 and 5030, 5060+ zero, IR 96 = 2.

### What fills the bank on a live stack

On the inverter side the bank is fed **only by CAN `0x4xx`**, keyed to the id `0x400|sub<<5|pack`. In the harness, aggregate-only
traffic and the EG4-LL `0x3xx`/`0x37x` frames both leave it all-zero. The `0x311-0x321`/`0x370-0x381` extended frames an EG4-LL
also sends go to internal scalars via `sub_08021b68`, which the Modbus getters do not read.

The sender is the battery's request-driven builder at `0x7d34` in the `IN280-Z03T13` file, started by an all-zero `0x405`
([what the battery sends](#what-the-battery-sends)). Two live details fit it: the values, and `Battery_ID_01` / `Battery_ID_02`, which the builder
writes one character at a time, so a string search never finds it. **Not observed:** the CAN bus of a real stack.

### Names and terminology

- IR 5007 (450) is the battery's 45.0 V discharge cut-off, though IR 84 reads 0 on the same system.
- IR 5016 reads `0x0103` / `0x0202` on pack 0 (alternating): sensors 3 and 1, then 2 and 2. Pack 1 reads 0, which the builder should not
  send (its numbers start at 1), so that pack's value is unexplained.
- IR 5026's low byte is the string's last character. Its high byte is the pack number, which is why pack 1 reads `0x0100` live.
- The structural names (`PP_S<subtype>_W<word>`) are ours; there is no vendor name for any field.

### Conflicts

- **The source of `0x4xx`:** resolved in 2026-12. Earlier searches reported that no EG4 image sends it; they missed the builder.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../../AGENTS.md))._

- **IR 5002 and 5032 on the 6000XP (factory):** [`test_regressions_factory_only.py`](../../../../tests/test_regressions_factory_only.py) (`make test-regressions`) `test_battery_pack_permits_reach_modbus`: live batteries; App `0B` and `0C` lose the permits.
- **IR 5000-5007, 5030-5037:** [`test_arm_sim_factory_only.py`](../../../../tests/test_arm_sim_factory_only.py) `test_per_pack_telemetry_reaches_modbus` (**factory image only**: our firmware doesn't serve this bank).
- **IR 5000-5017, 5019-5026:** [`test_bms_link_factory_only.py`](../../../../tests/test_bms_link_factory_only.py) `test_pack_registers_after_a_poll`: a battery's own firmware answers the poll (**factory images only**).
- **IR 5002, 5009-5010, 5019-5026 and 5032, 5039-5040, 5049-5056:** [`test_bms_packs_factory_only.py`](../../../../tests/test_bms_packs_factory_only.py) `test_packs_reach_modbus`: two or more batteries' own firmware (**factory images only**).
- **HR 5005, 5016, 5017, 5018 (writes):** [`test_board_facts.py`](../../../../tests/test_board_facts.py) `test_hr_5000_writes_go_to_the_batteries` (**factory image only**).
- **IR 5008, 5026 of the other three slots:** no test. [`tools/perpack_probe.py`](../../../../tools/perpack_probe.py) checks the pack number and paging on all four factory images, and
  [`tools/perpack_fields.py`](../../../../tools/perpack_fields.py) every word, from a battery's own builder.

## History

- 2026-12, [battery firmware rule](../provenance.md#battery-firmware-owner-decision-2026-12): IR 5002-5026 on the 18kPV and 6000XP went from low to medium.
- 2026-12: the battery side was found, so nine 12000XP rows went from low to medium. IR 5016 and 5017 were "status" and "firmware version"; they are
  sensor and cell numbers. The bank was called dormant with EG4 batteries; it isn't.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): IR 5008, IR 5010, IR 5011, IR 5012, IR 5013, IR 5014, IR 5015, IR 5019-5026 on the 12000XP went from medium to high.
- Field 3 (IR 5003) was "charge-current limit, prob.", field 5 (IR 5005) "discharge-current limit, prob." and field 6 (IR 5006) an unnamed limit. Their values match IR 97, IR 81 and IR 82 instead.
- Field 26 (IR 5026) was described as "u8, hi 0", then as a string tail that isn't always 0. Its high byte is the pack number.
- "Up to 32 packs page through" was wrong for the 12000XP and 6000XP, which show 28.
- 2026-12, [Monitor Center rule](../provenance.md#monitor-center-documents-owner-decision-2026-12): IR 5008-5026 on the 18kPV and 6000XP, and IR 5009 and 5016-5018 on the 12000XP, went from medium to high.
