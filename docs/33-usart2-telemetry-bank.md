# The USART2 telemetry bank (`0x2000ce5c`) — format and dongle exposure

> **Bank base correction (verified, T02a).** An earlier revision of this doc put
> the bank at `0x20009e54`; that address has **zero** literal references in the
> image, while **`0x2000ce5c` has 22** and is the base the real parser writes and
> the register getter reads. Verified end to end against `reference/ceaa-07xx_vE_260214.bin`
> (= `ceaa-07xx_vE_260214`, md5 `fc5b44bd13f6…`): seeding `0x2000ce5c+off` serves
> all 15 contract fields correctly, and a wire frame fed through the real RX ISR
> lands there and reaches the dongle (`tests/test_arm_sim_factory_only.py` —
> `test_usart2_frame_reaches_modbus`). The **field offsets and gates below are
> correct as recovered**; only the base (and the §1 function addresses) are fixed
> here. All `+off` in this doc are relative to `0x2000ce5c`.

> **Dongle registers:** this bank→register map is the **provenance source** that the dongle per-register docs cite for input-register origins. Dongle-facing register docs: [`docs/wiring/ARM-UART5-dongle/`](wiring/ARM-UART5-dongle/registers.md).

> **Authoritative wiring:** the USART2↔safety-CPU link itself (pins, electrical,
> direction) is in [`docs/wiring/ARM-USART2-safety.md`](wiring/ARM-USART2-safety.md), which
> cites this doc for the bank field map. This doc is the authoritative **bank
> format + dongle-register** reference.

The ARM's richest single telemetry structure is the **USART2 bank at `0x2000ce5c`**.
It holds the operating mode, the grid/PV measurements, and the fault/warn status the
**safety CPU sends to the ARM over USART2** (docs/30). Per the DSP-side follow-up
(docs/29), the measured quantities are the **safety CPU's own independent samples** —
the DSP forwards it no grid/PV; the **only** DSP-originated field is the operating-mode
byte (`BANK+0`), which the DSP hands the safety CPU on SCI-C to relay. This note
documents (1) how
the bank is filled from the wire frame, (2) its field map, and (3) **which fields reach
the external Modbus dongle** as input/holding registers.

Everything here is from the factory ARM image `reference/ceaa-07xx_vE_260214.bin` (12000XP
`ceaa-07xx`, = `reference/ceaa-07xx_vE_260214.bin`, md5 `fc5b44bd13f6…`), and the receive chain below
was re-derived and **executed under the arm_sim emulator** (T02a): a frame fed on the wire
drives the real chain into the bank and out to the dongle. The read side is a sweep of the
register getters `sub_0803289c` (input) / `fn_ceaa` (holding), recording which bank offset
each reads.

> The function addresses in the chain below are the **verified** entry points in this image
> (reached from the USART2 vector forward). An earlier revision named `sub_080259d8` /
> `sub_08024d74` / `sub_080241a8` / `sub_08014bec` — those do not disassemble as this chain
> here and are superseded.

## 1. How the bank is filled

The USART2 peer sends an **EG4 "type-1", big-endian, CRC-16/MODBUS** frame (the DSP
family, docs/10). The receive pipeline (verified addresses, image base `0x08000000`):

```
USART2 RXNE IRQ (vector 54 = sub_0801bddc)      ← interrupt-driven, NOT DMA (T02/T05)
   → RX handler 0x0801bd34 drains DR (helper 0x080369fa) per byte
   → assembler sub_0801bb0e  builds the frame in RAM buffer 0x2000af60:
        frame[0]=0x49 (SOF), frame[1]=type, frame[3]=len (total = len+6),
        running index capped < 0x40; on completion sets event-group 2 bit 2
   → consumer/validator 0x08027560 (woken on that event):
        • CRC-16/MODBUS over frame[0:total-2] (sub_080160bc); the stored checksum
          is read MSB-first (0x8016288) — big-endian, the USART2 config (cfg bit6=0)
        • gate: frame[1] == 1 (type); CRC must match
        ↓ on a good frame
   → distributor sub_0802677a  writes the fixed header offsets:
        frame[+0d] → BANK+0x01   mode-2 byte (u8)            ] always
        frame[+0f] → BANK+0xc4   (BE u16)                    ] (every valid
        frame[+11] → BANK+0xca   (frame[+11]|frame[+12]<<8)  ]  frame)
        frame[+13] → BANK+0xe0   (u8)                        ]
        — and, GATED on a frame-trust counter (u16 at 0x2000da3e) ≥ 0x54:
        frame[+4]  → BANK+0x00   operating mode (u8)
        frame[+5]  → BANK+0xd0   FAULT status (BE u32, sub_080162a4)
        frame[+9]  → BANK+0xd4   WARN  status (BE u32)
        On a short count the counter increments and BANK+0/+0xd0/+0xd4 are ZEROED,
        so stale mode/faults don't persist until the link has settled.
        ↓ then
   → tag parser sub_08025ab8(0x14)  (bulk, from frame[+0x14]):
        frame[+0x14] = tag selector; the tag's record (a run of BE u16/u32/bytes
        from frame[+0x15…]) is copied into fixed bank offsets — see §1a.
```

All multi-byte reads are **big-endian**: `0x8016288` (u16 = `p[0]<<8|p[1]`),
`sub_080162a4` (u32 = `p[0]<<24|…|p[3]`); `0x8016296` is the LSB-first variant (used
when cfg bit6=1, not for USART2). This big-endian framing is the discriminator vs the
dongle's little-endian framing (docs/08/26).

> **Why mode/fault/warn are gated.** `0x2000da3e` is a frame-trust counter, not a frame
> length: the assembler caps a USART2 frame well under `0x54` bytes, so the counter — not
> any single frame — is what crosses `0x54`. It increments on each valid frame while the
> link is settling, zeroing mode/fault/warn; once it reaches `0x54` the distributor starts
> trusting and publishing the safety CPU's mode/fault/warn. The measurement/identity tag
> records (§1a) are published on every valid frame, ungated.

### 1a. Tag records (`frame[+0x14]` selector → bank)

The distributor's bulk tail `sub_08025ab8` parses exactly one tag record per frame. The
selector `frame[+0x14]` chooses the block; each field below is big-endian at the given
frame offset. (Recovered by walking `sub_08025ab8`; the SERVED ones are confirmed by
feeding a frame and reading the dongle — `test_usart2_frame_reaches_modbus`.)

| tag | frame off | w | → bank off | served as |
|---|---|---|---|---|
| 0 | +0x19 | u8 | +0x02 | HR 10 low (DSP FW ver) |
| 0 | +0x15…+0x18 | u8×4 | +0x03…+0x06 | peer identity |
| 0 | +0x20 | BE16 | +0x1e | IR 65 radiator temp 1 |
| 0 | +0x22 | BE16 | +0x1c | IR 66 radiator temp 2 |
| 0 | +0x24 | BE16 | +0xb6 | IR 14 grid voltage T |
| 1 | +0x15 | BE16 | +0x0a | IR 107 inverter batt V (bank 0.01 V, served ÷10) |
| 1 | +0x1b | BE16 | +0x0e | IR 38 BUS1 |
| 1 | +0x1d | BE16 | +0x10 | IR 39 BUS2 |
| 1 | +0x25 | BE16 | +0x12 | IR 120 half-BUS |
| 2 | +0x17 | BE16 | +0x20 | IR 12 grid R |
| 2 | +0x19 | BE16 | +0x5e | IR 15 grid freq |
| 2 | +0x1b | BE16 | +0x22 | IR 20 EPS R |
| 2 | +0x1d | BE16 | +0x60 | IR 23 EPS freq |
| 2 | +0x21 | BE16 | +0x24 | IR 18 inverter current |
| 2 | +0x23 | BE16 | +0x28 | IR 13 / IR 121 (generator V on the 12000XP; PDF "grid S") |
| 2 | +0x25 | BE16 | +0x62 | IR 122 generator freq |
| 3 | — | BE16/32 | +0x40…+0xa4 | energy/power raws (not direct IRs) |
| 4 | +0x15 | BE16 | +0x00 | (mode/aux) |
| 6, 8, … | +0x15… | BE16 triplets | (compared, not stored) | the peer's copy of ARM config groups, compared with the mirror `0x2000d34c`. The adopt path is gated on `0x2000d8d4`, which is always 0 on ceaa-07xx ([docs/52](52-parallel-operation.md) §5) |
| 7 | +0x15…+0x21, +0x25, +0x27 | u8 / BE16 | `0x2000d7c4` (20 B) | **battery image relayed from the parallel master**, the same layout as the battery block `0x2000d7b0`. Copied into it on a battery-shared paralleled unit ([docs/52](52-parallel-operation.md) §3) |
| 7 | +0x22 / +0x23 / +0x24 | u8 | +0xdc / +0xdd (b0-2), +0xdf (b3-7) / +0xde | **parallel role / phase, address / count** → IR 113 and HMI Data › Parallel ([IR113](wiring/ARM-UART5-dongle/IR113-ParallelInfo.md)); sets `0x2000da3c` bit 8 |

So the full measurement set is **streamed across successive frames**, one tag per frame;
each frame refreshes its block. The bank is a **parsed structure, not a raw frame copy** —
fields land at fixed bank offsets regardless of their frame position, so the bank offset
(not the frame offset) is the stable identifier used everywhere else.

The bank is a **parsed structure, not a raw frame copy** — fields land at fixed bank
offsets regardless of their position in the wire frame, so the bank offset (not the
frame offset) is the stable identifier used everywhere else.

## 2. Bank field map

Width/endianness are from the parser; "dongle register" is from the getter sweep
(the register the dongle can poll that returns this field). `s16` where the register
is signed.

### Mode / identity / status (header + tag-0)

| bank off | width | dongle reg | field |
|---|---|---|---|
| `+0x00` | u8 | IR 0 `STATE` *(via classifier)* | **operating mode** (frame `+4`) — the **one DSP-originated field** (`DAT_0001230E`, relayed by the safety CPU; docs/29); canonicalized into `IR_STATE` by `sub_0801b480` |
| `+0x01` | u8 | *(classifier input)* | secondary mode/status byte (frame `+0d`) |
| `+0x02` | u8 | **HR 10 low** | **Control-CPU (DSP) FW version** (docs/32) |
| `+0x03..+0x06`, `+0x08` | u8 | — | peer identity/version bytes — preserved across a comms reset by `sub_08022c40` |
| `+0xd0` | BE u32 | **IR 60/61 `FAULTCODE`** *(via `STATUS+0x88`)* | **fault bitfield** (frame `+5`). Copied verbatim except bits 0 (E000) & 17 (E017) which the ARM sets locally. **E027 (bit 27) is the frame's own bit.** |
| `+0xd4` | BE u32 | **IR 62/63 `WARNCODE`** *(via `STATUS+0x8c`)* | **warn bitfield** (frame `+9`): bits 10–31 (grid warns `W016/17/18`, …) from the frame; bits 0–9 (incl. `W008`) are ARM-computed locally |

> The two status words do not become registers directly: the classifier `sub_0801b480`
> merges each with the ARM-local fault/warn accumulator `0x2000a6c4(+4)` into
> `STATUS 0x2000a0d8 +0x88`/`+0x8c`, which the getter then serves as IR 60–63. See
> docs/30 for why this makes USART2's peer the safety CPU.

### Measurements exposed to the dongle (confirmed bank → input register)

All of these are the **safety CPU's own measurements** (docs/29): the DSP does not feed
grid/PV to the safety CPU, so the ARM publishes the sampler's numbers.

| bank off | width | dongle reg | quantity (unit) |
|---|---|---|---|
| `+0x0a` | BE u16 | IR 107 | inverter-side battery voltage — bank **0.01 V**, getter serves **÷10** as 0.1 V (`sdiv #10`; corrected 2026-12, [IR107](wiring/ARM-UART5-dongle/IR107-BatVoltSample_INV.md)) |
| `+0x0c` | BE u16 | IR 105 | served **÷10** in the `IR_BMS_FW_UPD_STATE` slot; meaning unknown, no writer found, 0 live — not the PDF's BMS-FW-update state ([IR081_106](wiring/ARM-UART5-dongle/IR081_106-BMS.md)) |
| `+0x0e` | BE u16 | IR 38 | BUS 1 voltage (0.1 V) |
| `+0x10` | BE u16 | IR 39 | BUS 2 voltage (0.1 V) |
| `+0x12` | BE u16 | IR 120 | half-BUS voltage (0.1 V) |
| `+0x1c` | BE u16 (s16) | IR 66 | radiator temperature 2 (°C) |
| `+0x1e` | BE u16 (s16) | IR 65 | radiator temperature 1 (°C) |
| `+0x20` | BE u16 | IR 12 | grid voltage R / L1 (0.1 V) |
| `+0x22` | BE u16 | IR 20 | EPS output voltage R / L1 (0.1 V) |
| `+0x24` | BE u16 | IR 18 | inverter current RMS (0.01 A) |
| `+0x28` | BE u16 | IR 13, IR 121 | **generator voltage** on the 12000XP (HMI Data › Grid `Vgen`), 0.1 V; IR 13's PDF name `VacS` does not apply. The grid L1-N/L2-N legs are `+0x2c/+0x2e` → IR 193/194 ([IR012_014](wiring/ARM-UART5-dongle/IR012_014-VacR_VacS_VacT.md)) |
| `+0x30` | BE u16 | IR 127 | EPS voltage L1-N (0.1 V) |
| `+0x32` | BE u16 | IR 128 | EPS voltage L2-N (0.1 V) |
| `+0x4c` | BE u16 | IR 1 | **PV1 voltage** (0.1 V) |
| `+0x4e` | BE u16 | IR 2 | **PV2 voltage** (0.1 V) |
| `+0x5e` | BE u16 | IR 15 | **grid frequency** (0.01 Hz) |
| `+0x60` | BE u16 | IR 23 | EPS output frequency (0.01 Hz) |
| `+0x62` | BE u16 | IR 122 | generator frequency (0.01 Hz) |
| `+0xaa` | BE u16 | IR 19 | power factor (0.001) |
| `+0xb6` | BE u16 | IR 14 | a **status/flags word**, not grid voltage T: the getter overwrites bit 10 with the ARM gen-charge-active flag; `sub_08035050` tests bit 11 ([IR012_014](wiring/ARM-UART5-dongle/IR012_014-VacR_VacS_VacT.md)) |
| `+0xb8` | BE u32 | IR 92/93 | *(32-bit; project map labels IR 90–94 BMS — see caveat)* |
| `+0xbc` | BE u32 | IR 90/91 | *(32-bit; see caveat)* |
| `+0xc4` | BE u16 | IR 94 | (frame `+0f`) |
| `+0xc8` | BE u16 | IR 6 | internal fault/DTC (combined with `STATUS+0x91`) |
| `+0xd8`,`+0xdb` | u8 | IR 21 | **not a voltage**: `(+0xd8 << 8) \| +0xdb` = the HMI Data › Other debug rows `Run_Trace` / `NextStatus` ([IR020_025](wiring/ARM-UART5-dongle/IR020_025-EPS-output.md); corrected 2026-12) |

### Parsed but not mapped to a register in this image

> **Correction (2026-12 provenance pass):** the sweep behind this list stopped at
> IR 159. Extending it shows many of these offsets **are** served, above the PDF's
> range: `+0x2c/+0x2e` → IR 193/194 (grid L1-N/L2-N), `+0x44/+0x46` → IR 195/196,
> and `+0x14, +0x16, +0x18, +0x26, +0x2a, +0x34…+0x3e, +0x40/+0x42, +0x50/+0x52,
> +0x56/+0x58, +0x64…+0xa8, +0xb0, +0xc0` in the extended block IR 521-598. See
> [IR153_235](wiring/ARM-UART5-dongle/IR153_235-beyond-spec.md) and
> [IR521_598](wiring/ARM-UART5-dongle/IR521_598-extended-block.md). The paragraph
> below is the original (IR 0-159) finding.

The bulk parser fills a dense measurement block whose offsets are **not read by any
register getter** in the 12000XP `ceaa` image (confirmed by the full sweep):
`+0x13`, `+0x14`, `+0x16`, `+0x18` (u32), `+0x26`, `+0x2a`, `+0x2c…+0x3e`,
`+0x40…+0x52`, `+0x64…+0xa8` (a run of BE u32 + u16), `+0xb0`, `+0xb4`, `+0xc0` (u32),
`+0xca`. The parser also writes an **extended region past `+0x100`** (e.g. `+0x258`,
`+0x25c/+0x25d`, into `0x2000a0ac+`). These are most likely (a) raw inputs to
ARM-computed/accumulated registers served from other structs (energy totals in
`0x20009954`, powers computed by `sub_0801a678`/`sub_0801b034`, docs/22), or (b)
superset/variant fields not surfaced on this 2-MPPT build. They are received telemetry
but do **not** reach the dongle verbatim.

## 3. What actually reaches the Modbus dongle

The external datalogger **"dongle" on UART5** polls the ARM as a Modbus master, reading
input registers (func `0x04`) and holding registers (`0x03`). The **same getters**
(`sub_0803289c` / `fn_ceaa`) serve the dongle, the HMI and the DSP-config path, so every
register in the map above is dongle-reachable. From the USART2 bank, the dongle sees:

- **Operating state** — IR 0 (classified from `BANK+0`).
- **PV** — PV1/PV2 voltage (IR 1/2). *(PV **power** IR 7/8 is ARM-computed from these,
  not a bank field; docs/22.)*
- **Grid** — voltage R/S/T (IR 12/13/14), frequency (IR 15), power factor (IR 19),
  inverter current (IR 18).
- **EPS / backup** — voltage R/S (IR 20/21), L1-N/L2-N (IR 127/128), frequency (IR 23).
- **BUS** — BUS1/BUS2 (IR 38/39), half-BUS (IR 120).
- **Generator** — voltage (IR 121), frequency (IR 122).
- **Temps** — radiator 1/2 (IR 65/66).
- **Faults/warnings** — IR 60/61 (fault, incl. E027) and IR 62/63 (warn, grid warns);
  internal-fault DTC IR 6.
- **Versions** — Control-CPU/DSP FW version in HR 10 low (`BANK+2`, docs/32).

Everything else the dongle reads — daily/total **energy** counters, battery pack data
(**BMS over CAN1**, docs/20), computed **powers**, settings in the holding space — comes
from **other** sources, not this bank. So the USART2 bank is specifically the **safety
CPU's instantaneous grid/PV-measurement + fault channel, plus the one DSP-originated
operating-mode byte**; the dongle re-exports its instantaneous electrical quantities and
the operating/fault state, while energy totals and battery data are merged in from
elsewhere.

## Caveats

- **Image-specific.** Offsets and the register mapping are the 12000XP `ceaa` factory
  getter. The `modbus_map.h` register *meanings* are the 18kPV superset; where the
  factory getter and the superset label disagree (notably **IR 90–94**, which the map
  calls BMS-status but the factory serves from `BANK+0xb8/0xbc`), the table marks it —
  worth a dedicated check before relying on those slots.
- **Not a frame dump.** The field map is bank offsets; exact wire-frame offsets exist
  only inside the tag sub-records (sequential within each tag) and aren't needed to use
  the bank.
- Two registers abort the emulated getter on unrelated paths (`pc 0x08032eda`,
  `0x08032524`); neither is a bank-fed register, so the map above is complete for the
  bank.
