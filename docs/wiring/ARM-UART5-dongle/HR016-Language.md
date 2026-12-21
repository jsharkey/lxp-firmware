# HR 16 — Language

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

| reg | name | range |
|---|---|---|
| HR 16 | Language | 0 English, 1 German |

## Side-effects of writing

**Local HMI string set** on the front-panel display. Persisted to config flash;
no inter-processor effect. (Panel: [`docs/wiring/ARM-LCD`](../../wiring/ARM-LCD-panel.md).)

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image); 18kPV columns: FAAB-1Bxx, see [18kPV](#18kpv).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| HR 16 | Language | Language (0 English, 1 German) | enum | 1 | 0 | no | low (Modbus PDF only; stored but no visible effect, 12000XP manual silent) | no | medium (firmware trace + Modbus PDF: byte `0x200088fb`, accepts 0-1; no LCD variable, 18kPV manual silent) | no | low (Modbus PDF only: served from byte `0x200063bb` raw; 6000XP manual silent; writes (`tools/write6k.py`): every value is refused (exception 2, illegal address: not writable)) | EG4-18KPV-12LV-Modbus-Protocol.pdf | — | — | — |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 16 Language | Modbus PDF p.14 | `Language` | 0 English, 1 German; range 0-1 |
|  | others | — | silent (no panel item or manual entry on any model; the web pages' own language switch in the 6000XP manuals is not this) |

| field | description | vs Monitor Center |
|---|---|---|
| HR 16 Language | Display-language code, per the Modbus PDF 0 English / 1 German. Stored and served, but no panel reads it (12000XP default 1 on an English-only panel), so the value names are unproven. Writes: the 18kPV takes 0-1 and the 6000XP refuses every write; the 12000XP boot check keeps 0-5. | — (silent) |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| Language (HR 16) | name | `Language` (Modbus PDF p.14) | no Language item on any 12000XP screen | not mentioned | low |
|  | values | 0 English, 1 German; range 0-1 (Modbus PDF p.14) | no effect found: the HMI picks option text through its own index (`0x200006e4`), for which `tools/ramxref.py` finds no constant-base writer at all (so no copy from `0x2000c86b`), and both language slots of every option table hold the same English strings | — | low |
|  | default / range held | — | — | — | medium (firmware: default 1; boot sanitiser maps ≥ 6 to 1, so 0-5 survive) |

### Trace evidence

- **Modbus end:** holding getter case 16 reads the byte `0x2000c86b` (raw).
- **Firmware:** only three functions touch it: defaults `sub_0801319a` (stores **1**), boot sanitiser `sub_08013808` (≥ 6 → 1) and the Modbus getter (the write path stores it by indexed addressing, which the xref tool does not resolve). No HMI reader.
- **HMI end:** the option tables (e.g. `PV Input Mode`, `Normal/Standby`) are indexed `table + lang*8` with `lang = byte 0x200006e4`; both entries point at the same English strings.

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 16 17`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

HR 16 is stored at `0x200088fb`. It accepts 0 and 1 and refuses 2 and above, which matches the Modbus PDF's two languages. No VP carries it (`dwin_vp_trace.py --settings` lists no reader of `0x200088fb`), and the DWIN pages appear to change language locally, so hop 3 isn't traced. The 18kPV manual has no language setting (searched language, English, German, Deutsch): it stays **medium** (firmware + Modbus PDF).

### Terminology / discrepancies

- **Unproven value names:** the Modbus PDF says 1 = German, yet the factory default is 1 and the panel is English only. On the 12000XP this register is stored and served but has no visible effect; treat the value names as unproven.
- The 12000XP firmware keeps values up to 5, wider than the Modbus PDF's 0-1. (This is firmware against the Modbus PDF, with no HMI or manual signal either way, so it isn't rated a conflict.)

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

_No automated test exercises this register yet — a focused test is welcome._

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> No row here is shown on the emulated segment LCD (`tools/seg6k.py`), so each rating rests on the
> 6000XP manual v1.7.3 and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| HR 16 | Language | byte `0x200063bb` raw | `1` | silent |
