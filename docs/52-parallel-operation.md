# 52 — Parallel operation on the 12000XP: what the ARM sees, serves and changes

> Status: 🚧 **ARM side traced (static + dynamic), inter-inverter wire still open.**
> Image: `ceaa-07xx_vE_260214.bin` (12000XP, App @`0x08005000`, emulator base
> `0x08000000`). DSP image `CEAA-xx09_vE_260113` (pattern scan only).
> Reproduce: [`tools/parallel_probe.py`](../tools/parallel_probe.py) (`roles`, `limits`, `writes`).
> Authoritative registers updated in the same commit:
> [`IR113`](wiring/ARM-UART5-dongle/IR113-ParallelInfo.md),
> [`HR112`](wiring/ARM-UART5-dongle/HR112-SetSystemType.md),
> [`HR099_102`](wiring/ARM-UART5-dongle/HR099_102-leadacid-charge.md),
> [`HR176_180`](wiring/ARM-UART5-dongle/HR176_180-power-caps-fans-FunctionEn2.md),
> [`IR081_106`](wiring/ARM-UART5-dongle/IR081_106-BMS.md),
> [`IR004`](wiring/ARM-UART5-dongle/IR004-Vbat.md), the
> [HR→push matrix](wiring/ARM-USART3-DSP/hr-push-matrix.md) and
> [`docs/33`](33-usart2-telemetry-bank.md) §1a.

The question: when two (up to 16) 12000XPs run in parallel, how do they talk, does
a slave stop serving or start ignoring its dongle Modbus registers, and does the
master add up its slaves' values?

## Short answer

1. **The ARM is not on the parallel bus.** Its CAN1 is the battery BMS only
   ([`ARM-CAN1`](wiring/ARM-CAN1-BMS.md)), and its USART2 is receive-only. The ARM
   *learns* its parallel role, phase, unit count and parallel address from one
   record (tag 7) of the USART2 frame, and *sends* nothing parallel-specific
   except its normal config push to the DSP.
2. **A slave keeps serving and accepting dongle Modbus normally.** The IR getter
   `sub_0801deec`, the HR getter `sub_0801d48c` and the HR writer `sub_0801f596`
   never read the role byte. Only IR 113 reports it. Dynamic: with the role byte
   already at 2, writes of new values to HR 21, 64, 66, 101, 102, 105, 176 and 177 were all
   stored and read back, and the input registers kept being served
   (`parallel_probe.py writes`).
3. **The master does not add up slave values on the ARM.** No ARM code holds
   per-unit records or sums across units. The only cross-unit data the ARM
   receives is a single 20-byte battery image plus the four parallel bytes.
4. **What does change when paralleled:**
   - **Battery data comes from the master.** A battery-shared unit with no BMS
     link of its own (in lead-acid mode: any non-master) copies the relayed
     battery image into its working block. Its IR 4, IR 5 and IR 81-97 then show
     the master's battery (§3).
   - **Limits widen to system totals.** HR 101/102 go up to 3520 A, HR 176 up to
     999.0 kW and HR 177 up to 65534 W (§4).
   - **Writing HR 112 has side effects.** It forces HR 110 bit 3 (battery shared),
     HR 113, HR 176 and HR 177 (§4).

## 1. Topology: where the parallel wire is (and isn't)

| link | carries parallel data? | evidence |
|---|---|---|
| ARM CAN1 (PB8/PB9) | **no**, BMS only | the parser `sub_0802a760` dispatches only on the `0x30x/0x35x/0x37x-0x38x/0x4xx` BMS IDs ([`docs/16`](16-arm-io-map.md) §CAN) |
| ARM USART2 (RX-only) | **yes, inbound**: role/phase/num/addr + relayed battery image (tag 7) | `sub_08025ab8` tag 7, below |
| ARM USART3 → DSP | **yes, outbound**: the ARM's battery block (config block 1), HR 177 (block 3 @0x19), the phase byte | `sub_08026830` |
| DSP CAN-A | **probably the parallel CAN** (inferred) | a word-pair scan of `CEAA-xx09_vE_260113.hex` for 22-bit immediates finds the F2837x CAN-A base `0x48000` behind the `0x8F00`/`0x8F40` load opcodes (read as `MOVL XAR4/XAR5,#imm22`) 4 times, and CAN-A IF1 `0x48100` once. CAN-B (`0x4A000`) never appears. A few more `0x48000` hits sit behind other opcode words and may be coincidence. Static pattern only, no handler traced |

The 12000XP manual describes the physical side: a grey parallel cable chained
unit to unit (loop optional for redundancy), CAN termination DIP switches on the
first and last unit, the battery comms cable on the master only, "all additional
inverters will communicate with the master inverter through the parallel
communication cable for all needed battery information" (12000XP manual v1.2.3
pp.34-35). The fault list has the matching relayed bits: E008 parallel CAN lost,
E009 no master, E010 multiple masters, E028/E029 sync lost
([`IR060_063`](wiring/ARM-UART5-dongle/IR060_063-FaultCode_WarningCode.md)). The ARM
copies those from the USART2 fault word. It does not detect them.

**Inferred chain** (structure-proven at the ARM ends, untraced in between):

```
master ARM --USART3 block 1 (battery block)--> master DSP --parallel CAN?--> slave DSP/safety CPU
slave ARM <--USART2 tag 7 (same battery block + role/phase/num/addr)-- slave safety CPU
```

The evidence for the chain is the field order. The ARM's config block 1 serializes
the battery working block `0x2000d7b0` as `+0, +0x13, +0x12, +4, +6, +0xc, +0xe, +2,
+1, …, +0x10` (`sub_08026830`, block 1, from `0x080269a6`). Tag 7 refills a block of
the same layout at `0x2000d7c4` in nearly the same order, with the four parallel
bytes slotted in before the last two fields. Where tag 7 has those bytes, block 1
sends five zero bytes. Which processor runs the parallel CAN,
and whether the safety CPU or the DSP inserts the role bytes, needs the DSP (and
ideally safety-CPU) code. Ghidra plus the C28x module was not available in this
session (the release download was refused), so that is left open.

## 2. Tag 7 — the parallel record (USART2)

Parser `sub_08025ab8`, selector `frame[+0x14] == 7`; all multi-byte fields are BE;
on completion it sets `0x2000da3c` bit 8 ("tag 7 seen").

| frame off | width | → RAM | meaning |
|---|---|---|---|
| `+0x15` | u8 | `0x2000d7c4+0` | battery SOC % |
| `+0x16` | u8 | `+0x13` | battery flags (bit 0 = comm-lost, as `fn_FreedWON` uses it) |
| `+0x17` | u8 | `+0x12` | battery status (IR 95 byte) |
| `+0x18` | BE16 | `+4` | charge-voltage ref (IR 83) |
| `+0x1a` | BE16 | `+6` | discharge cut-off V (IR 84) |
| `+0x1c` | BE16 | `+0xc` | max charge current (IR 81) |
| `+0x1e` | BE16 | `+0xe` | max discharge current (IR 82) |
| `+0x20` | BE16 | `+2` | battery voltage (IR 4; a slave read IR 4 = 4444 after tag 7 carried 4444) |
| `+0x22` | u8 | `BANK+0xdc` | **parallel role** (1 master, 2 slave) |
| `+0x23` | u8 | `BANK+0xdd` = bits 0-2, `BANK+0xdf` = bits 3-7 | **phase** (1-3 U/V/W) / **parallel address** |
| `+0x24` | u8 | `BANK+0xde` | **parallel count** |
| `+0x25` | BE16 | `+0x10` | capacity (IR 97) |
| `+0x27` | u8 | `+1` | SOH % |

(`BANK` = `0x2000ce5c`; block-field meanings follow the IR map in
[`IR081_106`](wiring/ARM-UART5-dongle/IR081_106-BMS.md).) **Dynamic:** feeding this
record through the real RX ISR (`Usart2SafetyWire`) lands every field as tabled
(`tools/parallel_probe.py roles`).

### Who reads the role byte `BANK+0xdc`

`tools/ramxref.py 0x2000cf38`. There are exactly five readers, and none is a Modbus
getter or writer:

| reader | what for |
|---|---|
| `sub_0801a448` | packs IR 113 |
| `sub_0800e50c` | HMI Data › Parallel page |
| `fn_FreedWON` `0x080359dc` | battery-source choice, lead-acid branch (§3) |
| `sub_08033c10` | lead-acid charge regulation: a slave whose tag-7 flag is set skips it (§3) |
| `sub_0801affc` | only when HR 18 = 6 (an undocumented test/diagnostic mode, [`IR006`](wiring/ARM-UART5-dongle/IR006-InternalFault.md)) |

## 3. Slave battery data comes from the master

`fn_FreedWON` builds the battery working block `0x2000d7b0`. That block is served
as IR 4 (Vbat, in lithium mode), IR 5 (SOC/SOH), IR 81-84 (limits, charge/cut-off V), IR 95 (status) and IR 97
(capacity). The "parallel type" byte `0x2000d186` (`0x2000d0e4+0xa2`) is set by
`sub_0801af20` from HR 112/113: 0 = not paralleled, 1 = single-phase, 3/4/5 =
three-phase U/V/W. Two branches use it:

- **Lithium** (HR 0 bits 8-9 = 2). If the unit's own CAN BMS link is live
  (`0x2000db3c`/`db43` bit 0), the block is built from its own BMS. Otherwise, if
  paralleled **and** battery-shared (HR 110 bit 3), the relayed image `0x2000d7c4`
  is copied in whole (`sub_08005130`, 20 bytes, `0x08035cbc`) and the comm-lost bit
  is cleared. This branch does **not** check the role, so a master without its own
  BMS link adopts the relayed image too.
- **Lead-acid** (bits 8-9 = 1). If paralleled, shared **and** role ≠ 1, the relayed
  image is copied in (`0x08035d46`). Otherwise the block is built from the local
  settings.

**Dynamic** (`parallel_probe.py roles`, tag 7 with SOC 77 / SOH 96, limits
2222/3333, CV 567, cut-off 1111, capacity 280):

| case | IR 5 | IR 81 | IR 82 | IR 83 | IR 84 | IR 97 | IR 113 |
|---|---|---|---|---|---|---|---|
| standalone, lithium (HR 112 = 0, role byte 0) | 0 | 0 | 0 | 0 | 0 | 0 | `0x030A` |
| master, lithium, shared, no own BMS | `0x604D` | 2222 | 3333 | 567 | 1111 | 280 | `0x0309` |
| slave, lithium, shared, no own BMS | `0x604D` | 2222 | 3333 | 567 | 1111 | 280 | `0x030A` |
| slave, lithium, **not** shared | 0 | 0 | 0 | 0 | 0 | 0 | `0x030A` |
| master, lead-acid, shared | 0 | 0 | 0 | 564 | 300 | 350 | `0x0309` |
| slave, lead-acid, shared | `0x604D` | 2222 | 3333 | 567 | 1111 | 280 | `0x030A` |

And with the unit's own BMS live on CAN1 (`CanBattery` sending SOC 55 / SOH 88), the
working block held the **own** BMS values for both role 1 and role 2. This was
checked in RAM only: dongle reads timed out in that combined CAN + USART2 harness
run. So **a unit's own BMS link takes precedence over the relayed copy.**

The manual says to cable the battery to the master only. On that setup each
slave's dongle therefore reports the master's battery, and the per-unit battery
registers are *copies*, not independent measurements. Summing IR 81/82 across
units in a portal would double-count.

## 4. Settings and limits that change when paralleled

**Writing HR 112** (`sub_0801f596` @`0x08020d70`, accepts 0, 1, 3):

| HR 112 written | HR 113 | HR 110 bit 3 (shared) | HR 176 | HR 177 | other |
|---|---|---|---|---|---|
| 0 | forced 1 | cleared | ← default `0x2000d0f4` (240) | ← default `0x2000d0f6` (15000) | `0x2000d890` bit 3 set |
| 1 | forced 1 | set | **9990** (999.0 kW) | **65534** | — |
| 3 | kept | set | **9990** | **65534** | — |

*Correction:* the older HR 112 note said a parallel write "loads a parallel-role
constant into `+0xa9`". That `+0xa9` is **settings** `+0xa9` = `0x2000c905`, which
is HR 177 GenRatePower, written `0xFFFE`. It is not a role byte. The HR→push matrix's
"block 3 @0x19 parallel-role lookup `{0→0x3a98, 1/3→0xfffe}`" is the same thing: the
DSP field is **HR 177** itself. A fresh-boot diff of HR 177 = 10000 vs 12000 moves
block 3 `0x19/0x1a` (`0x2710` → `0x2EE0`). HR 112 only reaches it through the
side effect.

**Write limits** (`sub_0801af20` rewrites the runtime-limit block `0x2000d0e4`
each cycle; the HR writer checks against it):

| limit | not paralleled | paralleled | paralleled + shared |
|---|---|---|---|
| HR 176 max (`d0f0`) | 240 (24.0 kW) | 9990 (999.0 kW) | 9990 |
| HR 177 max (`d0f2`) | 15000 W | 65534 W | 65534 W |
| HR 101 max (`d0fe`, ×0.1 A) | 2500 (250 A) | 2500 | **35200 (3520 A)** |
| HR 102 max (`d100`) | 2500 | 2500 | **35200** |

**Dynamic** (`parallel_probe.py limits`): standalone, the writes HR 101 = 1000,
HR 102 = 3520, HR 176 = 5000 and HR 177 = 40000 are all refused (read-backs 250 /
250 / 240 / 15000). With HR 112 = 1 + shared, all four are stored. HR 102 = 3521 is
refused. With HR 112 = 1 but not shared, HR 176/177 are stored and HR 101/102 stay
capped at 250. This matches the manual's "set the max discharge to support the max
current draw as a total from all connected inverters" (p.37). It shows the master's
HR 101/102 are **system totals**, presumably split across units downstream
(DSP/parallel side, not traced). **Quirk:** the manual says 0-4480 A for paralleled
charge current (p.65). The firmware caps at 3520 A
([docs/31 Q27](31-factory-quirks.md)).

**Three-phase auto phase.** With HR 112 = 3, `sub_0802580a` → `sub_0802515c` adopt a
phase code 3-5 that comes back in the peer's echo record (`0x2000d35f`). They set the
parallel type and rewrite HR 113 (4 → 2 V, 5 → 3 W, 3 → 1 U). This is the manual's
"the inverter will detect the phase it connects to automatically … it will still
output the phase detected" (p.64). It is gated on `0x2000d8d4` bit 12 and
`BANK+8 == 3`; see the open item below.

## 5. "Settings are copied from the master" — not found on the ARM

The manual says the rest of the settings "will be copied to each inverter as they
are set on the master inverter" (p.37). The ARM has a generic **echo-and-adopt**
path. Tag 6/8/… records carry the DSP-side copy of each config group, and
`sub_080252d4` … `sub_08025850` (one per group bit 1-13) compare it with the ARM's
mirror `0x2000d34c`. On mismatch they would *adopt* it into the settings (e.g.
`sub_08024ffc` → settings `+0x92..+0x97`, `sub_08025028` → `+0x78..+0x7c`) and mark
the config dirty. That is the shape a "slave takes the master's setting" path would
have.

But every adopt is gated on **`0x2000d8d4` bit N**, and that word is only ever
**zeroed** in this image (`sub_080147ac`, `sub_08027508`; no other store,
literal-pool or bit-band alias found). In every emulated case it stayed 0. So on
`ceaa-07xx` the adopt path is **dormant** as far as the ARM's own code goes. Either
settings sync happens wholly on the DSP side, or `0x2000d8d4` is set by something
this static pass cannot see (a register-indexed store or DMA). Open.

## Open (hand-off)

- **Which MCU runs the parallel CAN**, and its frame set. The DSP CAN-A hit is
  static pattern evidence only. Needs the C28x Ghidra project ([`docs/05`](05-dsp-link.md)
  "Update") to trace the CAN-A users and the DSP's handling of config block 1.
- **Who inserts the role/phase/num/addr bytes** into the USART2 tag 7 (safety CPU
  vs DSP relay), and what `BANK+8 == 3` means. It gates every adopt.
- **How master totals (HR 101/102/176/177) are split** across units: DSP side.
- Whether anything sets `0x2000d8d4` (dynamic watch over a longer RTOS run with a
  live USART3 config exchange).
- 18kPV / 6000XP: same questions, not started. On the 18kPV the role is a
  setting rather than a relayed byte ([`IR113` §18kPV](wiring/ARM-UART5-dongle/IR113-ParallelInfo.md#18kpv)),
  so its slave behaviour may differ.
