# IR 121-126 — generator telemetry

> **Dongle Modbus**, input register (func `0x04`, read-only). Authoritative. See the [index](registers.md).

| reg | name | unit | source | classification |
|---|---|---|---|---|
| IR 121 | GenVolt | 0.1 V | safety bank `+0x28` — **the VacS word** | **live mirror** (= IR 13) |
| IR 122 | GenFreq | 0.01 Hz | safety bank `+0x62` | live telemetry |
| IR 123 | GenPower | (Modbus PDF: 1 W) | `0x2000d70a` — **a free-running seconds counter** on ceaa-07xx | **not generator power** (see correction) |
| IR 124 | Egen_day | (Modbus PDF: 0.1 kWh) | `(0x2000db49 << 8) \| 0x2000db51` — two status bytes | **not an energy counter** |
| IR 125-126 | Egen_all L/H | (Modbus PDF: 0.1 kWh) | low / high half of the 32-bit ARM health/status word `0x2000d890` | **status word, not energy** |

The table above is the 12000XP (ceaa-07xx). **On the 18kPV, IR 124-126 are the generator energy** that the Modbus PDF describes: the integral of the GEN-port power on generator input or AC coupling ([18kPV](#18kpv)).

## Where the data comes from

**Generator voltage (IR 121): a live mirror of VacS (IR 13).** Both are served from
the *same* safety-bank word `+0x28` — the generator input shares the grid S-phase
sense on this image, so **IR 121 == IR 13**. Verified empirically (T26): feeding a
USART2 tag-2 frame carrying `grid_s` at frame `+0x23` makes IR 121 and IR 13 both read
the fed value on the factory image (`ceaa-07xx`), and our firmware now serves the same
mirror ([`safety_cpu.c`](../../../src/safety/safety_cpu.c) `PUT(IR_GEN_VOLT, +0x28)`).
This corrects the earlier "shared w/ VacS" note from an inference to a proven mirror.

**Generator frequency (IR 122): the safety bank** `+0x62`
([`docs/33`](../../33-usart2-telemetry-bank.md)).

> **Correction (provenance pass, getter disassembly):** on ceaa-07xx **IR 123-126 are
> not generator power/energy.** The getter `sub_0801deec` serves:
> - **IR 123** = `0x2000d70a` (`0x2000d6f0+0x1a`) raw; its only writer `sub_08018bc0`
>   increments it in lock-step with the ARM calendar's seconds byte `0x2000d850` — a
>   16-bit uptime-seconds counter (inferred from the code; since confirmed black-box on real hardware, see [Real-unit monitoring log](#real-unit-monitoring-log-12000xp)).
> - **IR 124** = `0x2000db49 << 8 | 0x2000db51`: high byte copied from a USART2
>   frame byte by the distributor `sub_08025ab8` (`0x08025f56`), low byte = the
>   config-flash writer's per-slot failure bits (`sub_0801ce32`, docs/23).
> - **IR 125 / IR 126** = low / high 16 bits of `0x2000d890`, the ARM health/request
>   word (bit 10 version-OK, bit 13 DSP-link health, bit 24 AC-First window active —
>   docs/25, docs/30). So IR 126 bit 8 *is* `d890` bit 24 served directly.
> The paragraph below records the earlier black-box view; its "persisted accumulator"
> reading of IR 125 is superseded — it is the low half of `d890`.

**Power/energy (IR 123/124/125): ARM-computed / accumulated**, *not* reachable through
telemetry ingest alone — on a quiescent image (no generator running) IR 123 (GenPower)
and IR 124 (Egen_day) read **0**, while IR 125 (Egen_all L) reads back the **persisted**
accumulator from config flash. A parity test for these needs the generator-charge path
active + the energy accumulator exercised (relate to the IR 28-59 energy counters and
T16 generator work) — a characterized hand-off, not yet a vectored test.

Note IR 126 doubles as a status word in ceaa-07xx (bit 8 = AC-First window active) — a
space/usage nuance flagged in [`docs/25`](../../25-modbus-register-spaces.md); on a
quiescent image IR 126 reads the `da3a` status mirror (e.g. `0x10`), **not** the
energy-high word, so do not assume IR 126 is purely generator energy for this image.
(Getter trace: IR 126 = `0x2000d890 >> 16`; the `da3a` bit-4 mirror docs/25 describes
is a parallel telemetry copy, not the word the IR 126 getter reads.)

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (12000XP); FAAB-1Bxx (18kPV, see [18kPV](#18kpv)).

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | 6000XP traced | 6000XP confidence | metadata source | 12000XP home | 18kPV home | 6000XP home |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IR 121 | GenVolt | Generator voltage | V | 0.1 | 1 | yes | very high (HMI `Vgen` 0.1 V + 12000XP manual p.50 + Modbus PDF p.11) | yes | very high (name: LCD `Vgen` + 18kPV manual v2.4.2 p.76 Data › Grid figure `Vgen` + Modbus PDF); very high (unit: LCD 0.1 V + 18kPV LCD Menu Map p.14 glossary `Vgen` in Vrms + Modbus PDF; was medium) | no | very high (ARM-parity rule A, kind 1: both `0x49` tag parsers store it from tag 2 `+0x23` (BE16) and both getters apply the same transform (`tools/tag49_map.py`); the 12000XP's rating carried over ([docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#4-rule-a-and-rule-b-results))); was: medium (6000XP manual p.38 LCD area 8 (grid/generator cycle) `Gen1 Voltage`/`Gen2 Voltage` (per leg; which leg or line IR 121 is, is not traced); served from u16 `0x20006aa0` raw; LCD trace: the area 8 Gen1/Gen2 V pages show IR 195/196, not this RAM, which no LCD page follows) | HMI trace | yes (area 6, generator V (generator branch)) | no | no (LCD trace: the area 8 Gen1/Gen2 V pages show IR 195/196, not this RAM) |
| IR 122 | GenFreq | Generator frequency | Hz | 0.01 | 2 (HMI shows 1) | yes | very high (HMI `Fgen` + 12000XP manual p.50 + Modbus PDF p.11; 0.01 Hz proven through the HMI's ÷10) | yes | very high (name: LCD `Fgen` + 18kPV manual v2.4.2 p.76 Data › Grid figure `Fgen` + Modbus PDF); very high (unit: LCD 0.01 Hz + 18kPV LCD Menu Map p.14 glossary `Fgen` in Hz + Modbus PDF; was medium) | yes | very high (LCD trace: area 8 (grid/generator) page 6 of 9; seeding `0x20006ac8` with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01); 6000XP manual p.38 LCD area 8 (grid/generator cycle) `Gen Hz`; served from u16 `0x20006ac8` raw; Modbus PDF agrees; `tools/seg6k.py`; 6000XP panel photo 1: `GEN` `0 Hz`, no decimal point at zero) | HMI trace | yes (area 6, generator Hz (generator branch)) | no | yes (area 8 (grid/generator), page 6; LCD traced) |
| IR 123 | GenPower | (Modbus PDF: generator power) — uptime seconds counter on 12000XP | s | 1 | 0 | no | conflict (meaning: a seconds counter, not the Modbus PDF's generator power, in every mode: emulated with grid, generator input and AC couple active; the 12000XP's generator power is IR 27 while IR 77 bit 0 = 1; no screen shows IR 123) | no | high (user override: publish IR 123 on the 18kPV, owner decision 2026-12; evidence alone: medium (name: LCD `Pgen` + Modbus PDF; unit: 1 W, the LCD's home grid-block power VP `503A` carries IR 123's value while the AC input is a generator, and that field renders whole `W` on the [panel photo](provenance.md#18kpv-panel-photo). and the AC-couple block shows the same number as whole `W` on the [second panel photo](provenance.md#18kpv-ac-couple-screenshot). The 18kPV manual is silent on a generator reading, so LCD only. Was conflict on the unit)) | no | low (Modbus PDF only: served from u16 `0x200070ca` raw; the 12000XP serves an uptime counter here, the Modbus PDF says generator power; the 6000XP's use is not traced) | firmware trace | no | yes (grid-block W, VP `503A`, while the AC input is a generator; `Pgen` W, VP `5056`, while AC couple is enabled) | no |
| IR 124 | Egen_day | (Modbus PDF: daily generator energy) — two status bytes on 12000XP | — | — | — | no | conflict (meaning: two status bytes) | no | high (Monitor Center Overview p.10 Energy Overview "AC couple/Generator" energy (Month view = per day); was medium: firmware trace, emulated: u16 `0x200084ee` is the day word of the 18kPV's Pgen integrator in `sub_0800e0e4`, 0.1 kWh steps; + Modbus PDF. VP `5057` not displayed by any LCD build; 18kPV manual silent. Was low) | no | low (Modbus PDF only: served from byte `0x20007469` + byte `0x2000749b`; the 12000XP serves status bytes here, the Modbus PDF says generator energy; the 6000XP's use is not traced) | firmware trace | no | no | no |
| IR 125 | Egen_all L | (Modbus PDF: total generator energy low) — ARM health word `d890` bits 0-15 | bitfield | — | — | no | conflict (meaning: health word) | no | high (Monitor Center Overview p.10 Energy Overview "AC couple/Generator" energy (Total); was medium: u32 `0x20008598`, the lifetime word of the same Pgen integrator; + Modbus PDF. VPs `5058`/`5059` not displayed. Was low) | no | low (Modbus PDF only: served from u32 `0x200071a8` low half; the 12000XP serves a health word here, the Modbus PDF says generator energy; the 6000XP's use is not traced) | firmware trace | no | no | no |
| IR 126 | Egen_all H | (Modbus PDF: total generator energy high) — `d890` bits 16-31; bit 8 = AC-First window active | bitfield | — | — | no | conflict (meaning: health word; bit 8: medium, black-box + firmware) | no | high (Monitor Center Overview p.10 Energy Overview "AC couple/Generator" energy (Total); was medium: as IR 125) | no | low (Modbus PDF only: served from u32 `0x200071a8` high half; the 12000XP serves a health word here, the Modbus PDF says generator energy; the 6000XP's use is not traced) | firmware trace | no | no | no |

### Labels & descriptions

| field | source | label | what it says (our words) |
|---|---|---|---|
| IR 121 GenVolt | Modbus PDF p.11 | `GenVolt` | generator voltage, 0.1 V |
|  | 12000XP HMI | `Vgen:` Data › Grid p1; overview area 6 (generator branch) | 0.1 V, 1 dp |
|  | 12000XP manual p.50 (Fig 14.9), p.44 | `Vgen` | generator voltage |
|  | 18kPV LCD | `Vgen` Data › Grid (p14) | 0.1 V, 1 dp |
|  | 18kPV manual v2.4.2 p.76 (Data › Grid figure); LCD Menu Map p.14 | `Vgen` | generator L1-L2 voltage, Vrms |
|  | 6000XP manual p.38 (LCD area 8) | `Gen1 Voltage` / `Gen2 Voltage` | per-leg generator voltages in the grid/generator cycle (not this RAM on the LCD) |
|  | Lux SNA-US 12K manual PDF page 33 (12000XP) | Grid (1) page | lists generator voltage |
|  | Monitor Center Overview p.12 (Data › Chart, Gen Side) | `GenVolt(V)` | voltage of the generator connected to the inverter |
| IR 122 GenFreq | Modbus PDF p.11 | `GenFreq` | generator frequency, 0.01 Hz |
|  | 12000XP HMI | `Fgen:` Data › Grid p1; overview area 6 | Data tab truncates to 0.1 Hz, overview rounds |
|  | 12000XP manual p.50 (Fig 14.9) | `Fgen` | generator frequency |
|  | 18kPV LCD | `Fgen` Data › Grid (p14) | 0.01 Hz, 2 dp |
|  | 18kPV manual v2.4.2 p.76; LCD Menu Map p.14 | `Fgen` | generator frequency in Hz |
|  | 6000XP LCD | area 8 page 6 of 9 | 0.1 Hz shown |
|  | 6000XP manual p.38 (LCD area 8) | `Gen Hz` | generator frequency |
|  | Lux SNA-US 12K manual PDF page 33 (12000XP) | Grid (1) page | lists generator frequency |
|  | Monitor Center Overview p.12 (Data › Chart, Gen Side) | `GenFreq(Hz)` | frequency of the generator connected to the inverter |
| IR 123 GenPower | Modbus PDF p.11 | `GenPower` | generator power, W |
|  | 18kPV LCD | `Pgen` Data › Grid (p14); home grid-block W (generator input); home `Pgen` W (AC couple on) | whole W on the home page |
|  | 12000XP manual p.44 | area 6 generator input power | that figure is IR 27's word, not IR 123 |
|  | Monitor Center Overview p.12 (Data › Chart, Gen Side); p.10 (Input & Output Power) | `GenPower(W)`; `AC Couple/Generator` | power drawn from the generator; a power curve for AC couple / generator |
| IR 124 Egen_day | Modbus PDF p.11 | `Egen_day` | generator energy today, 0.1 kWh |
|  | Monitor Center Overview p.10 (Energy Overview, Month view) | `AC couple/Generator` | per-day AC-couple/generator energy |
| IR 125-126 Egen_all L/H | Modbus PDF p.11 | `Egen_all L` / `Egen_all H` | lifetime generator energy, low / high word, 0.1 kWh |
|  | Monitor Center Overview p.10 (Energy Overview, Total) | `AC couple/Generator` | lifetime AC-couple/generator energy |
|  | others | — | silent (no LCD build or EG4 manual shows a generator energy) |

| field | description | vs Monitor Center |
|---|---|---|
| IR 121 GenVolt | Generator-port voltage, 0.1 V. On the 12000XP it is the same word as IR 13 (VacS): the generator input shares the S-phase sense. | adds: scale; the IR 13 mirror on the 12000XP |
| IR 122 GenFreq | Generator frequency, 0.01 Hz (served raw; LCDs show it at 0.1 Hz or 0.01 Hz). | adds: scale |
| IR 123 GenPower | 18kPV: GEN-port power in whole W, the generator's power on generator input and the AC-coupled power while AC couple is on (which of the two the RAM carries in mixed cases is not proven). 12000XP: a free-running uptime-seconds counter, not power (its generator power is IR 27 while IR 77 bit 0 = 1). 6000XP: not traced. | narrows: holds on the 18kPV only; corrects it for the 12000XP |
| IR 124 Egen_day | 18kPV: today's GEN-port energy in 0.1 kWh, counted while a generator is the AC input or AC coupling is engaged, above 100 W. 12000XP: two status bytes, not energy. 6000XP: not traced. | narrows: 18kPV only; adds: the gates. That the Monitor Center chart reads this register is not traced |
| IR 125 Egen_all L | 18kPV: low word of the lifetime GEN-port energy, 0.1 kWh (same integrator as IR 124). 12000XP: low half of the ARM health word `d890`. 6000XP: not traced. | narrows: 18kPV only |
| IR 126 Egen_all H | 18kPV: high word of the lifetime GEN-port energy. 12000XP: high half of `d890`; bit 8 = AC-First window active. 6000XP: not traced. | narrows: 18kPV only |

### Per-source detail

| field | attribute | Modbus PDF | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|---|
| GenVolt (IR 121) | name | `GenVolt`, generator voltage (Modbus PDF p.11) | `Vgen:` Data › Grid p1 row 3; overview area (6) voltage under the generator icon (IR 77 bit 0 = 1) | `Vgen` generator voltage (12000XP manual p.50, Fig 14.9); area 6 (12000XP manual p.44) | very high |
|  | unit / scale | 0.1 V | 0.1 V, 1 dp on both (`237.8V`) | V | very high |
| GenFreq (IR 122) | name | `GenFreq`, generator frequency (Modbus PDF p.11) | `Fgen:` Data › Grid p1 row 3 (right); overview area (6) frequency in the generator branch | `Fgen` generator frequency (12000XP manual p.50, Fig 14.9) | very high |
|  | unit / scale | 0.01 Hz | register raw 0.01 Hz; Data tab RAM ÷10 **truncated** (`5987 → 59.8Hz`); overview `(RAM+5)/10` **rounded** (`59.9Hz`) | Hz | very high |
| GenPower (IR 123) | name / unit | `GenPower`, W (Modbus PDF p.11) | not rendered; the overview's generator-branch power is **IR 27's word** (`0x2000d118`), not this one | "generator … input power" in area 6 (12000XP manual p.44) — that is Pimport's word | conflict |
| Egen_day (IR 124) | name / unit | 0.1 kWh (Modbus PDF p.11) | not rendered (Grid p2 lists no Egen rows) | not mentioned | conflict |
| Egen_all (IR 125/126) | name / unit | 0.1 kWh, 32-bit L/H (Modbus PDF p.11) | not rendered | not mentioned | conflict |

### Trace evidence

- **Modbus end:** IR getter `sub_0801deec` cases at `0x0801e9b8…0x0801e9f4`: 121 = `[0x2000ce5c+0x28]` (`0x2000ce84`, same word as IR 13); 122 = `[+0x62]` (`0x2000cebe`); 123 = `[0x2000d6f0+0x1a]`; 124 = `db49<<8 | db51`; 125 = `u32 [0x2000d890]` truncated to 16 bits; 126 = `[0x2000d890] >> 16`.
- **HMI end:** Grid-tab rows `Vgen:` ← `0x2000ce84` raw (fmt 0), `Fgen:` ← `0x2000cebe` ÷10 (fmt 10). Overview `sub_0800b51c` generator branch (IR 77 bit 0 set) prints `+0x28` / `(+0x62 + 5)/10`.
- **Render check** (seeds injected at draw entry): `ce84=2378`, `cebe=5987` → `Vgen: 237.8V`, `Fgen: 59.8Hz`; overview with `d0e6=1` → generator icon, `59.9Hz`, `237.8V`.

- **IR 123 is the same counter in every mode (emulated getter, 2026-12).** `sub_0801deec(123)` was called with
  `0x2000d70a` seeded to 0x1111 and 0x2222 under four states: default; AC input = generator (`d0e6` = 0x21);
  AC Couple active (`d0e6` = 0x24, IR 153 = 5555); generator with import power seeded. IR 123 returned the seeded
  counter every time, and the getter reads no mode byte (`reg_ram_trace.py`: `reads=[0x2000d70a]`). So on the
  12000XP there is no mode in which IR 123 becomes generator power. The generator's power comes out through
  **IR 27** (Ptouser), which the overview prints in its generator branch (IR 77 bit 0 = 1).

### 18kPV

> Image `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py ir 121 127`; method and rating scale in [provenance.md](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence).

| reg | RAM (hop 1) | VP (hop 2) | LCD (hop 3) |
|---|---|---|---|
| IR 121 | u16 `0x200099f0` | `5054` (= reg) | Data › Grid (p14) `Vgen`, u16 4.1 digits `V` |
| IR 122 | u16 `0x20009a04` | `5055` (= reg) | p14 `Fgen`, 4.2 `Hz` |
| IR 123 | u32 `0x20009858` ÷ 10 | `5056` via a gated copy (below) | p14 `Pgen`, u16 4.1 `kW`; also home (p8) @392,117 |
| IR 124 | u16 `0x200084ee` | `5057` | not displayed (none of the 8 LCD builds places `5057`-`5059`) |
| IR 125/126 | u32 `0x20008598` (L/H) | `5059`/`5058` | not displayed |

- **IR 121/122 rating (medium):** both LCD traces are complete (same value at both ends; `Vgen`
  0.1 V 1 dp, `Fgen` 0.01 Hz 2 dp), and the Modbus PDF agrees. The **18kPV manual is silent**:
  it has no Data pages (its §9.2 LCD chapter, 18kPV manual pp.46-52, shows only the home screen
  and the settings pages), and the generator chapter (§7.4, 18kPV manual p.27) and the
  Generator settings (18kPV manual p.49) give charge and power-rating settings, not a
  displayed generator voltage or frequency. One rating signal → medium, untraced.
- **IR 123 and the LCD's `Pgen` (new this pass; corrects "not the RAM the LCD's `Pgen` shows"):**
  the shadow filler `sub_08033d4c` (`0x08034c90`-`0x08034d04`) builds VP `5056` this way:
  1. If HR 179 bit 11 (settings byte `0x200089b7` bit 3, the LCD's Basic › `AC couple`
     checkbox, see [`HR176_180`](HR176_180-power-caps-fans-FunctionEn2.md)) is set, it copies
     u32 `0x20009858` (IR 123's RAM) into `0x200098b8`. Otherwise it writes 0 there.
  2. A value below 1350 (135.0 W) is zeroed.
  3. VP `5056` = `0x200098b8` ÷ 10, the same transform as IR 123.

  Seeded through the filler and then the serializer (`0x20009858` = 54321): with the gate set,
  IR 123 = VP `5056` = IR 153 = 5432; with it clear, IR 123 = 5432, VP `5056` = 0. 1349 → VP 0 and
  IR 123 = 134; 1350 → both 135. A negative source zeroes the VP, and IR 123 serves the low word
  (`0xFE0C` for −5000). So `Pgen` on the LCD is IR 123's value, shown only while AC couple is enabled.
  The same RAM `0x20009858` is a term of the 18kPV's load equations: IR 170 uses it on generator
  input, and IR 114 adds it on generator input or while AC coupling is engaged (static trace, [IR 153-235 › Load power on the 18kPV](IR153_235-beyond-spec.md#load-power-on-the-18kpv-ir-170-ir-114--static-trace)).
  The RAM has no constant-base writer (`tools/ramxref.py`), like the PV powers just after
  it (`0x20009860`), which arrive in a received telemetry frame.
- **IR 123 rating: medium on evidence** (was conflict on the unit), **high by owner override** (below). The meaning (generator / GEN-port power) has the LCD
  `Pgen` label and the Modbus PDF, but the 18kPV manual has no Data pages, and neither its home-screen figure
  (p.30) nor its home-screen text (p.47; v2.4.2 and v2.1 say the same) mentions a generator reading:
  medium for the name. The **unit** was the open `Pgen` case of [`docs/31` Q16](../../31-factory-quirks.md).
  The generator-mode home page settles it (next bullet): 1 W, rated on the LCD alone, so medium too.
- **The home page in generator mode (emulated, 2026-12).** The shadow filler `sub_08033d4c` was run with the
  grid and generator RAM seeded (`0x200099ee` = 2376, `0x20009a02` = 4999, `0x200099f0` = 2401,
  `0x20009a04` = 6002, `0x20009858` = 54321) and the AC-input byte `0x20009b25` (IR 77 bit 0) set to 0, then 1:

  | AC input | grid icon `5031` | grid V `5034` | grid Hz `5035` | grid-block W `503A` | `Pgen` `5056` |
  |---|---|---|---|---|---|
  | grid (0) | 0 (pylon) | 2376 | 4999 | Ptogrid + Ptouser | 0, or IR 123 while AC couple is enabled |
  | generator (1) | 1 (generator) | 0 | 0 | **5432 = IR 123** | as above |

  So with a generator on the GEN port the 18kPV home page swaps the pylon for the generator icon, blanks the
  grid voltage and frequency (it doesn't show IR 121/122 in their place), and prints the generator power in the
  grid block's power field. That field is VP `503A`, the one the [panel photo](provenance.md#18kpv-panel-photo)
  shows as `10527W`: whole watts, no decimal. IR 123 carries the same number (RAM ÷ 10), so it is 1 W. The
  `Pgen` VP `5056` (the AC-couple case) carries the same number again (IR 153), and a
  [second panel photo](provenance.md#18kpv-ac-couple-screenshot) shows it as whole `W` too (`1407W`, [IR 153-235](IR153_235-beyond-spec.md#the-ac-couple-block-on-the-18kpv-home-page-screenshot--lcd-files-2026-12)).
- **Owner override (2026-12): IR 123 is high on the 18kPV, to publish it.** Evidence alone stays medium, as above. Script: seed and call as
  `tools/dwin_vp_trace.py`'s `run()` does.
- **IR 124-126 are the generator energy, as the Modbus PDF says** (2026-12; **corrects** the earlier "generator energy is not supported" note). The words sit inside the grid-import block `0x200084ec`, but they belong to a separate integrator that shares the block. The energy routine `sub_0800e0e4` (`0x0800e424`-`0x0800e4ba`) adds Pgen (`0x20009858`, IR 123's RAM) into the accumulator `+0xa8`. Each 0.1 kWh step increments u16 `+0x02` (IR 124) and u32 `+0xac` (IR 125/126). It integrates only while the AC input is a generator (`0x20009b25` = 1, IR 77 bit 0) **or** `0x200098dc` bit 6 (AC coupling engaged) or bit 7 is set, and only while Pgen is above 100 W. Emulated: one call with the accumulator one tick short of the step moves IR 124 and IR 125 by 1 for Pgen = 500 W under each of the three gates. It doesn't move them with every gate clear, or at 90 W. The table is in [IR 28-59 › How the 18kPV counters accumulate](IR028_059-energy-counters.md#how-the-18kpv-counters-accumulate-static-trace--emulated-2026-12). No LCD build shows them, and the 18kPV manual doesn't mention a generator energy, so the rating is **medium** (firmware + Modbus PDF).
  So on the 18kPV the GEN-port energy is counted in **both** cases that route power through the GEN port: a generator, and AC coupling. A downstream load energy can use it (or IR 171-173, the inverter's own load energy) rather than integrating IR 123 itself.
- **12000XP difference:** on the 12000XP the same registers carry a counter and health words.

**Older 18kPV manual revisions** ([provenance.md](provenance.md#older-18kpv-manual-revisions)): their Data › Grid figure (18kPV manual v2.4.2 p.76; also v2.1 p.81, v1.3.0 p.57) labels `Vgen` and `Fgen` (row 3) in the same place as LCD p14. With the Modbus PDF, IR 121/122 **names are very high** (were medium). The figure shows no value and no revision's text gives a generator voltage or frequency reading, so the **units stay medium** (LCD only). Not 18kPV-traced. The older figure has no `Pgen` beside `Pload` (V18's p14 does), so it is no evidence for IR 153; that row is unchanged.

- **18kPV LCD Menu Map (2026-12):** the 18kPV manual links this map from its p.52 QR code, and it counts as part of the manual ([provenance.md](provenance.md#the-18kpv-lcd-menu-map)). Its glossary covers IR 121 `Vgen` in Vrms and IR 122 `Fgen` in Hz, p.14. With the LCD and the Modbus PDF, those units are now **very high** (were medium: no manual figure showed a value).

### Real-unit monitoring log (12000XP)

> Source: [real-unit monitoring log](provenance.md#real-unit-monitoring-log). It covers one day,
> 279 samples about 242 s apart, on a unit with no generator. Raw words are the server's
> `genPower` / `eGenDay` / `eGenAll` columns with the Modbus PDF scaling undone. This is
> black-box evidence: it doesn't change the ratings above.

It confirms the getter-trace correction: on a real 12000XP, IR 123-126 aren't generator power or energy.

- ✅ **IR 123 is an uptime-seconds counter.** It changes on every sample. Each step equals
  the wall-clock gap between samples within ±2 s (the server's timestamp jitter); that held for
  all 278 gaps. It wraps at 65536 partway through the day. This upgrades the trace's
  "inferred from the code; not black-box timed" to **black-box timed on real hardware**.
- ✅ **IR 124 is two status bytes, not an energy count.** The low byte (config-flash writer
  per-slot failure bits) is `0x00` all day. The high byte (USART2 frame byte) takes three
  values: `0x05` on-grid, `0x09` from soon after the battery reached 100%, and `0x07` once the
  unit went off-grid. Its meaning is still open.
- ✅ **IR 125 is the low half of `0x2000d890`.** It reads `0x3CC1` all day (bits 0, 6, 7 and
  10-13). Bit 10 (version OK) and bit 13 (DSP-link health) are set, as expected on a healthy unit.
- ✅ **IR 126 is the high half of `d890`, a status word.** On this unit, bits 2 and 4 are always
  set (`0x0010` is the quiescent value the emulator shows). Bit 8 (AC-First active, `d890`
  bit 24) is set from the first sample, just after midnight, until 16:57. It is clear from
  17:01, the sample where the unit went off-grid. Two more bits move, but their meaning is
  **inferred only** (one day, no trace):

  | IR 126 | from | what changed on the unit |
  |---|---|---|
  | `0x0114` (bits 2, 4, 8) | 00:01 | on-grid, idle battery, SOC 88% |
  | `0x0194` (+ bit 7) | 09:01 | AC charging begins (Prec about 5.6 kW) |
  | `0x01D4` (+ bit 6) | 09:37 | AC charging stopped: SOC reached 100% |
  | `0x0054` (bits 7 and 8 cleared) | 17:01 | unit switched to off-grid, though grid voltage stayed present |

  Bit 7 stays set after charging stopped at 09:37 and clears together with bit 8 at 17:00. So it
  tracks a window more than the charging itself, maybe the AC-charge time window (HR 68-73). Bit 6
  looks like a battery-full / charge-complete flag. Both need the HR 68-73 / HR 152-157 settings
  (not in the log) and a trace to settle.

### Terminology / discrepancies

- Modbus PDF `GenVolt`/`GenFreq` = HMI/LCD `Vgen`/`Fgen` = 12000XP manual "generator voltage/frequency".
- IR 121 duplicates IR 13 (Modbus PDF `VacS`) on the 12000XP; see [IR012_014](IR012_014-VacR_VacS_VacT.md).
- **IR 123-126 (12000XP):** the Modbus PDF's generator power/energy meanings do not hold on ceaa-07xx; do not publish them as W / kWh for the 12000XP. Generator power drawn shows up in IR 27 (`Ptouser`) while IR 77 bit 0 = 1.
- **IR 123 (18kPV):** Modbus PDF `GenPower` vs LCD `Pgen`. Same meaning, but the LCD shows it only with AC couple enabled. On the 18kPV, AC-coupled PV enters through the GEN port (18kPV manual p.28). That fits, but which of generator or AC-coupled input the RAM carries is not proven.

### Monitor Center (2026-12)

Raised from medium to high under the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) (owner decision, 2026-12): a concept a Monitor Center document defines, expands on or mentions raises a medium field to high. The per-source tables above predate it.

- **IR 124** `Egen_day`, 18kPV: Monitor Center Overview p.10 Energy Overview "AC couple/Generator" energy (Month view = per day).
- **IR 125** `Egen_all L`, 18kPV: Monitor Center Overview p.10 Energy Overview "AC couple/Generator" energy (Total).
- **IR 126** `Egen_all H`, 18kPV: Monitor Center Overview p.10 Energy Overview "AC couple/Generator" energy (Total).

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **IR 124-126 on the 18kPV (no test yet):** the Egen gates are reproduced by `tools/emu18k_power.py steps`.
- **IR 122 (Fgen):** safety-CPU telemetry — [`arm_sim_contract.py`](../../../tests/arm_sim_contract.py) `SAFETY_TELEMETRY` (`gen_freq`), asserted by `test_safety_cpu_telemetry_reaches_modbus`.
- **IR 126 bit 8 (AC-First active):** [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_modbus_acfirst_window_tracks_rtc` — the only externally observable AC-First signal, swept across the window edges vs the RTC.
- **IR 121 (Vgen):** the live mirror of IR 13 — [`test_arm_sim.py`](../../../tests/test_arm_sim.py) `test_gen_volt_mirrors_grid_s` feeds a USART2 tag-2 frame and asserts IR 121 == IR 13 == the fed grid_s, on **both** images (factory oracle + ours).
- **IR 123 / 124 / 125 (Modbus PDF GenPower, Egen day/all; on ceaa-07xx a seconds counter, two status bytes, and the low half of `d890`):** _no focused test; a parity test should target the real sources named in the correction above — test welcome._

### 6000XP serving (ccaa-xx12xx)

> Generated with the 6000XP columns (2026-12) from an emulated read of every register through the
> 6000XP's own Modbus code (`tools/reg_ram_trace.py`: IR getter `sub_08035088`, HR getter `sub_0803468c`,
> and the func-03/04 handler `sub_0803604c` for the ranges it serves itself) on `ccaa-xx12xx_comm_250806`.
> Rows the emulated segment LCD shows (`tools/seg6k.py`) are listed under **LCD trace** below and rated
> from it and the manual v1.7.3; every other rating rests on the manual and this read. The **code default** is the value an emulated boot serves with a blank config store, not
> necessarily what a shipped unit holds. Method: [provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home).

| reg | field | served from (6000XP RAM) | code default | 6000XP manual |
|---|---|---|---|---|
| IR 121 | GenVolt | u16 `0x20006aa0` raw | — | p.38 LCD area 8 (grid/generator cycle) `Gen1 Voltage`/`Gen2 Voltage` (per leg; which leg or line IR 121 is, is not traced) |
| IR 122 | GenFreq | u16 `0x20006ac8` raw | — | p.38 LCD area 8 (grid/generator cycle) `Gen Hz` |
| IR 123 | GenPower | u16 `0x200070ca` raw | — | the 12000XP serves an uptime counter here, the Modbus PDF says generator power; the 6000XP's use is not traced |
| IR 124 | Egen_day | byte `0x20007469` + byte `0x2000749b` | — | the 12000XP serves status bytes here, the Modbus PDF says generator energy; the 6000XP's use is not traced |
| IR 125 | Egen_all L | u32 `0x200071a8` low half | — | the 12000XP serves a health word here, the Modbus PDF says generator energy; the 6000XP's use is not traced |
| IR 126 | Egen_all H | u32 `0x200071a8` high half | — | the 12000XP serves a health word here, the Modbus PDF says generator energy; the 6000XP's use is not traced |

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas):

| reg | field | LCD trace |
|---|---|---|
| IR 122 | GenFreq | area 8 (grid/generator) page 6 of 9; seeding `0x20006ac8` with 456/5678/271 shows 4.6/56.8/2.7 (= register × 0.01) |
