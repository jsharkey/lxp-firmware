# Multi-battery telemetry on the single CAN link — and CAN firmware update

Does the one CAN cable to the "master" battery carry details for the *other*
stacked packs (per-pack ID, firmware rev, voltage, SOC/SOH, DC current, min/max
cell temp/voltage), and does it reach the dongle Modbus? And can the battery be
**flash-updated over CAN**?

> **Corrected 2026-12.** This note concludes that EG4 batteries send no CAN `0x4xx`, so that IR 5000-5126 is dormant with them. **That is
> wrong.** Every EG4 battery image we have contains a builder for those frames, and answers the inverter's `0x405` poll with them
> ([docs/60](60-xr60-dsp-and-per-pack.md#2-who-fills-ir-5000-5126)). Answer 2, §2b's "dormant" update, §2c's resolution and §2d's search are kept as history. The register
> layout, the framing and the live capture stand.

Short answers, from static RE of both ends plus harness probes:

1. **Yes — the master emits per-pack + extended-stack telemetry frames** over
   the single CAN bus (beyond the aggregate `0x351/0x355/0x356/0x359/…` we
   already flow). The frame *ranges* are confirmed in the battery image.
2. **Not on THIS pack — but the firmware does have an (unused) per-pack register
   bank.** Careful version: the ARM has an **undocumented per-pack register bank at
   input registers 5000–5126** (`sub_08020cc0` → per-pack array `0x2000691c`), fed by
   CAN **`0x4xx`** frames (`sub_080205d4`). It is real and serves per-pack values
   when `0x4xx` is injected. **But this EG4-LL pack emits no `0x4xx`** (it uses
   `0x3xx`), so that bank is **dormant here**, and this pack's extended per-battery
   frames (`0x311–0x321`, `0x370–0x381`) are parsed into **internal scalars that no
   Modbus getter reads**. So for this inverter+battery, **only the aggregate block
   (IR 81–106) reaches the dongle** — matching this note's first finding. (An earlier
   revision over-stated this as "per-pack IS surfaced"; the battery image corrects it
   — see **[§2b](#2b-the-per-pack-register-bank-ir-50005126--real-but-dormant-on-this-pack)**.
   The §2 sweeps were right; the inference that the 5000 bank carries *this pack's*
   data was not.)
3. **Firmware-update-over-CAN is plausible and the primitives are present** (the
   battery self-programs flash and can reset to its bootloader), but the CAN-IAP
   protocol itself lives in the bootloader partition, which is **not in the App
   blob we have**, so this is strong circumstantial — not byte-level — evidence.

Sources: battery App `reference/BATT_IN280-Z03T13.bin` (HC32F460, flat App @
`0x00020000`; proprietary, gitignored) via `tools/batt_canmap.py` + Thumb
disassembly; factory ARM `reference/ceaa-07xx_vE_260214.bin` via `tools/arm_sim.py` probes;
the dongle register surface in [`docs/wiring/ARM-UART5-dongle/`](wiring/ARM-UART5-dongle/registers.md)
and [`docs/33`](33-usart2-telemetry-bank.md); battery basics in
[`docs/20`](20-battery-bms-firmware.md).

## 1. The master emits per-pack + extended frames (battery side)

The battery's CAN TX descriptor table (`@0x00031a20`, 55 entries of
`{u32 id; u32 dlc; u8 data[8]}`) carries, besides the aggregate core set, two
extended ranges — exactly the SMA/Victron/Pylontech "CAN bus battery" family's
multi-pack + stack-detail frames:

| frames | role (protocol family) |
|---|---|
| `0x311`–`0x321` (17 IDs) | **per-pack** telemetry (one block per attached battery) |
| `0x370`–`0x381` (18 IDs) | **extended stack detail**: module counts, min/max **cell voltage** & **cell temperature**, installed capacity, SW/HW **version**, **serial** |
| `0x35e` | manufacturer name (`"EG4/LUX"` — in-band at `0x31afc`) |
| `0x35f` | **firmware / capacity** info (builder at `0x0002c92a`) |

So the user's wish-list — per-battery **ID**, **firmware rev**, total **voltage**,
**SOC/SOH**, **DC current**, **min/max cell temp/voltage** — maps onto
`0x311–0x321` (per-pack core) + `0x370–0x381` (cell/version/serial) + `0x35e/0x35f`
(identity/firmware). The ranges are confirmed; the exact per-frame byte layout is
assembled by the ~3,900-instruction table-driven builder `FUN_0002a0bc` and is
**not fully byte-mapped here** (the aggregate `0x351/0x355/0x356/0x359` layouts
are, in [`docs/20`](20-battery-bms-firmware.md) and `include/inv/bms_can_map.h`).
The battery also stacks internally over **RS485 with auto-addressing** (docs/20) —
that daisy-chain is how the master gathers the other packs before forwarding them
on CAN, which is the mechanism behind "one cable, many packs."

## 2. The inverter buffers them but exposes none on the dongle

Three independent checks on the `ceaa-07xx` ARM image all agree: the extended
frames are **received and buffered** but **not published to any Modbus register**.

- **Harness injection → no register moves.** Injecting all of `0x370–0x381` and
  `0x311–0x321` (and, with realistic values, the cell-detail frame `0x373` and
  capacity/module-count `0x379`/`0x372`) through `CanBattery`, then sweeping
  **every input register 0–239** over the dongle, changes **nothing** — whereas
  the aggregate frames populate IR 4/5/98/99/100/103/96 as documented
  ([`docs/20`](20-battery-bms-firmware.md)).
- **They land in a raw CAN buffer, not the register image.** The injected bytes
  *do* appear in RAM around `0x20008000`+ (e.g. a `0x373` frame at
  `0x2000_802b`), but at **byte-misaligned** offsets — a raw frame staging buffer,
  not the aligned u16 register image at `0x2000_d7xx` that the Modbus getters
  serve. So the parser ingests them; nothing copies them to a register.
- **The authoritative register surface has no per-pack slots.** The dongle's
  per-register docs ([`docs/wiring/ARM-UART5-dongle/`](wiring/ARM-UART5-dongle/registers.md)) and the
  USART2-bank→register sweep ([`docs/33`](33-usart2-telemetry-bank.md)) list a
  **single aggregate BMS block** (IR 81–106) and nothing per-battery; the input
  map tops out around IR 152.
- **The dongle end defines no per-pack registers — it is a transparent conduit.**
  Checked from the *dongle's own* firmware ([`docs/26`](26-dongle-firmware.md), the
  attached `E_V2_12` ESP32-C3 image): it carries **no inverter register map and no
  BMS-specific command** of its own. Its RS-485 layer is a generic byte pipe —
  `RS485Service` exposes `SendBytes(port, buf, len)` (+ `uart_wait_tx_done`) and a
  `UartRxTask`, shuttling **opaque** EG4-Modbus frames between its cloud/BLE side
  and the inverter; `RS485App.c` is mostly logging and queue plumbing, with **no
  on-device function-code / register dispatch**. So nothing on the dongle asks for
  — or could decode — a per-pack bank; it relays whatever (aggregate) registers
  the cloud polls and the ARM serves. (The extended `0x21/0x22/0x23` family that
  *is* a non-register path is the **DSP** bootloader/config protocol on USART3
  [`docs/05`](05-dsp-link.md)/[`docs/08`](08-arm-dsp-config-protocol.md), reached
  by the ARM as master — not something the UART5 dongle issues for BMS data.)

> **Corrected 2026-12: wrong.** EG4 battery images do send `0x4xx`, when the inverter polls with CAN `0x405`. See [docs/60](60-xr60-dsp-and-per-pack.md#2-who-fills-ir-5000-5126).

**Conclusion (final — see [§2b](#2b-the-per-pack-register-bank-ir-50005126--real-but-dormant-on-this-pack)).**
The per-battery data genuinely crosses the single CAN link and reaches the
inverter's RAM. The ARM *does* contain an **undocumented per-pack register bank
(input registers 5000–5126**, `sub_08020cc0` / array `0x2000691c`) — but it is fed
only by CAN **`0x4xx`** per-pack frames, which **this EG4-LL pack does not emit**
(it uses `0x3xx`). This pack's extended per-battery frames are parsed into internal
scalars that **no Modbus getter reads**. So on **this inverter+battery, only the
aggregate block (IR 81–106) reaches the dongle**; the per-battery extended detail is
received but **not surfaced** on any register. The 5000–5126 bank is a real feature
for a *different* battery protocol (CAN `0x4xx` per-pack) and would surface full
per-pack detail with such a pack — but sits dormant here. (An interim revision
mistakenly reported this pack's data as reaching 5000+; the battery image corrects
that.)
*(This also explains quirk Q1 in [`docs/31`](31-factory-quirks.md): with the real
max-cell-voltage frame `0x373` never wired to IR 101, the `0x355` high-res SOC
field bleeds into that slot.)*

> For **our** open firmware this is a design choice, not a contract to match:
> there is no factory oracle for per-pack registers, so a common harness test
> can't pin one. If we want per-pack visibility we'd *extend* beyond the factory
> (decode `0x311–0x321`/`0x370–0x381`, define our own register bank) — a
> deliberate superset, flagged as such.

## 2b. The per-pack register bank (IR 5000–5126) — real; `0x4xx`-fed; live on a real stack

> **See also [§2d](#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp):**
> a production-12000XP capture shows this bank **fully populated and uploaded every
> cycle**, which pins the field semantics this section leaves structural. The
> `0x4xx`-only fill path below is **re-confirmed in the harness** by §2d. What §2d
> does *not* settle: the live packs are the EG4-LL `0x3xx` units analysed here, whose
> bench image shows no `0x4xx` TX — so how the live stack produces the `0x4xx` the
> bank needs is an **open contradiction** (§2d, "What actually feeds it").

The §2 checks establish a true fact (the per-pack bytes are not in input registers
**0–239**) but the conclusion — "no register, documented or undocumented" — was
wrong: it assumed the served register space ends near IR 152. It does not. The
Modbus serializer `sub_0803373c` has a **third getter branch** for a high range:

```
reg < 5000  (0x1388)      -> sub_0803289c   (normal input getter, IR 0..~152)
5000 <= reg < 5127        -> sub_08020cc0   (per-pack getter)   <-- undocumented
reg >= 5127               -> sub_0803289c
```

**The per-pack getter `sub_08020cc0`** serves input registers **5000–5126** from a
per-pack telemetry array:

- base **`0x2000691c`**, **stride `0x36`** (54 bytes = 27 × u16) per pack;
- gated by a **pack-present bitmask `0x2000a770`** (bit *p* = pack *p* present) and
  a **pack-page count `0x2000a8ae`**;
- layout: **30 register slots per pack**, four pack-slots visible at a time at
  bases **5000 / 5030 / 5060 / 5090** (27 fields used of each 30), and a cycling
  page index (`0x2000a9c9`) that advances the window for **>4 packs**. So one
  dongle poll of 5000–5119 reads four packs; successive polls page through the
  rest.

**How the array is filled — `sub_080205d4`** is the per-pack CAN parser. Per-pack
frames arrive with CAN id **`0x400 | (subtype<<5) | pack_index`** (low 5 bits =
pack 0–31, bits 5–7 = subtype 0–7). For each frame it sets the pack's presence
bit (`0x2000a770`), updates the count (`0x2000a8ae`), and stores the subtype's
fields into `0x2000691c + 0x36*pack`. So the chain is:

```
CAN 0x400|sub<<5|pack  ->  sub_080205d4  ->  per-pack array 0x2000691c[pack]
                                          +  presence 0x2000a770 / count 0x2000a8ae
                                          ->  input regs 5000-5126 (sub_08020cc0)  ->  dongle
```

**Proof (harness).** Injecting per-pack frames through `CanBattery` and reading
5000+ over the dongle returns the injected per-pack values, for multiple packs,
and tracks changes — while IR 0–239 stays blank (the §2 observation). Locked in as
`test_per_pack_telemetry_reaches_modbus` (tests/test_arm_sim_factory_only.py):

```
inject id 0x400 pack0 sub0 = <0x1234,0xABCD,…>,  pack0 sub1 = <0x5678,…>,  pack1 sub0 = <0x9ABC,…>
read   IR 5000 = 0x1234   IR 5001 = 0xABCD   IR 5004 = 0x5678   IR 5030 = 0x9ABC
```

(reg 5000 = pack-0 subtype-0 bytes[0:2], 5001 = bytes[2:4], 5004 = subtype-1
bytes[0:2], 5030 = pack-1 subtype-0 bytes[0:2].)

### The full 27-field map (per pack)

Recovered byte-exact from the parser `sub_080205d4` (the per-subtype store
branches) + the getter `sub_08020cc0`, and verified in the harness. Each pack is
one **27 × u16** record (stride `0x36`); `sub_08014dc6` reads every field
**little-endian** and the parser applies **no scaling**. Register = `5000 +
30·pack_slot + field` (for the pack shown at base 5000). The named layout is
[`include/inv/perpack_map.h`](../include/inv/perpack_map.h) (`PP_S<sub>_W<word>`).

| field | reg (pack@5000) | CAN id | subtype | source bytes | note |
|---|---|---|---|---|---|
| 0  | 5000 | `0x400` | 0 | b0:1 | u16 LE |
| 1  | 5001 | `0x400` | 0 | b2:3 | u16 LE |
| 2  | 5002 | `0x400` | 0 | b4 (lo), b7 (hi) | **split pair** |
| 3  | 5003 | `0x400` | 0 | b5:6 | u16 LE |
| 4–7   | 5004–5007 | `0x420` | 1 | b0:1, b2:3, b4:5, b6:7 | u16 LE ×4 |
| 8–11  | 5008–5011 | `0x440` | 2 | b0:1, b2:3, b4:5, b6:7 | u16 LE ×4 |
| 12–15 | 5012–5015 | `0x460` | 3 | b0:1, b2:3, b4:5, b6:7 | u16 LE ×4 |
| 16–18 | 5016–5018 | `0x480` | 4 | b0:1, b2:3, b4:5 | u16 LE ×3 |
| 19–22 | 5019–5022 | `0x4A0` | 5 | b0:1, b2:3, b4:5, b6:7 | u16 LE ×4 |
| 23–25 | 5023–5025 | `0x4C0` | 6 | b0:1, b2:3, b4:5 | u16 LE ×3 |
| 26 | 5026 | `0x4C0` | 6 | b6 | lo byte; hi byte = pack number (corrected, see below) |

(The CAN id encodes `0x400 | subtype<<5 | pack`; subtype 7 writes none of these 27
fields. The pack index is 5 bits, so 32 packs are stored.)

> **Corrected 2026-12:** only the first **28** packs are ever shown, the high byte of IR 5026 is the
> **pack number**, and what turns the page differs by model. See
> [Paging](wiring/ARM-UART5-dongle/topics/battery-packs.md#paging).

### Field *semantics* are not yet pinned — and why

> **Field meanings now pinned by [§2d](#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp)'s
> live values** (cross-checked against known-scale aggregate registers): field 4 =
> charge-V ref, 8 = pack voltage (0.01 V), 9 = current, 10 = SOC‖SOH, 12/13 = max/min
> cell temp, 14/15 = max/min cell mV, 19–25 = ASCII pack ID. The *fill provenance* is
> a separate, still-open question (§2d) — the meanings hold regardless of it.

The register addressing, the field→byte provenance, and the full CAN→dongle path
above are **proven**. What each field physically *means* (which word is pack
voltage vs current vs SOC vs a cell min/max vs a version) is **not** determined
statically here, for a concrete reason: the parser is a straight little-endian byte copy with
**no scaling or naming**, so the meaning lives entirely in the battery's frame
definitions. Pinning them needs one of:

- the **battery image** (`BATT_IN280-Z03T13.bin`, HC32F460) decoded on the TX
  side — the ~3,900-instruction builder `FUN_0002a0bc` assembles these frames; it
  is proprietary/gitignored and was **not attached to the session** that mapped
  the ARM side, or
- a **live CAN capture** from a multi-pack stack (match known quantities by value).

An open question also remains on the **CAN id**: the ARM ingests per-pack on
**`0x4xx`** (`0x400|sub<<5|pack`), whereas §1's read of the battery TX table listed
per-pack frames at **`0x311–0x321`/`0x370–0x381`** (`0x3xx`) — and the battery's
own RX dispatcher treats `0x400` as an inbound *command* (§3). Whether this EG4-LL
pack actually emits the `0x4xx` telemetry the ARM parses (vs. a different/newer
pack or brand preset), or the `0x3xx` frames are remapped, is unresolved without
the battery image or a bus trace. So the 5000+ path is **present and provably
served**; that it is *fed* on this exact pack is the remaining unknown.

The most defensible semantic read (from the CAN-battery family + the aggregate
frames we do know, docs/20) is that the seven subtype frames carry the per-pack
analogs of the pack's V/I/SOC/SOH/temperature, min/max cell voltage & temperature,
charge/discharge limits, cycle count / capacity, and version/identity — but the
exact word-by-word assignment is deliberately left unlabeled rather than guessed.

**So the firmware *has* an undocumented per-pack register bank** (5000–5126, fed
by CAN `0x4xx` via `sub_080205d4` → array `0x2000691c` → `sub_08020cc0`), proven to
serve per-pack values when `0x4xx` frames are injected. Whether it is *fed* was the
open question — now resolved below.

> **Corrected 2026-12: wrong.** EG4 battery images do send `0x4xx`, when the inverter polls with CAN `0x405`. See [docs/60](60-xr60-dsp-and-per-pack.md#2-who-fills-ir-5000-5126).

### Update (battery image decoded): the 5000 bank is DORMANT *on a single bench EG4-LL unit* (but a live stack populates it — §2d, unexplained)

With the battery image (`BATT_IN280-Z03T13.bin`) decoded, a **single bench unit**
emits no `0x4xx`, so the bank is dormant there. **But a live 2-pack stack of these
same EG4-LL units populates it** (§2d) — a contradiction not resolved by the static
image (likely a master-mode per-pack emitter; §2d). The static-TX finding below is
correct *for one unit*; do not read it as "EG4-LL can never feed the bank":

- **This pack emits no `0x4xx`.** Its CAN TX frame-ID table (`@0x31a20`, 55 entries)
  carries only `0x3xx`/`0x35x` (aggregate `0x351/355/356/359`, extended
  `0x311–0x321`, `0x370–0x381`, ids `0x35a/b/c/e/f`); `0x400` appears only as an
  *inbound* command the battery receives (§3). So the `0x4xx` feed the 5000 bank
  needs **never arrives** from this battery → **the 5000–5126 bank is dormant here.**
- **This pack's extended per-battery frames are parsed, but to internal scalars —
  not to any served register.** The ARM handles `0x311–0x321` in a *different*
  function (`sub_08021b68`, not the `0x4xx` parser), storing each frame's fields to
  **fixed scalar RAM** (`0x2000a87e…0x2000a8a2`, `0x2000a9b2…`, big-endian), which
  the Modbus getters (`sub_0803289c` / `fn_ceaa`) **do not read**. That is exactly
  why §2's IR 0–239 sweep moved nothing — and it moves nothing on 5000+ either,
  because that bank is a *different* (`0x4xx`) path.

**Net, corrected:** for **this EG4-LL pack**, §2's original conclusion stands —
only the **aggregate** block (IR 81–106) reaches the dongle; the per-battery
extended detail (min/max cell V/T, per-pack V/SOC, version, serial) is received but
**not surfaced on any Modbus register**. The 5000–5126 per-pack bank is a **real
firmware feature for a *different* battery protocol** (one that streams per-pack
telemetry on CAN `0x4xx`); it would light up with such a pack, but sits unused
here. So "undocumented per-pack registers exist" is true of the **firmware**; "this
inverter+battery surface per-pack data to the dongle" is **false** for this pack.

> **Corrected 2026-12: wrong.** EG4 battery images do send `0x4xx`, when the inverter polls with CAN `0x405`. See [docs/60](60-xr60-dsp-and-per-pack.md#2-who-fills-ir-5000-5126).

**Checked three EG4 battery models — none emit `0x4xx`.** To rule out that the
`0x4xx` bank is for some *other* EG4 pack, three battery images were scanned:

| battery | model id | MCU / base | per-pack/extended CAN | `0x4xx` per-pack series? |
|---|---|---|---|---|
| `BATT_IN280-Z03T13` | EG4-LL | HC32F460 @`0x20000` | `0x311–0x321`, `0x370–0x381` | no |
| `BATT_AW280-Z02T30` | EG4-LL | HC32F460 @`0x20000` | `0x311–0x321`, `0x370–0x381` | no |
| `BATT_WM314-Z03T21` | EG4-314 | other MCU @`0x10000` | `0x311–0x329`, `0x370–0x379` | no |

All three build the standard aggregate (`0x351/355/356/359/35a/b/c/e/f`) plus the
`0x3xx` extended ranges; none build the `0x400|(subtype<<5)|pack` series the ARM's
5000-bank parser (`sub_080205d4`) consumes (WM314's only `0x4xx` immediates are a
stray `0x400`/`0x403`, which are plain code constants, not a CAN-id progression).
So across the EG4 battery line the 5000–5126 bank is **dormant**; the `0x4xx`
per-pack protocol belongs to a different (likely non-EG4 / other-preset) pack. The
EG4 packs' richer detail rides the `0x3xx` extended frames, and the inverter's
handling of those is decoded in
[`docs/20`](20-battery-bms-firmware.md#what-the-inverter-does-with-the-extended-frames):
`0x311–0x321` → internal scalars (unserved), and the cell/stack-detail
`0x370–0x381` (min/max cell V/T, capacity, version, serial) is **not parsed at
all** — received on the bus and dropped. Only the aggregate block (IR 81–106)
reaches the dongle.

> For **our** open firmware: the `0x4xx`→5000 register *path* has a firmware oracle
> (`test_per_pack_telemetry_reaches_modbus`, synthetic `0x4xx` frames), so the
> serving side can be matched if we choose to; but there is no point feeding it from
> this pack's `0x3xx` frames unless we deliberately build per-pack visibility as a
> superset. Not implemented.

### 2c. Does picking the right *protocol* light the bank? (resolving the open question)

Both ends **do** have a protocol selector — and that was the remaining "unresolved"
piece above. But neither selection routes the EG4 pack's data into the 5000 bank:

- **The two selectors (confirmed).** The **battery** picks one of **8
  inverter-brand presets** `P01-EG4 … P07-LUX … P08-SMA` (which inverter it talks
  to; strings `@0x31a00`+, [`docs/wiring/ARM-CAN1-BMS.md`](wiring/ARM-CAN1-BMS.md)). The
  **ARM** picks one of **24 battery-brand "Lithium Type" presets** (HMI menu 9;
  strings `@0x2e088`): `0 Standard, 1 HinaESS, 2 Pylon, 3 Enopte, 4 MSUN, 5 GSL1,
  6 Lux, 7 Aobo, 8 Dyness, 9 Stealth, 10 TeLongMei, 11 Merit, 12 BYD, 13 SHINWA,
  14 WeCo, 15 Murata, 16 BITek, 17 OKSolar, 18 GW, 19 Beta, 20 Revov, 21 BeebeeJ,
  22 Naxin, 23 Soltaro`. (`6 Lux` is the EG4/Luxpower native — there is no literal
  "EG4" entry, and **`Lux` is not the per-pack protocol**.)
- **The ARM `0x4xx` parser is *unconditional*, not Lithium-Type-gated.** The
  per-pack serving test injects `0x4xx` and fills IR 5000+ at the harness's
  **default (`0`/Standard)** config — no "pick Pylon first" step. So selecting a
  battery brand on the ARM does **not** gate whether per-pack `0x4xx` is parsed;
  any pack that sends `0x4xx` lights the bank regardless of the setting.
- **No EG4 battery preset emits `0x4xx`.** The EG4-LL TX descriptor table
  (`@0x31a20`, all 55 entries) is `0x3xx` across every preset branch; a raw-word
  scan of the image finds no `0x400|sub<<5|pack` id series, and the Pylontech-style
  `0x42xx` frames it *can* build are a **different** family (`& 0xf00 = 0x200`,
  docs/20), not the bank's `0x4xx`. So no battery-side preset makes an EG4 pack
  stream the per-pack frames either.

> **Corrected 2026-12: wrong.** EG4 battery images do send `0x4xx`, when the inverter polls with CAN `0x405`. See [docs/60](60-xr60-dsp-and-per-pack.md#2-who-fills-ir-5000-5126).

**Resolution.** Picking a protocol does **not** make the attached EG4 pack's
per-pack detail reach IR 5000-5126. The bank is a **Pylontech-family** feature
(`0x400`-base per-pack frames): a pack that *natively* speaks that protocol — with
the ARM on `Lithium Type = Pylon` or even the default — would populate it; the EG4
`0x3xx` pack cannot, on any setting. The EG4 pairing's richer per-pack data stays
on `0x3xx` → unserved internal scalars. *(So the specific guess "EG4/Lux is the
per-pack protocol" is not borne out; the general idea "a per-pack-protocol pack
lights the bank" is — just not with an EG4 pack.)*

**Complicated by capture.** [§2d](#2d-live-capture-the-5000-bank-is-populated-on-a-production-12000xp)
shows a production 12000XP with the bank **fully populated** (two records,
`Battery_ID_01/02`, full per-pack V/I/SOC/SOH/cell detail) — but the operator's packs
are the **EG4-LL `0x3xx`** units this section says *cannot* feed it. The inverter's
`0x4xx`-only fill is re-confirmed in the harness, so `0x4xx` must reach it on the live
stack; our bench EG4-LL image shows no such TX. So the "EG4 pack cannot light the
bank" conclusion holds for a **single bench unit**, but a real **stack** evidently
does — most likely via a master-mode per-pack emitter not in the static TX table
(§2d). Not yet observed on the bus.

## 2d. Live capture: the 5000 bank IS populated on a production 12000XP

*(…but the feed is not yet explained — see the correction below.)*

A **packet capture of a production 12000XP datalogger talking to the EG4 cloud**
shows the dongle polling input registers **5000–5126 every cycle** and uploading two
**fully populated** per-pack records. This is dynamic evidence (top of the
claims-discipline hierarchy) that the bank is **served, non-empty, and shipped
off-box** on a real system, and the register values let us **pin the field
semantics** §2b left unlabeled.

> **Correction (this section was over-claimed on first write).** The capture does
> **not** prove "these packs speak `0x4xx`" or that the ASCII id is "copied verbatim
> from CAN." The operator confirms the setup is the **07 ARM firmware + `BATT_IN280-Z03T13`
> (EG4-LL) packs** — the very packs §2b/§2c showed emit **only `0x3xx`**. A follow-up
> investigation (below) re-confirms, in the harness, that the inverter's 5000 bank is
> fed **only** by CAN `0x4xx` (aggregate-only and `0x3xx`/`0x37x` inputs leave it
> zero), and that the ASCII `Battery_ID` string is **not a code literal in any image**
> (inverter, battery, *or* the ESP32 dongle). So on our reference artifacts the
> populated bank is a genuine **contradiction**: the inverter served it (valid Modbus
> CRC, relayed by a dumb dongle), the only fill path is `0x4xx`, yet the bench battery
> image shows no `0x4xx` TX. **How the live stack produces `0x4xx` is unresolved** —
> see "What actually feeds it" below. The register addressing, the dongle framing, and
> the decoded field semantics stand; the *provenance* claim does not.

### Source and method

Two pcaps of a 12000XP's Wi-Fi dongle ↔ `us2.solarcloudsystem.com` (TCP `:4346`),
one at connect (`init`) and one steady-state (`normal`). No proprietary firmware is
involved; the capture is the *dongle's* cloud uplink. Dissected with a pure-stdlib
Python reader (no tshark/scapy in the container). The dongle serial (`DJ435…`),
inverter serial (`4373…`) and an embedded firmware tag **`ceaa` / `V2.06`** appear
in the stream — the **same `ceaa-07xx` family** as the factory oracle we decode
elsewhere, so these findings apply directly to the image under analysis. (Device
serials redacted here; they are not needed for the protocol.)

### Dongle → cloud framing (so this is reproducible)

The uplink is the Luxpower/EG4 datalogger protocol. Outer frame:

```
A1 1A | proto(u16 LE) | len(u16 LE) | addr(1) | tcp_func(1) | datalog_sn[10] | body[len-?]
```

The data push is **`tcp_func = 0xC2`, `proto = 0x0005`**. Its body is a Luxpower
*device* frame:

```
dlen(u16 LE) | addr(1) | dev_func(1) | inverter_sn[10] | reg_start(u16 LE) | nbytes(1) | payload[nbytes] | CRC16
    dev_func: 0x03 = ReadHold, 0x04 = ReadInput   (little-endian registers, CRC-16/MODBUS)
```

Every steady-state cycle the dongle ships **four `ReadInput` windows** — `reg_start`
= **0, 127, 254, and 5000** (each 127 registers / 254 bytes) — plus a one-shot
`ReadHold` 0–79 at connect. So **IR 5000–5126 is polled and uploaded on every normal
cycle**, exactly like IR 0–380. (`normal.pcap`: 295 `0xC2` frames, the `reg=5000`
window recurring once per cycle.)

### The 5000 window, decoded

Two packs are present, at bases **5000** and **5030** — a **live confirmation of the
statically-derived 30-register stride** (§2b). IR 5060+ read all-zero (only two
packs). `IR96 BatParallelNum = 2` in the aggregate block agrees: two packs → two
populated records.

Pack 0 is named **`Battery_ID_01`**, pack 1 **`Battery_ID_02`** — ASCII, in the
fields §2b sourced to the per-pack record's subtype-5/6 slots. **That string is not a
code literal in any image** — raw-byte-absent from the ARM image
(`ceaa-07xx_vE_260214.bin`), the EG4-LL battery image (`BATT_IN280-Z03T13.bin`), **and
the ESP32 dongle image** (`esp32_dongle`, ESP-IDF v4.4.5). So it is neither an ARM
`sprintf` template nor a dongle-synthesized label; it can only be **runtime data** —
most plausibly the BMS's stored/configured per-pack identity (a factory-default name
in the pack's NV), carried as telemetry. Where it enters the register bank is the
open question resolved — or not — below.

**Field semantics** (field = `reg − 5000` within a pack; values from pack 0 /
pack 1, cross-checked against known-scale aggregate registers from the *same*
capture):

| field | §2b name | pack0 / pack1 | meaning (cross-ref) | scale |
|---|---|---|---|---|
| 2  | PP_S0_W2 | `0xc002` / `0xc002` | status/flags (both packs equal) | bitfield |
| 3  | PP_S0_W3 | 280 / 280 | charge-current limit (prob.) | 0.1 A |
| 4  | PP_S1_W0 | 560 / 560 | **charge-voltage ref** = aggregate `IR83`=560 | 0.1 V |
| 5  | PP_S1_W1 | 200 / 200 | discharge-current limit (prob.) | 0.1 A |
| 7  | PP_S1_W3 | 450 / 450 | limit (prob.) | — |
| 8  | PP_S2_W0 | 5430 / 5429 | **pack voltage**; aggregate `IR4`=542 (54.2 V) brackets both | 0.01 V |
| 9  | PP_S2_W1 | 0 / 0 | **pack current** (signed, idle) | 0.1 A |
| 10 | PP_S2_W2 | `0x6464` / `0x6464` | **SOC (lo) ‖ SOH (hi)** = 100 % / 100 %; aggregate `IR5`=100 | % |
| 11 | PP_S2_W3 | 9 / 8 | cycle count (prob.; differs per pack) | count |
| 12 | PP_S3_W0 | 80 / 60 | **max cell temp** = aggregate `IR103`=80 (= max of packs) | raw (as IR103) |
| 13 | PP_S3_W1 | 70 / 60 | **min cell temp** = aggregate `IR104`=60 (= min of packs) | raw (as IR104) |
| 14 | PP_S3_W2 | 3403 / 3400 | **max cell voltage** = aggregate `IR101`=3402 (= max) | mV |
| 15 | PP_S3_W3 | 3376 / 3379 | **min cell voltage** = aggregate `IR102`=3376 (= min) | mV |
| 17 | PP_S4_W1 | `0x0101` / `0x0101` | firmware/version (both equal) | — |
| 18 | PP_S4_W2 | `0x0203` / `0x0203` | version/protocol (both equal) | — |
| 19–25 | PP_S5/S6 | `"Battery_ID_01"` / `"Battery_ID_02"` | **ASCII pack identifier** (from CAN) | string |

The eight bolded rows are **anchored to a known-scale aggregate register** in the
same capture (`IR4/5/83/101/102/103/104`), so their meaning and scale are confirmed,
not inferred. The aggregate max/min-cell and max/min-temp are exactly the
max/min across the two packs' per-pack fields — the inverter computes the aggregate
*from* the per-pack records. The rows marked "prob." are the remaining
limit/version words, consistent in magnitude with per-pack limits but not pinned to
a reference value.

### Liveness (not a cached snapshot)

Across the 20 distinct `reg=5000` payloads in `normal.pcap`, pack voltage and
max-cell-mV **fluctuate independently per pack** (pack 0 V 5428–5430, pack 1 V
5428–5430; max-cell 3402–3403) — the bank tracks live per-pack telemetry, it is not
a one-shot fill.

### What actually feeds it — ruling out the easy answers

With the operator's ground truth (07 ARM + EG4-LL `BATT_IN280-Z03T13` packs), the
populated bank is a puzzle. A three-way elimination, mostly dynamic:

1. **Not the dongle.** The uplink image is a generic ESP32-C3 ESP-IDF Modbus→cloud
   bridge: **zero battery/`Battery`/`Battery_ID` strings**, no per-pack semantics. And
   the reg-5000 window carries a **valid CRC-16/MODBUS** device frame (`init.pcap`
   reg 5000: rx `0x08d5` = calc) — a well-formed *inverter* Modbus response the dongle
   relays verbatim, not something it fabricates. So the **inverter served these bytes**.
2. **Not inverter synthesis from the aggregate.** In the harness against the factory
   `ceaa-07xx` image: inject **only** the aggregate (`0x351/355/356/359`) with
   `BatParallelNum = 2` → IR 5000+ reads **all-zero**. The inverter does not fan the
   aggregate out into per-pack slots.
3. **Not the EG4-LL's `0x3xx`/`0x37x` frames.** Inject the EG4-LL's extended
   `0x311–0x321` and `0x370–0x381` → IR 5000+ still **all-zero**. The bank is
   **id-keyed to `0x400|sub<<5|pack`**, so no `0x3xx` id can reach it regardless of
   content. Only injecting `0x4xx` lights it (control case passes). *(Experiment:
   `arm_sim` + `CanBattery.send()`, three stages, factory image.)*

So the inverter fills IR 5000+ **only from CAN `0x4xx`** — exactly as §2b concluded —
and it genuinely served a populated bank in the capture. The forced inference is that
**`0x4xx` per-pack frames reached the inverter on the live system.** Yet the bench
`BATT_IN280-Z03T13` image's **static** TX descriptor table is all `0x3xx` (§2b), and a
raw scan found no `0x4xx` id-arithmetic (inconclusive — a linear sweep desyncs over
this image). **This is the open contradiction.**

### Most likely resolution (hypothesis, not proven)

The static TX table enumerates fixed-id *broadcast* frames. A **per-pack emitter** —
a master pack relaying each stacked member as `0x400|sub<<5|pack` — would be a
**runtime loop**, not a table entry, and would send **nothing on a single bench unit
with no slaves**. That single mechanism explains everything: the master EG4-LL in a
real ≥2-pack stack emits `0x4xx` per member (each carrying that member's
V/I/SOC/SOH/cell-min-max and its NV `Battery_ID_NN`), the inverter's unconditional
`0x4xx` parser fills one 30-reg record per pack, and the dongle relays IR 5000+ to the
cloud. The alternative is a **firmware-version skew** (the deployed BMS/ARM differs
from our reference images). Distinguishing them needs **a CAN-bus capture from the
live stack**, or the deployed BMS image — neither is in hand. Until then:

- **Proven:** the bank is served, non-empty, per-pack, uploaded every cycle (valid
  CRC); its field semantics decode and cross-check against the aggregate; the fill is
  `0x4xx`-only on the inverter side; the ASCII id is in no code image (→ runtime/NV data).
- **Not proven:** that `BATT_IN280-Z03T13` emits `0x4xx`. The single-unit "dormant"
  finding (§2b) and the live "populated" finding are reconciled *only* by the
  unverified stack/master-mode emitter above.

So §2b's structural map and the field semantics here **stand**; the earlier headline
"live on a `0x4xx` pack — proven by capture" is **withdrawn** in favour of "populated
on a live 2-pack stack; the `0x4xx` source is inferred, not yet observed on the bus."

### Battery-side search for the master-mode `0x4xx` emitter — not found (narrows the resolution)

> **Corrected 2026-12: it is there.** The builder is at file offset `0x7d34` of `BATT_IN280-Z03T13`. It adds `0x400`, `0x420` … `0x4c0` to the pack
> number with `add.w`, which this search's patterns didn't cover ([docs/60](60-xr60-dsp-and-per-pack.md#2-who-fills-ir-5000-5126)).

The "runtime master-mode emitter" branch above predicts the EG4-LL battery, when it
is the stack master, builds per-member CAN ids `0x400|sub<<5|pack` in a loop. A
targeted search of the battery App images (recovered function map via
`tools/recurse.py --base 0x20000`, then per-function Thumb disassembly from each
boundary — reliable, unlike a linear sweep) finds **no such emitter** in any EG4
image:

- **No CAN-TX function constructs a `0x400`-based id.** Across all 550 functions the
  only `#0x400` immediates are (a) `cmp #0x400` in the RX dispatcher (`sub_0002314c`,
  the inbound `0x400` *command*, §3), (b) status-word bit-10 flag ops
  (`orr/and/bic #0x400`), and (c) CAN-peripheral register-config masks in the CAN
  init (`sub_00027548`: `mov.w #0x400` / `#0x4000` written to CAN control registers,
  not a frame id). None sits in a CAN-id build.
- **No `subtype<<5`.** The whole image has exactly **3 `lsl #5` sites, all inside
  byte-data misdecoded as code** (the giveaway cascade `lsls #1,#2,#4,#5,#8…`) — none
  feeds a CAN transmit.
- **No subtype-base table.** The 7 subtype bases `0x400,0x420,…,0x4C0` do not occur
  as a table, and the **subtype-5 base `0x4a0` is entirely absent** (0 occurrences,
  code or data) from both EG4-LL images — yet the live per-pack record *uses* subtype
  5 (the `Battery_ID` string lands in the sub-5/6 slots, §2b). An image that never
  contains `0x4a0` cannot emit that frame.
- **The EG4 per-pack data rides `0x3xx`, not `0x4xx`.** The battery's per-pack
  telemetry is the static `0x311–0x321` series (§1) — one id per pack slot, sent by
  the periodic table sender — which the bench ARM routes to **unserved scalars**
  (`sub_08021b68`), never to the 5000 bank (`sub_080205d4`, `0x4xx`-keyed, §2b/§2d).

**So the battery-master-mode-`0x4xx` branch is disfavoured** (no EG4 image we have can
produce those frames), which tips the balance to the other branch: **ARM-side
firmware skew** — a deployed `com`-MCU build that routes the EG4 `0x311–0x321`
per-pack frames into the 5000 bank, where our reference `ceaa-07xx_vE_260214` image
feeds 5000 only from `0x4xx`. (The pcap's embedded `ceaa / V2.06` tag need not match
our reference image's build.) Caveats that keep this short of proof: the battery
**bootloader** partition `0x0–0x20000` is not in our App images (a telemetry emitter
there is unlikely but unexcluded), and we still lack the *deployed* ARM/BMS build.
**The decisive next artifact is a live CAN-bus capture from the 2-pack stack** (which
ids actually carry the per-pack data — `0x3xx` or `0x4xx`) or the deployed `com`-MCU
image; either settles it outright.

## 3. Firmware update over CAN (extra credit)

The battery is a **two-stage** design: a bootloader occupies `0x0`–`0x20000`
with the App above it (docs/20), and the Keil build links the HC32 **EFM
embedded-flash** driver (`hc32_ll_efm.c`). Evidence the running App has the
field-update primitives:

- **Self-programs flash.** `EFM 0x40010400` is referenced at `0x20ed4`,
  `0x252e4`, `0x2536c`; the write path issues the EFM **unlock-key sequence**
  (`0x77` → the `FAPRT` protect register, twice) before programming — real
  erase/program, not a status read.
- **Can reset to the bootloader.** `SCB->AIRCR` (`0xE000ED0C`) is referenced at
  `0x272bc`/`0x31554`; the reset site is the textbook `NVIC_SystemReset` (write
  AIRCR, `DSB`, spin) — the mechanism a "enter update mode" command uses.
- **Has an inverter→battery command channel.** The RX dispatcher `FUN_0002314c`
  decodes `0x301` (config, 8-byte copy) and `0x400` (command) off CAN — the path
  by which an update/enter-bootloader request would arrive.

What's **not** provable from this blob: the actual "receive firmware chunks over
CAN and write them" loop. That is the **bootloader's** job (standard for these
BMS — the App jumps to the bootloader, which runs the CAN IAP), and the
bootloader partition (`0x0`–`0x20000`) is **not** in the App image we have. So:
field-update over CAN is well-supported by the design (two-stage + EFM
self-programming + reset + CAN command channel), but byte-level proof of the CAN
flashing protocol needs the bootloader dump.

## Reproduce

```bash
python3 tools/batt_canmap.py reference/BATT_IN280-Z03T13.bin --builders   # TX frame table
# ARM-side: inject extended frames, sweep registers (see the probe in this note's history)
```

For §2d, dissect a dongle↔cloud pcap with [`tools/lxp_pcap.py`](../tools/lxp_pcap.py)
(pure stdlib — Ethernet/VLAN→IPv4→TCP reassembly, then the `A1 1A … 0xC2/0x0005`
outer frame → Luxpower device frame):

```bash
python3 tools/lxp_pcap.py <capture>.pcap                    # which register windows the dongle polls (CRC-checked)
python3 tools/lxp_pcap.py <capture>.pcap --reg 5000 --per-pack   # slice the IR 5000 bank, 30 regs/pack
```

It confirms the four `dev_func=0x04` windows (`reg_start` 0, 127, 254, 5000, each
127 regs) and that **every inner device frame passes CRC-16/MODBUS** — i.e. genuine
inverter responses the dongle relays verbatim. The pcaps are device captures (not
firmware) and stay out of the tree; serials are redacted in this doc.
