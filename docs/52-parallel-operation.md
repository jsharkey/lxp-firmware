# 52 — Parallel operation on the 12000XP: what the ARM sees, serves and changes

> Status: 🚧 **ARM side traced (static + dynamic); DSP side traced from the decompilation (settings sync, data collection, power sharing §9); two-unit end-to-end still open.**
> Image: `ceaa-07xx_vE_260214.bin` (12000XP, App @`0x08005000`, emulator base
> `0x08000000`). DSP image `CEAA-xx09_vE_260113` (Ghidra decompilation, §5-§8).
> Reproduce: [`tools/parallel_probe.py`](../tools/parallel_probe.py) (`roles`, `limits`, `writes`, `sync`, `overwrite`).
> Parallel CAN link (authoritative): [`DSP-CAN-A-parallel`](wiring/DSP-CAN-A-parallel.md).
> Authoritative registers updated in the same commit:
> [`parallel`](wiring/ARM-UART5-dongle/topics/parallel.md),
> [`battery-setup`](wiring/ARM-UART5-dongle/topics/battery-setup.md),
> [`grid-power`](wiring/ARM-UART5-dongle/topics/grid-power.md),
> [`bms`](wiring/ARM-UART5-dongle/topics/bms.md),
> [`battery`](wiring/ARM-UART5-dongle/topics/battery.md), the
> [HR→push matrix](wiring/ARM-USART3-DSP/hr-push-matrix.md) and
> [`docs/33`](33-usart2-telemetry-bank.md) §1a.

The question: when two (up to 16) 12000XPs run in parallel, how do they talk, does
a slave stop serving or start ignoring its dongle Modbus registers, and does the
master add up its slaves' values?

> **Added 2026-12:** the 18kPV was run as two whole units, and what every model's registers show in a parallel system or with a
> GridBOSS is in [`protocol.md`](wiring/ARM-UART5-dongle/generated/protocol.md) (from "In a parallel system, which readings are the group's" on).

## Short answer

1. **The ARM is not on the parallel bus; the DSP is.** The ARM's CAN1 is the
   battery BMS only ([`ARM-CAN1`](wiring/ARM-CAN1-BMS.md)). The DSP runs the
   parallel CAN (CAN-A, §7) and tells its ARM the role, phase, unit count and
   parallel address in tag 7 of its `0x49` frame. That frame arrives on ARM USART2,
   which also carries the ARM's config push out (§8, a wiring correction).
2. **A slave keeps serving and accepting dongle Modbus normally.** The IR getter
   `sub_0801deec`, the HR getter `sub_0801d48c` and the HR writer `sub_0801f596`
   never read the role byte. Only IR 113 reports it. Dynamic: with the role byte
   already at 2, writes of new values to HR 21, 64, 66, 101, 102, 105, 176 and 177 were all
   stored and read back, and the input registers kept being served
   (`parallel_probe.py writes`).
3. **The master does not add up slave values on the ARM. Its DSP does.** No ARM
   code holds per-unit records or sums across units. The master's DSP polls every
   slave over CAN and keeps per-phase totals, but sends them to no ARM (§7).
4. **What does change when paralleled:**
   - **Battery data comes from the master.** A battery-shared unit with no BMS
     link of its own (in lead-acid mode: any non-master) copies the relayed
     battery image into its working block. Its IR 4, IR 5 and IR 81-97 then show
     the master's battery (§3).
   - **Limits widen to system totals.** HR 101/102 go up to 3520 A, HR 176 up to
     999.0 kW and HR 177 up to 65534 W (§4).
   - **Writing HR 112 has side effects.** It forces HR 110 bit 3 (battery shared),
     HR 113, HR 176 and HR 177 (§4).
5. **Settings sync is real and peer-to-peer** (§5, §6). A change made on any
   unit, a slave's dongle included, goes to all the others through the DSPs and
   the CAN bus. Each receiving ARM writes it into its own holding registers.

## 1. Topology: where the parallel wire is (and isn't)

| link | carries parallel data? | evidence |
|---|---|---|
| ARM CAN1 (PB8/PB9) | **no**, BMS only | the parser `sub_0802a760` dispatches only on the `0x30x/0x35x/0x37x-0x38x/0x4xx` BMS IDs ([`docs/16`](16-arm-io-map.md) §CAN) |
| ARM USART2 ↔ DSP SCI-B | **yes, both ways**: in, role/phase/num/addr + relayed battery image (tag 7) and the settings-sync echo (tags 4/6/8/9/10/15); out, the `0x41` config blocks, including the "changed locally" mask (block 0 @0x25, block 9) | `sub_08025ab8`; `sub_08026830`; emulator TX capture (§8) |
| ARM USART3 | Modbus slave + bootloader; peer now unknown (§8) | `sub_0801c3e6` |
| DSP CAN-A | **yes, the parallel CAN** (500 kbit/s, 29-bit IDs) | init `FUN_0009d32e`, send `FUN_0009c482`, receive `FUN_00094d4a`/`FUN_0009d651`; CAN-B unused (§7) |

The 12000XP manual describes the physical side: a grey parallel cable chained
unit to unit (loop optional for redundancy), CAN termination DIP switches on the
first and last unit, the battery comms cable on the master only, "all additional
inverters will communicate with the master inverter through the parallel
communication cable for all needed battery information" (12000XP manual v1.2.3
pp.34-35). The fault list has the matching relayed bits: E008 parallel CAN lost,
E009 no master, E010 multiple masters, E028/E029 sync lost
([`faults`](wiring/ARM-UART5-dongle/topics/faults.md)). The ARM
copies those from the USART2 fault word. It does not detect them.

**Chain** (superseded by §5-§8, kept for the derivation; the "safety CPU" below is
the DSP):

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
| `+0x16` | u8 | `+0x13` | battery flags (bit 0 = the sender's battery link is **alive**; while it is 1, a unit without its own battery doesn't raise W000. Corrected 2026-12: this said comm-lost) |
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
[`bms`](wiring/ARM-UART5-dongle/topics/bms.md).) **Dynamic:** feeding this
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
| `sub_0801affc` | only when HR 18 = 6 (an undocumented test/diagnostic mode, [`faults`](wiring/ARM-UART5-dongle/topics/faults.md)) |

## 3. Slave battery data comes from the master

`fn_FreedWON` builds the battery working block `0x2000d7b0`. That block is served
as IR 4 (Vbat, in lithium mode), IR 5 (SOC/SOH), IR 81-84 (limits, charge/cut-off V), IR 95 (status) and IR 97
(capacity). The "parallel type" byte `0x2000d186` (`0x2000d0e4+0xa2`) is set by
`sub_0801af20` from HR 112/113: 0 = not paralleled, 1 = single-phase, 3/4/5 =
three-phase U/V/W. Two branches use it:

- **Lithium** (HR 0 bits 8-9 = 2). If the unit's own CAN BMS link is live
  (`0x2000db3c`/`db43` bit 0), the block is built from its own BMS. Otherwise, if
  paralleled **and** battery-shared (HR 110 bit 3), the relayed image `0x2000d7c4`
  is copied in whole (`sub_08005130`, 20 bytes, `0x08035cbc`) and the unit's own link bit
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
([docs/31 Q28](31-factory-quirks.md)).

**Three-phase auto phase.** With HR 112 = 3, `sub_0802580a` → `sub_0802515c` adopt a
phase code 3-5 that comes back in the peer's echo record (`0x2000d35f`). They set the
parallel type and rewrite HR 113 (4 → 2 V, 5 → 3 W, 3 → 1 U). This is the manual's
"the inverter will detect the phase it connects to automatically … it will still
output the phase detected" (p.64). It is gated on `0x2000d8d4` bit 12 and
`BANK+8 == 3`. Both come from the DSP: `FUN_00092a01` sets adopt bit 12 next to
loading `ae14` (that this is the phase detection is inferred), and `BANK+8` is
tag 0's constant 3 (§5).

## 5. Settings sync: how "settings are copied from the master" works

> ⚠️ **Correction.** An earlier revision of this section said the ARM's adopt path
> was *dormant* because `0x2000d8d4` "is only ever zeroed". That was wrong. The
> USART2 tag parser writes it: tag 4 sets the low half (`bfi` at `0x08025e20`) and
> tag 15 sets the high half when `BANK+8 == 3` (`0x08026742`). The static pass
> missed both because they are `bfi` stores through a literal-pool pointer.

The manual says the settings "will be copied to each inverter as they are set on
the master inverter" (p.37). The copy runs over the **DSPs and the parallel CAN**,
and the ARM takes part through its normal config push and the DSP's echo records.
Evidence comes from the DSP decompilation (`CEAA-xx09`, Ghidra + C28x module, image
converted with [`tools/dsp_hex2bin.py`](../tools/dsp_hex2bin.py)) and from the ARM
under the emulator (`tools/parallel_probe.py sync` / `overwrite`).

### 5.1 The pieces

| piece | where | what it is |
|---|---|---|
| **sync groups** | both ends | about 16 numbered groups of settings, plus 6 rotating "slot" entries (22 bits in all). Each group is 3 words, the packed form of a few holding registers (table 5.3) |
| **ARM mirror** `0x2000d34c` | ARM | the last value of each group the ARM pushed. Refreshed by `sub_08024cb6` (group packers `sub_08024432` … `sub_08024c34`), which the block-0 filler `sub_08026830` calls on every config push. `0x2000d8d8` marks the groups whose mirror is valid (`0x007ffffe` once running) |
| **"changed locally"** `0x2000d8dc` | ARM | bit N is set when the settings no longer match the group-N mirror, i.e. after a dongle (or HMI) write. Sent to the DSP in **block 0 @`0x25..0x26`** (low half) and **block 9** (high half). The DSP keeps it as `add6`. Cleared when the DSP echoes the same value back |
| **DSP group copy** | DSP (`0xae03…0xae47`, `0xae48[6]`) | the DSP's copy of each group. Taken from the ARM's config blocks (deserializer `FUN_00092f59`) |
| **"adopt pending"** `add8` → ARM `0x2000d8d4` | DSP → ARM | DSP bit N is set when a group-N value came **from the CAN bus** and differs from the DSP's copy. Sent to the ARM in tag 4 (low half) and tag 15 (high half), together with the group values (tags 4, 6, 8, 9, 10, 15) |
| **gates** | both | sync runs only with block 0 @`0x1E` = 3 (the ARM always sends 3) and, for every group but group 1, with block 0 @`0x1B` bit 3 set. That is HR 110 bit 3, which writing HR 112 = 1/3 sets (§4). The DSP also needs `b080` (the unit count) ≥ 2 before it transmits |

On the DSP the **role** is `b426` bits 1-2: 2 = master, 4 = slave, 6 = not yet
decided. The DSP sends this to the ARM as the tag-7 role byte (`(b426 & 6) >> 1`,
so 1 = master, 2 = slave). It also sends the phase (`b409`), the parallel address
(`b400`) and the unit count (`b080`). Tag 7 is built by the DSP's tag builder
`FUN_00092110`, so the DSP is the source of the role bytes.

### 5.2 The flow

```
 any unit, dongle write HR x ──► ARM: settings change; "changed locally" bit N set
        │  next config push (block with group N, block 0 @0x25 = changed mask)
        ▼
 its DSP: stores the new group-N value; if ≥2 units, sync gates on and bit N
          is set in the changed mask → queue a class-4 CAN message (FUN_0009c436)
        │  parallel CAN, extended IDs, 500 kbit/s (CAN-A)
        ▼
 every other DSP (FUN_00093464, class 4): if its own "changed locally" bit N is
          clear and the value differs → overwrite its group-N copy, set adopt bit N
        │  0x49 frame to its ARM: tag 4/15 adopt bits + the group values
        ▼
 that ARM (sub_080252d4 … sub_08025a2a): if adopt bit N, mirror valid, BANK+8 == 3
          and value ≠ mirror → write the group into the settings → the HRs change
        │  next config push carries the adopted value back
        ▼
 its DSP: ARM value == its copy → clear adopt bit N (the "ack")
```

While adopt bit N is set, the DSP **ignores** group-N values coming from its own
ARM unless they match. That stops the old local value from being pushed back over
the new one.

**On a new unit joining**, the master also re-sends everything. After what is
most likely the join/address handshake (inferred) (`b426` bit 0x1000 → bit 0x20 in the slot sequencer
`FUN_00094359`), the master's `FUN_00096441` sends groups 1-9, 0x13, 0x15, 0x17,
0x19, 0x1b, 0x1d and the six 0x1f slots, one per pass, then stops. This is
**master only** (`b426 & 6 == 2`). It is not a periodic refresh: no timer re-arms
it.

### 5.3 Which holding registers sync (dynamic, ARM side)

`parallel_probe.py sync TAG BITS` feeds one echo record with arbitrary values and the
named adopt bits into the real ARM tag parser, and diffs HR 0-279. With the adopt
bits clear nothing changes (control, tags 4 and 6).

| echo tag | adopt bits | DSP vars | HRs the ARM adopts |
|---|---|---|---|
| 4 | 1 | `ae03-05` | 21, 91, 110, 120, 146, 179, 226 |
| 6 | 2, 3, 4 | `ae15-21` | 100, 103, 105, 125, 158-162, 164, 169, 177 |
| 8 | 5, 6, 7, 16 | `ae26-28`, `ae3c-41`, `ae37-3a` | 68-73, 149-151, 220-223 |
| 9 | 8, 9, 14, 15 | `ae42-47`, `ae32-36` | 0, 152-157, 213-217 |
| 10 | 10-13 | `ae2a-2c`, `ae22-25`, `ae2d/30/31` | 99, 101, 102, 144, 168, 194-198 |
| 15 | 17-22 (one slot per frame) | `ae48[0..5]` | 253, 254 (the slot carried in this frame) |

This is the ARM's receive side only, so it covers the groups the DSP can deliver.
The split *within* a tag (which bit carries which HR) was not separated, and the
6-slot group was only exercised for the slot in the test frame. HR 112 itself is
not adopted. The DSP sends its own copy (`ae14`) in tag 10, but no ARM adopt
function takes it.

⚠️ **Adopted values skip the dongle range checks.** The test values were
arbitrary, and the ARM stored them as they came (HR 101 = 4418, HR 99 = 57653),
well past the limits the dongle writer enforces. A bad value on one unit's bus
would land on every unit. Logged as [docs/31 Q29](31-factory-quirks.md).

## 6. What a slave's own dongle writes do

The question: on a slave, are dongle HR writes rejected, or overwritten later by
the master's value? **Neither, as a rule. The write is accepted and then sent
to every other unit, the master included.** The sync is peer-to-peer. The "source"
mask the DSP checks is the "changed locally" mask, not the role, so whichever unit
was changed last wins. Only the full re-send when a unit joins (§5.2) is
master-only.

| step on the slave | result | evidence |
|---|---|---|
| dongle write HR 91 = 60 (was 50) | **accepted**, reads back 60 | `overwrite` |
| next config push | "changed locally" bit 1 set (`0x2000d8dc = 0x2`), mirror updated (`0x9001` → `0x9009`) | `overwrite` |
| DSP echoes the same value | bit 1 cleared (ack) | emulator, scratch harness (not committed: longer frame/Modbus interleavings stall the harness) |
| DSP delivers the master's old value, adopt bit **clear** | ignored, HR 91 stays 60 | `overwrite 0` |
| DSP delivers the master's old value, adopt bit **set** | **adopted**, HR 91 reads 50 again | `overwrite 2` |

On the DSP side (static), the slave's DSP sends its changed group on CAN when the
sync gates are on and ≥2 units are online. The master's DSP and the other slaves'
DSPs then adopt it, as long as they have no local change pending for that group.

So a slave's dongle change is **overwritten** only if:
- another unit changes the same group at about the same time, and its message
  reaches the slave's DSP first (that DSP then ignores its own ARM's value until it
  matches); or
- a unit joins and the master re-sends everything; or
- the sync is off on that unit (HR 110 bit 3 clear, or fewer than 2 units counted).
  Then the change simply stays local, and the units disagree until the next sync of
  that group.

Nothing in the ARM refuses a write because the unit is a slave (§ Short answer 2).
The manual's "set it on the master" is guidance for the installer, not
something the firmware enforces.

## 7. Does the master collect data from the slaves? Yes, on the DSP

The ARM sums nothing (§ Short answer 3), but the **master's DSP does**. The parallel
CAN message word 0 carries a class (bits 10-13) and an item (bits 5-9), plus 3 data
words:

| class | direction | what it is (DSP) |
|---|---|---|
| 2, 3 | master ↔ joining unit | address assignment / join handshake (inferred from use) (`FUN_00094d4a` mailbox 0x17, `FUN_0009c564`, `FUN_0009c5ae`) |
| 4 | any → all | **settings sync** (§5) |
| 5 | master ↔ slaves | **power-sharing loops** (§9): off-grid, the master's per-phase output-voltage correction (items 4/7/8) and the slaves' leg-voltage reports (item 5); on-grid, the shared grid-CT reading (items 9/10) |
| 6 | master ↔ slaves | slot sequencer control (inferred) (`FUN_00094359`, `FUN_0009926a`) |
| 7 | master polls, slaves answer | **data collection.** The master's sequencer polls items 2, 3, 4, 0xa-0xc, 0x10, 0x12, 0x15 in turn. Each slave answers (`FUN_000937ae`, reply direction). The master sends the unit count (item 3) and its battery block (item 0xa, which becomes the slaves' tag-7 battery image, §3) |

For reply item **0x13** the master **adds up** each slave's reply, once per unit per
cycle (mask `b430`). The slave's phase (from its record) chooses one of three
per-phase totals: a saturating signed sum in `b08b[3]` and a sum in `b08e[3]`, plus
per-unit flag masks `b432`/`b434`. The sequencer zeroes them at the start of each
cycle (step 0xf). At the end of the cycle `FUN_00094980` uses them, and the class-5
messages go back out. So the master's DSP does keep system totals per phase.
**None of them reach the ARM**: they are in no tag record, which is why the dongle
shows no system totals. Replies flagged with bit 8 of their third data word also refill the master's
battery block (`b2eb…`), the source of tag 7's battery image.

What those totals are for is in §9.3. The master uses them to decide how many units
run.

## 8. Wiring correction: the DSP config link is on ARM USART2

> ⚠️ **Correction**, emulator-proven on `ceaa-07xx_vE_260214.bin`. The wiring docs
> put the ARM→DSP `0x41` config push on **USART3** and call **USART2** a
> receive-only "safety CPU" link. In the emulator the ARM sends its `0x41` config
> frames (blocks 0, 2, 5, 7, 9 after a setting change) **out of USART2**
> (`0x40004404`, TXEIE armed by the firmware itself). In the same run, USART3
> carried only the Modbus reply. The DSP's SCI-B transmitter builds exactly the
> `0x49`/type-1 frame the ARM parses on USART2: same header, the mode/fault/warn
> words at +4/+5/+9, and tag records from +0x14 (`FUN_000968b3` + `FUN_00092110` →
> `FUN_0009d051`). So the "safety CPU" frame **is the DSP's frame**.

Inferred picture: **ARM USART2 ↔ DSP SCI-B** carries the config both ways
(`0x41` out, `0x49` back). The **peer on ARM USART3** (Modbus slave + bootloader
`0x21-0x23`) is then not the DSP, and is now unknown. The earlier tests
(`test_dsp_push`) hook the block-filler function rather than a UART, so they are
unaffected but never showed the port. The pins and the USART3 peer still need
hardware or schematic confirmation. Recorded as an open item in
[`ARM-USART2-safety`](wiring/ARM-USART2-safety.md) and
[`ARM-USART3-DSP`](wiring/ARM-USART3-DSP/README.md). Also on the xx09 DSP,
block 0 @`0x1E` (`ae2e`) is read **only** by the sync code (`== 3`), never as an
output-priority enum. That fits the ARM's constant 3
([`block-00`](wiring/ARM-USART3-DSP/block-00-output-priority.md)).

> ✅ **Confirmed in the emulator (2026-12):** [`tools/dsp_link.py`](../tools/dsp_link.py) boots both images and joins USART2 to SCI-B;
> frames are accepted both ways ([`ARM-USART2-safety`](wiring/ARM-USART2-safety.md)). The pins still need hardware.

## 9. Power sharing between paralleled units (DSP)

> Status: static, from the `CEAA-xx09` decompilation only. Nothing here ran. The
> control structure is clear. Physical units are inferred from the setpoint table
> and scaling, as flagged per item.

The paralleled DSPs share load through **three separate mechanisms**. Each one runs
in a different operating mode. None of them sends a "you produce X watts" target.
Instead the master hands every unit the **same correction or measurement**, and
each unit runs its own control on it.

### 9.1 Off-grid: one output-voltage loop, run by the master for everyone

Runs in operating modes `0x40`/`0x80` (battery / PV **off-grid**, the IR 0 enum),
i.e. on backup/EPS output with paralleled outputs tied together.

- **Setpoint `adf0`** = nominal per-leg output voltage in 0.1 V. `FUN_0009c87e`
  sets it from the HR 90 EPS-voltage code (block 0 @`0x1a`): 220 V → 1100,
  230 → 1150, 240 → 1200, 208 → 1200, 200 → 1000, 127 → 1270. For the codes
  for 208 and 127 (three-phase wye) it also sets `ade9` = 2 and a √3/2 factor
  (`adee = 0xddb`/4096; `0x1000` otherwise).
- **Measurement `abd7`/`abd8`** = the two output-leg RMS voltages, scaled by the
  calibration gains `ac87`/`ac88` from config block 2 (`FUN_0009a3bb`).
- **PI controller `FUN_0009cbb9`**: error = `adf0 − measured`; output = P term
  (25/1024 · error) + an integral clamped to −400 … +1500. It resets when the
  measurement is > 20.0 V over the setpoint. The result is added to the setpoint
  to form the output-voltage reference: in `FUN_0009010b`, `b385 = adf0 + b3ba`,
  ramped up in steps.

**Standalone** (`ae14 = 0`): each leg uses its own PI output (`FUN_00097648` →
`b2b9/b2ba` → `b3ba/b3bb`).

**Paralleled:** the **master** runs the PI per phase (`FUN_000962ba`). For its own
phase it uses its own leg voltages. For the other phases it uses the slaves'
reports: class 5 item 5, stored by `FUN_0009b628` in `b091/b092` only when the
reporter is off-grid and both legs are ≥ 50.0 V. `af4a` tracks which phases have
a fresh reading. The outputs go into `b097/b098[phase]`. The master broadcasts
them as class 5 items 4/7/8 (phases 0/1/2, one per pass in three-phase systems).
Each slave stores the value for **its own** phase into `b2bb/b2bc`
(`FUN_00094d4a`) and answers with its own leg voltages (item 5). When flag `adc1`
bit 1 is set and the unit is a slave (or a master with more units online),
`FUN_00097648` uses the **master's** correction `b2bb/b2bc` instead of its own.
The master applies the same value to itself (`FUN_0009c9dc`).

**Why that shares load:** every unit on a phase drives the same voltage reference.
None of them integrates its own small measurement differences into a voltage
offset, so no circulating current builds up between units, and they split the load.
Two safety limits stay local: each unit still zeroes its correction if its **own**
leg reads > 20.0 V over the setpoint. It also sets `afa0` bit 12 ("output settled")
once its own error stays under 4.0 V for 11 passes.

### 9.2 On-grid with a grid CT: one shared CT reading

Runs in the on-grid modes (`0x04`/`0x10`/`0x11`/`0x19`) when **HR 226 bit 2 "Grid
CT Connection"** is set (`ae04` bit 10, block 0 @`0x1b`; mapped in the emulator by
toggling HR 226 bits).

- Each unit computes `ac64` = L1 + L2 grid-CT power, divided by 100 for the CAN
  message (`FUN_00093a8a`).
- The master asks with class 5 item 9 (carrying its current per-phase value
  `b088`). Each slave stores that and answers with item 10 carrying its own `ac64`.
  The master **peak-holds the largest |value| per phase** in `b085`
  (`FUN_00099ba3`, also folding in its own `ac64`). It re-broadcasts that, and the
  transmit drain (`FUN_00098a48`) zeroes the peak-hold after each send.
- A unit with DSP flag `ade9` bit 2 set (source not traced; likely "no own CT
  reading"), paralleled and with ≥ 2 units counted, **replaces its own CT reading**
  with the master's value for its phase. It multiplies by 100, **divides by the number
  of units running on that phase** (high byte of `b082` + phase, counted by
  `FUN_0009413c`), splits the rest evenly over its two legs (`ac0a`/`ac0c`),
  and runs its export / self-consumption control on
  that. The read goes through the `b080` base plus an offset, which is why a plain
  cross-reference of `b088` shows no reader.

So the one unit wired to the grid CT effectively lends its reading to all units.
Each runs its own grid-power loop on an equal share of the same number. Load sharing
comes from that division plus identical loops; no per-unit power targets are sent.

### 9.3 Unit staging: the master decides how many units run

On every slot cycle the master polls item 0x12, carrying the run mask `b0a0` and
the flags `b413`. Each slave answers item 0x13 with:
- word 1: its own grid-CT `ac64`, only if it has a valid CT, saturated ±32767;
- word 2: `b30c · abc6 / 10000`, capped 0xffff. `abc6` is the battery voltage in
  0.01 V and `b30c` a battery charge-current limit in 0.1 A, the one used when the
  generator is the source. So this is the **battery charge power the unit may ask
  for**, in 10 W, not its own output;
- word 3: flags. Bit 0 = "available for staging" (`b2c0` bit 0x4000), bit 1 =
  `add2` high bit 0, plus status bits from `ade0`.

The master (`FUN_000937ae`) sums these **per phase** into `b08b[3]` (CT, signed,
±0x7ffd) and `b08e[3]` (word 2, ≤ 0xffff), and collects the availability bits in
`b432`. At the end of the cycle `FUN_00094980`:
- adds its own figures;
- keeps a per-phase **target unit count** `N` (`b29f[p]`, ≥ 1). `N` steps up when
  both sums exceed `30·N + 30`, and down when either falls under `30·N − 30` (that
  threshold is capped at 100). Each step is debounced over 7 cycles (`b2a2`);
- builds `b0a0`, a bit per unit address. It enables available units phase by
  phase, up to `N` per phase.

Each slave checks its own bit (address − 2) in `b0a0` (`FUN_0009cfdb`). Only if the
bit is set **and** it is itself available does it set its run flag (`b426` bit 31).
On-grid with the run flag clear, `FUN_0009e0aa` sets `adc0` bit 1. `FUN_0009010b`
then clears the converter-enable bits `afa0` bit 5 / bit 30 and calls the RAM
routine `0x9d4d` with argument 0. **Inferred:** at light load surplus units drop
to standby, and they are woken as the load grows, in steps of 30
reported units. Both words are in 10 W (powers are 0.1 W inside the DSP, and `ac64`
is that / 100), so a step is 300 W.

### 9.4 What this means for us

- No ARM register shows any of it. The dongle sees neither the shared correction,
  the shared CT value, `N` nor the run mask. A slave idled by staging looks, on its
  own dongle, like an on-grid unit producing little. If the run flag has an ARM
  trace, it would come through a fault/status bit, which was not checked.
- A reimplementation that wants mixed fleets (ours + factory) must speak classes 5
  and 7 on the CAN bus, not just class 4 (§5).

## 10. Two units, end to end (emulated)

[`tools/parallel_link.py`](../tools/parallel_link.py) boots two units, each the factory ARM and DSP, and joins the DSPs by a simulated
[parallel cable](wiring/DSP-CAN-A-parallel.md). `make test-parallel` checks the rows marked ✔; the rest were read from the same runs.

| what | result | |
|---|---|---|
| start | both wait about 1 to 2 s; the first finds the "master here" wire free, pulls it and is master (number 1). It asks on CAN who is new; the other answers with its id, gets number 2 and is slave | ✔ |
| IR 113 | `0x205` on the master, `0x206` on the slave: role, phase, 2 units | ✔ |
| settings sync | HR 105 written on either unit is on the other 1 to 2.5 s later; with CAN cut it never is. §5 and §6 hold end to end | ✔ |
| the slave alone loses its grid | both open their bypass relays within 30 ms and 3 ms of each other, and run off grid without a fault | ✔ |
| CAN cut | the slave stops, and reports E008 after about 5 s | ✔ |
| sync wire cut | the slave stops after 0.3 s, E028 | ✔ |
| switch-over wire cut | nothing until the next change of mode, then E029 on the slave | ✔ |
| whole cable pulled | two masters, no fault ([Q135](31-factory-quirks.md)); back in, one of them is slave again within 1 s | ✔ |
| HR 112 = 1 with no other unit | E008 after about 9 s | |

**One battery bank, live:** `make test-shared-battery` puts two EG4 batteries with their own firmware on the first unit of such a pair, set to
lithium brand 1 ([docs/86](86-live-battery-firmware.md)).  All emulated, factory code throughout:

- The unit with the batteries became the master.  The slave shows the same SOC, voltage, permits (IR 95) and 560 Ah within seconds.  IR 96, the number
  of batteries, stays 0 on it.
- On battery, when the bank forbids discharging, both units stop, the slave 0.2 s after the master, and both restart by themselves.
- Unplugging the second battery takes both units to 280 Ah.
- **With CAN cut from the parallel cable the slave keeps the old SOC and permits**; E008 is the only sign.  With HR 110 bit 3 switched off on
  the slave (the master follows), the slave's values freeze as well.
- **With the battery's CAN cable pulled from the master**, off grid: after a minute the master shows W000, 0 % and 0 Ah and stops.  The slave carries on alone
  for 2 to 3 s, then does the same.  On grid both stay on grid with the warning.  Back in, both recover within 7 s.
- The master went on grid 16 s after the slave, 25 s after power-up.  Not explained; with lead-acid both take under 14 s.

**Rapid shutdown, live** (`make test-benches BENCH=parallel`): the button on either unit stops both.  The one pressed is off after about 0.4 s, the
other 0.4 to 0.6 s later, on and off grid, and every battery gets the shutdown order.  Both units show W006.  Released, both come back by themselves.

The outputs aren't tied together, so nothing here says how units share a load (§9 is still static).

## Open (hand-off)

- **USART3's real peer** and the board-level pin pairing for USART2 ↔ SCI-B (§8).
- **Bit-by-bit group map** (§5.3 is per tag), the six `0x1f` slots, and whether
  HR 112 is meant to sync.
- **Power sharing (§9)**: physical units of the 0x13 reply words and of `ac64`;
  the sources of `adc1` bit 1, `ade9` bit 2 and `b2c0` bit 0x4000; what RAM
  routine `0x9d4d` does; and whether a staged-off slave shows anything on its ARM.
  How HR 101/102/176/177 system totals are split is still untraced. No per-unit
  current target was found, so they may only bound the master's own loops.
- **Two units' outputs tied together** in the emulator (§10), to test §9.
- 18kPV / 6000XP: same questions, not started. For the 6000XP it is known when the settings of another unit are taken over: only when
  its protocol number is the same (2 on App `0x0A`-`0x0C`, 3 on `0x0D`, 5 on `0x10`, 8 from `0x12`), and without range checks. On the 18kPV the role is a
  setting rather than a relayed byte ([`parallel` §18kPV](wiring/ARM-UART5-dongle/topics/parallel.md#18kpv)),
  so its slave behaviour may differ.

## Appendix: converting the xx09 DSP image

`tools/dsp_hex2bin.py IN.hex OUT.bin` (base word `0x80000`, little-endian words).
The `CEAA-xx09` hex has runs of ≤ 24 records of 0x20 bytes, each record holding 16
words (`word = run_start + (addr − run_start)/2`, high byte first). A run also ends
after 24 records, even when the next address is contiguous. The `docs/07` recipe
(for xx07) leaves holes in xx09. Ghidra: language `TMS320C28x:LE:32:default`, the
`outlandnish/ghidra-tms320c28x` module, Ghidra 12.1.2 (direct release-asset URL;
the GitHub release page and API were refused here). Function names above
(`FUN_000xxxxx`) are Ghidra's for this image. They are **not** the xx07 names used
in older DSP docs. A working download and the 6000XP DSP's hex layout are in docs/56 §5.

> **Corrected 2026-12** (12000XP DSP `CEAA-xx09`, read again with the fixed Ghidra module, not run): §9.2 left out the division by
> units on the phase, and §9.3 had word 2 without its / 10000 and the step as 3 kW. The old module hid the divisions
> ([docs/56](56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)).
