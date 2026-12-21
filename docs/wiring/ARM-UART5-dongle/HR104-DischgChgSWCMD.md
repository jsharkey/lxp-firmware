# HR 104 — DischgChgSWCMD (discharge↔charge command)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md). Spec-only (`idx`) register documented under T26.

| reg | name | range | note |
|---|---|---|---|
| HR 104 | DischgChgSWCMD | 0-2 | force discharge / charge command |

Per the Modbus PDF a **command register** that switches the battery power
direction: `0` = no action, `1` = switch from discharging to charging, `2` = switch
from charging to discharging (Modbus PDF p.20). **On the 12000XP (ceaa-07xx) the
holding getter serves a constant 0** for HR 104 (it reads no RAM), so the command
has no observable state here — see Provenance below.

## Classification / provenance

**Command register, idle 0.** On the canonical 07 image both the factory and ours
read **0** (idle / automatic) in the seeded bare-boot state — HR 104 is in the T23
**match** bucket ([`regsweep-scoreboard.md`](regsweep-scoreboard.md) /
[`regsweep_expected.py`](../../../tests/regsweep_expected.py)), not a "no-default"
persisted setting. It is *not* in our persistence map
([`settings_map.h`](../../../include/inv/settings_map.h)). On ceaa-07xx the factory
getter serves a constant 0 (no RAM read), so no consumer is visible. The downstream effect (how a forced
discharge/charge command overrides the schedule gates) relates to the T15
charge/discharge gate work and is a hand-off.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | discharge/charge switch command | enum | 1 | 0 | no | low | no | low (served from `0x20009b20`, but every write is refused) | no | n/a (not served: constant 0 on ccaa-xx12xx) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 104 DischgChgSWCMD | Modbus PDF p.20 | `DischgChgSWCMD` | command, 0-2: 0 nothing, 1 switch discharging to charging, 2 switch charging to discharging |
|  | others | — | silent (no HMI/LCD field on any model; no manual, Lux or Monitor Center entry; the Monitor Center's `Forced Discharge` settings are HR 82-89) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 104 DischgChgSWCMD | Per the Modbus PDF, a one-shot command to flip the battery's power direction (0 none, 1 discharge→charge, 2 charge→discharge). No model shows it acting: the 12000XP and 6000XP serve a constant 0, and the 18kPV holds a value (0 at boot) but refuses every write. The effect is not traced. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| DischgChgSWCMD (HR 104) | name | `DischgChgSWCMD` (Modbus PDF p.20) | no HMI field | not mentioned (12000XP manual §14, §16) | low |
|  | values | 0 no action, 1 discharge→charge, 2 charge→discharge | — | — | low (Modbus PDF only; no value rendered or consumed) |
|  | served value | — | getter `sub_0801d48c` reads no RAM (`reads=[]`): **reads constant 0 on ceaa-07xx** | — | low |

### Trace evidence

- **Modbus end:** `tools/reg_ram_trace.py hr` → `HR104 boot=0 reads=[] probe->0x0000`. The T23 "match" (ours == factory == 0) is therefore a constant, not an idle state of a live command.
- No RAM backing was found, so no HMI or consumer can be traced from this register on this image.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 104 105 --writes --defaults`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 104 reads `0x20009b20` (0 at boot). Every write is refused with an exception (values 0-299, 256, 512 tried), so the command can't be sent over the dongle on this image. No LCD field carries it (no `51xx` settings VP reads `0x20009b20`). The 18kPV manual has no charge/discharge switch command; its `Forced discharge` and `AC Charge` settings (18kPV manual p.47-48) are other registers. So it stays **low**: served, but a write can't take effect, and only the Modbus PDF names it.

### Terminology / discrepancies

- The earlier note here called the non-zero values "forced discharge vs forced charge"; the Modbus PDF's wording is a direction *switch* (1 = discharge→charge, 2 = charge→discharge). The previous claim that the command is "consumed by the power-control path" is unproven on ceaa-07xx — the getter does not even store it.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **Whole-surface parity (T23):** HR 104 is read on both images and diffed in
  [`test_regsweep.py`](../../../tests/test_regsweep.py) — **match** (ours == factory ==
  0 idle). A behavioural test (command → forced power direction) needs the
  power-control consumer modelled (T15 follow-on), noted as a hand-off.

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 104 | DischgChgSWCMD | not served (constant, no RAM read) | `0` | silent |
