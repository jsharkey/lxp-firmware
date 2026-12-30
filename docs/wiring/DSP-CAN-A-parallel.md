# DSP CAN-A ↔ other inverters (parallel bus)

**Authoritative** for this link. Research trail:
[`docs/52`](../52-parallel-operation.md) §5 (settings sync), §7 (message classes), §9 (power sharing).
Evidence: static, and dynamic where marked (two emulated units, `make test-parallel`, docs/52 §10). Static is the 12000XP DSP image `CEAA-xx09_vE_260113`, decompiled with Ghidra 12.1.2 and the
TMS320C28x module (image converted with [`tools/dsp_hex2bin.py`](../../tools/dsp_hex2bin.py)). The ARM is not on
this bus. It sees the results through the DSP's `0x49` tag records
([`ARM-USART2`](ARM-USART2-safety.md), [docs/52](../52-parallel-operation.md) §2, §5).

## Endpoints

| end | port | confidence |
|---|---|---|
| this inverter's control DSP | **CAN-A** (`0x48000`); CAN-B unused | ✔ (DSP image) |
| up to 15 more inverters' DSPs | the grey parallel cable (manual pp.34-35: chained unit to unit, loop optional, DIP termination on the end units) | ✔ manual / ~ pin-level |

## Physical

- CAN, **500 kbit/s** (`FUN_0009d32e`), **29-bit extended IDs** (`FUN_0009d5f2` builds the ID from the message
  fields and this unit's parallel address `ae12`, `| 0x80000000` = IDE).
- CAN pins GPIO48 and GPIO49 (static). Transceiver: not traced.
- **Three more wires.** Any unit can pull one low, and all read it. Each uses one output and one input pin of the DSP (static). That the pair is
  one wire of this cable is inferred; two emulated units work as a system when joined that way.

| wire | out | in | low means | without it |
|---|---|---|---|---|
| master here | GPIO47 | GPIO50 | a unit is master. A unit that finds it high for long enough makes itself master | E009 (static) |
| sync | GPIO54 | GPIO53 (eCAP1) | first half of the master's mains cycle; the slave locks its phase to the falling edge | E028 (dynamic) |
| switch over | GPIO52 | GPIO51 (XINT1) | change to the mode announced on CAN, now | E029 (dynamic) |

## Framing

Extended ID (static; the values were seen on the emulated bus):

| bits | content |
|---|---|
| 25-28 | type, 0-5: lower wins the bus |
| 20-24 | which of the messages |
| 18-19 | sender: 1 master, 2 slave, 3 joining |
| 16-17 | receiver: 0 all, 1 master, 2 slaves |
| 0-15 | the sender's parallel address `ae12`; receivers ignore it |

Every message is 8 bytes = 4 words (`FUN_0009c482` send, `FUN_0009db5a` read):

| word | content |
|---|---|
| 0 | bits 10-13 **class**, bits 5-9 **item**, bits 0-4 sender field (likely the sender's address) |
| 1-3 | data |

Received messages go through a 36-entry RX queue (`0xaa80`, drained by `FUN_0009d651`, which dispatches on the
class). A few mailboxes (0x16-0x1b) are handled straight in the per-mailbox RX handler `FUN_00094d4a`. TX goes
through a 15-entry queue (`0xab14`, `FUN_0009c436` push, `FUN_00098a48` drain, which picks the mailbox per
class/item).

| class | direction | purpose | handler |
|---|---|---|---|
| 2, 3 | master ↔ slaves | 2: the next change of mode, and the slave's answer. 3: a slave asks to go off grid (10) or on grid (11) | `FUN_00094d4a` (0x16/0x17), `FUN_0009c564`, `FUN_0009c5ae` |
| 4 | any → all | **settings sync**, one group per message | send `FUN_0009c436`/`FUN_00096441`, receive `FUN_00093464` |
| 5 | master ↔ slaves | **power sharing**: off-grid voltage correction (items 4/7/8) and leg-voltage reports (5); grid-CT sharing (9/10) | `FUN_00093cea`, `FUN_00099ba3`, `FUN_0009b628`, `FUN_00094d4a` (0x18-0x1b) |
| 6 | master ↔ joining unit, slaves | numbering: who is new (1), my id (2), your number (3), id taken (5), all ids (6, 7) | `FUN_00094359`, `FUN_0009926a` |
| 7 | master polls, slaves answer | **data collection**: count/status (3, 4), battery block (0xa-0x10), run mask + per-unit figures (0x12 → 0x13) | `FUN_00094359` (poll), `FUN_000937ae` (both directions) |

Roles live in DSP `b426` bits 1-2 (2 master, 4 slave, 6 undecided), passed to the ARM as tag 7's role byte
(1 master, 2 slave).

## Open

- The connector's pins, and what is between them and the DSP.
- Physical units of the class-5 / 0x13 words (see [docs/52](../52-parallel-operation.md) §9).
- The 6000XP bus: not examined. The 18kPV uses CAN-B with a different ID layout; the part it shares with a GridBOSS is in
  [docs/62](../62-gridboss-iaab.md#the-can-link-to-the-inverters).
