# The dongle Modbus register surface — authoritative map

**This directory is the source of truth for the external "dongle" Modbus
registers** — the register interface the EG4 datalogger polls over RS-485. The
facts are explained by subject in [`topics/`](topics/README.md), and the full spec surface is
indexed below by number. When a numbered analysis doc (`docs/NN`)
and a file here disagree about a dongle register, **the file here wins**.

Spec source: the **EG4 18kPV-12LV Modbus RTU Protocol** PDF (the 18kPV superset;
the 12000XP is a subset — see "Variant" below). Our committed machine-readable
map is [`include/inv/modbus_map.h`](../../../include/inv/modbus_map.h).

## Scope — this is ONLY the dongle surface

There are **four** EG4-Modbus-*family* links in this system. They share the
frame shape (`addr func … CRC-16/0xA001`) but are **different wires with
different framing**, and only the first is in scope here:

| link | wire | framing | documented in |
|---|---|---|---|
| **Dongle Modbus** ← *this tree* | ARM **USART3** on the 12000XP, external RS-485 ([why the directory says UART5](README.md#which-port-is-it)) | **little-endian**, 10-byte **SN**, func `03/04/06/10`; ARM = **slave** | [`docs/wiring/ARM-UART5`](README.md), [`docs/04`](../../04-modbus.md) |
| ARM↔DSP control | internal TTL; our notes called it USART3, which is the dongle's port ([correction](../README.md)) | **big-endian**, SN-less, **type-1 block** (not register-addressed) + `0x21/22/23` bootloader | [`docs/wiring/ARM-USART3`](../ARM-USART3-DSP/README.md) |
| safety CPU→ARM | ARM **USART2**, internal RS-485 | big-endian type-1 telemetry bank | [`docs/wiring/ARM-USART2`](../ARM-USART2-safety.md) |
| MPPT→DSP | MPPT **USART1**, internal | big-endian, `0x42` SOF | [`docs/wiring/MPPT-USART1`](../MPPT-USART1-DSP.md) |

So when a file here says an **input** register's data is *"relayed from the
USART2 bank"* or *"from the BMS over CAN1"*, that describes where the ARM got the
number **before** it re-exports it to the dongle — it does **not** mean the
dongle reads those internal links. And when a **holding** register's side-effect
is *"pushed to the DSP"*, that is the ARM forwarding a setting on a
**different** wire after the dongle writes it here. Keep the four links distinct.

## Dongle framing & encoding (from the spec)

- **RS-485, 19200 bps, 8N1**, on the 12000XP's USART3 as in the spec. (Earlier notes said 9600: that is UART5, the
  battery's port.)
- Function codes: `0x03` read holding, `0x04` read input, `0x06` write single holding, `0x10` write multiple holding.
  The spec allows `0x10` only for the serial number and time, but the factory firmware may take it for ordinary settings too.
- **How each model really answers** (addresses, serial number, limits, errors): [`protocol.md`](generated/protocol.md). What
  reads and writes do besides their value: [`behavior.md`](generated/behavior.md).
- **10-byte ASCII serial number** `SN[0..9]` immediately after the function code
  in every frame.
- **16-bit value: byte order reversed** — bytes `0x01 0x02` → value `0x0201`.
- **32-bit value (reg pair): word order reversed AND bytes within each word
  reversed** — `0x01 0x02 0x03 0x04` → `0x04030201`. "L/H" pairs below form one
  32-bit value.
- **Min polling period 1 s.** The spec also limits a query to 40 registers inside one group (`0-39`, `40-79`, …). The factory
  firmware doesn't: the 12000XP answers up to 127 registers from any start, and the vendor's own dongle reads 127 at a time.

## Register spaces — the "126 trap"

The function code selects an **independent number line**. `0x04` = **input**
(read-only telemetry); `0x03/0x06/0x10` = **holding** (read/write settings). The
same number is unrelated across spaces — e.g. **IR 126** = generator-energy high
word (and in ceaa-07xx a status word, bit 8 = AC-First active), while **HR
126-131** = the OptimalChg_DisChg time table. Always say `IR` or `HR`. Likewise
**IR 113** (parallel info) ≠ **HR 113** (SetComposedPhase).

## Variant

The spec is the **18kPV** superset. On the **12000XP** (`ceaa`, 2-MPPT,
non-hybrid): PV3 items (IR 3/9/30/44-45) are inactive, and some hybrid-only
items read 0. Register *meanings* come from the spec; where the ceaa-07xx factory
getter disagrees with the superset label, the topic file flags it (the
clearest case is IR 90-94, see [`docs/33`](../../33-usart2-telemetry-bank.md)).

**The GridBOSS** (`IAAB`) isn't an inverter variant. It keeps most of the inverters' holding registers, but its input registers
and some settings reuse the same numbers for other things ([`docs/62`](../../62-gridboss-iaab.md)). ⚠️ **The index below is for
inverters.** GridBOSS meanings are in the `gridboss-` files, and in the `## GridBOSS` section of a file whose registers mean the same on
both ([layout](provenance.md#gridboss-files)). [`fields-gridboss.md`](fields-gridboss.md) lists what is documented so far and what isn't.

| GridBOSS register | name | doc |
|---|---|---|
| HR 20, HR 2002, IR 131 | SmartPortMode | [→](topics/gridboss-smart-ports.md) |
| IR 1-25 | grid, UPS and generator voltages; currents of every port | [→](topics/gridboss-voltages-powers.md) |
| IR 26-41 | powers of every port, by leg | [→](topics/gridboss-voltages-powers.md) |
| IR 42-117 | energy counters, today and lifetime, both legs together | [→](topics/gridboss-energy.md) |
| IR 0, IR 120-130 | fault and warning bits, selected source, PLL, grid and generator frequency; IR 0, 120 and 121 are always 0 | [→](topics/gridboss-status.md) |
| HR 0-16, HR 21 | as on the inverters: model code, serial number, `IAAB`, version, resets, clock, address. ⚠️ HR 21 does nothing | in each file's `## GridBOSS` |
| HR 22-223 | the inverters' settings block. Live here: HR 24, 29-53, 110 bit 2, 170, 177, 179 bits 5, 9 and 10, 194-198, 203, 205 ([list](../../62-gridboss-iaab.md#which-shared-settings-does-the-gridboss-use)); the rest does nothing | in each file's `## GridBOSS` |
| HR 98, 111, 117, 122, 123 | leftovers no inverter file names | [→](topics/gridboss-service.md) |
| HR 17-19 | service flag, factory test, device type 50 | [→](topics/gridboss-service.md) |
| HR 224-322, HR 2003-2100 | smart-port thresholds and time windows, port enables, generator timing, busbar rating | [→](topics/gridboss-smart-ports.md) |
| HR 2000-2001, HR 2101-2107 | what a smart load is based on, busbar switch, load shedding by total power | [→](topics/gridboss-smart-ports.md) |
| HR 4097-4137, HR 4500-4509 | calibration gains, manual relay control. ⚠️ Don't write | [→](topics/gridboss-service.md) |
| IR 500-599 | relay states, battery SOC and voltage, PV power, trip counters; ⚠️ IR 555 and up are one higher on IAAB-13, and IAAB-11 has the data at IR 132-166 ([by firmware](generated/by-firmware.md)) | [→](topics/gridboss-status.md) |

## Confidence and the combined field table

Every topic file has the same sections ([layout](provenance.md#by-model-layout)): the fields, one section per
inverter model (units, confidence, where the value lives and why it is rated so), then the evidence, tests and history. The method,
rating scale and what counts as *traced* are in [`provenance.md`](provenance.md).
The 12000XP, the 18kPV, the 6000XP and the XR 60 are rated **separately**. The 18kPV's HMI is a DWIN smart LCD, traced in three hops
([`docs/49`](../../49-18kpv-dwin-hmi.md)). The 6000XP's segment LCD is emulated (`tools/seg6k.py`):
fields and settings it shows are traced against its manual; the rest rest on the manual and an emulated
register read. They reach high only where the firmware matches the 12000XP's or EG4 Connect lists them ([provenance.md](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)).
The XR 60 has no LCD, so it is rated on its firmware, its manual, EG4 Connect and the Monitor Center, and tops out at high
([provenance.md](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).
Every file's field and model tables are collected into **[`fields.md`](fields.md)**
(generated by `tools/dongle_fields.py`): one row per field with name, unit,
scale, decimals, traced, confidence and metadata source. That is the table to
apply to downstream register maps. The notes below give the headline only.

The tables come from structured data ([`data/`](data/README.md)). From the same data,
[`by-register.md`](generated/by-register.md) shows every number across the devices, [`by-field.md`](generated/by-field.md)
where each device keeps a field, [`by-firmware.md`](generated/by-firmware.md) what differs on other firmware versions, [`settings.md`](generated/settings.md) the ranges, options and linked limits,
and [`fault-codes.md`](generated/fault-codes.md) what each fault and warning bit means.

## Write order (for a holding-register writer)

Some holding registers are checked against others when written (a minimum may not pass its
maximum, a value is refused until a feature bit enables it), and some writes rewrite other
registers (battery type, grid standard and system type load presets). **[`write-order.md`](write-order.md)**
groups every HR into write *tranches* per model: write lower tranches first, and inside a
coupled-limit group raise from the top down and lower from the bottom up. The tranche is also
a column of [`fields.md`](fields.md). No delay is needed between tranches: every rewrite is
made before the reply, so a read sent after the reply sees it
([Timing](write-order.md#timing--when-the-new-values-can-be-read)).

## How provenance is categorized

Every documented **input** register resolves to one of:
- **USART2 bank** — the safety CPU's relayed telemetry (`0x20009e54`); the exact
  bank-offset→register map is [`docs/33`](../../33-usart2-telemetry-bank.md).
- **BMS/CAN1** — battery data the ARM reads first-hand ([`docs/20`](../../20-battery-bms-firmware.md)).
- **ARM-computed** — powers (float V·I), energy integrals, derived status
  ([`docs/22`](../../22-arm-dsp-core-split.md)).
- **ARM-local** — runtime, self-test state the ARM owns.

Every documented **holding** register resolves to one of:
- **Config flash** — persisted in the SPI-NOR settings store ([`docs/21`](../../21-arm-config-flash.md)/[`docs/23`](../../23-arm-config-writer.md)).
- **Pushed to DSP** — forwarded as a config block over the internal DSP link ([`docs/08`](../../08-arm-dsp-config-protocol.md)/[`docs/10`](../../10-dsp-config-field-map.md)).
- **Evaluated ARM-side** — time windows checked against the ARM clock, not pushed as a verdict ([`docs/25`](../../25-modbus-register-spaces.md)).
- **Command/trigger** — a write that triggers an action (reboot, clear, switch).

(Most settings are **both** persisted to flash **and** pushed to the DSP.)

---

## Address-space allocation — factory vs Daybreak (our open-source features)

The two register spaces are independent number lines, but **both follow one
allocation plan**, so that our open-source additions can never collide with a
factory register, present or future. Raw 0-based protocol addresses throughout.
Policy and rationale: [`docs/51`](../../51-daybreak-feature-flags.md).

| range (IR **and** HR) | owner | status | evidence |
|---|---|---|---|
| **0–199** | factory, published spec | in use | spec PDF: IR to 152, HR to 198 |
| **200–399** | factory, beyond-spec | **in use** (IR); reserved (HR) | live 12000XP capture: factory serves non-zero **IR 174, 193–194, 199–200, 203–204**, and the dongle uploads **IR 0–380** every cycle (`tools/lxp_pcap.py --reg 127/254`, [`docs/34`](../../34-multi-battery-can.md)); factory `0x06` probed to HR 260 ([`docs/44`](../../44-dongle-modbus-crash-surface.md)) |
| **400–4094** | factory growth reserve | ⛔ never allocate; **in use** IR 400-519, 521-598, 600-899, 1000-1119 | headroom for the factory's still-growing map (spec 152 → live 204 → polled 380). The factory serves an extended IR block at 521-598 ([`diagnostics`](topics/diagnostics.md)). Its read handler also serves the fault history IR 400-519, the warning history IR 1000-1119 and a 300-word table at IR 600-899 straight from RAM ([`event-history`](topics/event-history.md); found 2026-12, on the 12000XP and the 6000XP) |
| **4095–4999** | factory **read-guard band** | ⛔ never allocate | factory read path rejects HR reads with `start+count` landing in `[4095, 5000)` → exception 2 (docs/44; re-measured: HR 4094 ×8 → exception 2). Ours must keep that answer (parity). IR side: reserved for symmetry. |
| **5000–5999** | factory **battery bank** | in use 5000–5126 (IR), 5000–5017 (HR, XR 60 and 18kPV); rest reserved | [`battery-packs`](topics/battery-packs.md); 30-register stride per pack, so reserve room for more packs. HR 5018–5999 reserved: HR 5000–5017 hold per-pack settings on the XR 60 and 18kPV. |
| **6000–9999** | factory growth reserve | ⛔ never allocate | — |
| **10000–10999** | **Daybreak window**: 25 blocks × 40 | allocated (⬜ not implemented) | block *k* = **10000 + 40·k**, the same *k* in IR (telemetry) and HR (settings/commands). See below. |
| **11000–19999** | Daybreak growth reserve | reserved | for Daybreak features that outgrow 25 blocks; same 40-block rule |
| **20000–65535** | unallocated | ⛔ leave alone | — |

**The factory's answer in the Daybreak window** (proven, dynamic, `ceaa-07xx`, USART3
register slave, 2026-11-08): reads of IR/HR 10000+ (and 20000, 32768) return
`0`; a write-single to HR 10000/10016 is refused with **exception 2** and
nothing is stored. So reading IR 10000–10001 tells factory (`0,0`) from ours
(`"DAYB"`), and flag writes to a factory unit are harmless (docs/51 §2.2).

**Daybreak window blocks.** Every block is one 40-register query group:

| block | IR / HR | content | doc |
|---|---|---|---|
| 0 | 10000–10039 | **control plane**: discovery/capability (IR), feature-enable mask + command (HR). The only block that answers with every flag clear. | [IR](IR10000_10039-Daybreak-capability.md) · [HR](HR10000_10039-Daybreak-feature-control.md) |
| 1–24 | 10040–10999 | **per-feature blocks**, **claimed** in the docs/51 claims table ([`docs/51`](../../51-daybreak-feature-flags.md) §3). A block whose feature isn't ACTIVE answers **exception 2**, exactly as an unmapped register does today. | per feature, when implemented |

**Persistence of the Daybreak window.** These registers never enter the dense
factory image (`holding_reg[256]`) or the factory config slots. They are routed to
Daybreak code by address and, on SAVE, stored as sparse `(reg, value)` snapshots
in the Daybreak settings ring at SPI-NOR `0x010000` ([`docs/51`](../../51-daybreak-feature-flags.md)
§4). The high addresses therefore cost no flash for the gaps.

Rules for this tree: a feature's block gets its own `IRnnnnn_nnnnn-…` /
`HRnnnnn_nnnnn-…` file here when it's implemented, with a `## Test coverage`
section like every other register. Never allocate inside a ⛔ range. If a factory
image starts using any address ≥ 400 that isn't in the table above, record it
here first.

---

## Index — input registers (func `0x04`, read-only)

`→ file` links the dedicated doc; `idx` = spec-only (see modbus_map.h), not yet
RE-traced; `rsvd` = reserved/unused. "Not served" / "reads 0" = the ceaa-07xx
getter returns a constant for that register.

| IR | name | unit | note | doc |
|---|---|---|---|---|
| 0 | State | — | operating-mode bitmask (table in file) | [→](topics/operating-state.md) |
| 1-3 | Vpv1/2/3 | 0.1 V | PV string voltages; IR 3 reads 0 on 12000XP | [→](topics/pv.md) |
| 4 | Vbat | 0.1 V | battery voltage | [→](topics/battery.md) |
| 5 | SOC / SOH | % / % | low=SOC, high=SOH | [→](topics/battery.md) |
| 6 | InternalFault | — | internal DTC | [→](topics/faults.md) |
| 7-9 | Ppv1/2/3 | 1 W | PV power (HMI shows 0.1 W from the same RAM; IR truncates); IR 9 reads 0 on 12000XP. **18kPV:** all live, traced to the DWIN LCD (VP 5002/5003/5021); LCD kW-scale conflict open | [→](topics/pv.md) |
| 10-11 | Pcharge / Pdischarge | 1 W | battery charge / discharge power | [→](topics/battery.md) |
| 12-14 | VacR / VacS / VacT | 0.1 V / — | **12000XP:** IR 12 grid V; IR 13 = generator V (same RAM as IR 121); IR 14 = status flags (bit 10 gen-charge active). **18kPV:** IR 13 = no-discharge/charge reason, IR 14 = grid on/off count. Grid L1N/L2N legs are IR 193/194 | [→](topics/grid.md) |
| 15 | Fac | 0.01 Hz | grid frequency (HMI Data shows 0.1 Hz, truncated) | [→](topics/grid.md) |
| 16-17 | Pinv / Prec | 1 W | inverter output / AC-charge rectified power | [→](topics/inverter-power.md) |
| 18 | IinvRMS | 0.01 A | inverter current RMS (served ×10: last digit always 0) | [→](topics/inverter-power.md) |
| 19 | PF | 0.001 | power factor (encoded range, see file) | [→](topics/inverter-power.md) |
| 20-25 | VepsR, (VepsS, VepsT), Feps, Peps, Seps | 0.1V/0.01Hz/W/VA | off-grid (EPS) output; **IR 21/22 are debug and exit-reason codes, not voltages** | [→](topics/off-grid-output.md) |
| 26-27 | Ptogrid / Ptouser | 1 W | export / import power (HMI `Pexport` / `Pimport`) | [→](topics/grid-power.md) |
| 28-37 | E*_day | 0.1 kWh | daily energy counters | [→](topics/energy.md) |
| 38-39 | Vbus1 / Vbus2 | 0.1 V | bus voltages | [→](topics/inverter-power.md) |
| 40-59 | E*_all L/H | 0.1 kWh | cumulative energy (32-bit pairs) | [→](topics/energy.md) |
| 60-63 | FaultCode / WarningCode L/H | — | 32-bit fault & warn bitfields; 18kPV per-bit names from its LCD status + record pages (differ at fault 2-7/10/11/28-30, warn 10-14/19/24/30) | [→](topics/faults.md) |
| 64-67 | Tinner, Tradiator1/2, Tbat | 1 °C (s16) | IR 65 = HMI `T1` (I/O board), IR 66 = HMI `T2` (motherboard); **IR 64/67 read 0 on the 12000XP**; IR 67 is the over-current trip count on the 18kPV before FAAB-26xx, and a battery temperature (often a constant 5) from there on, with the count at IR 151 | [→](topics/temperatures-fans.md) |
| 68 | — | bits | UART4 (AFCI board) status — PDF blank, not reserved in practice | [→](topics/diagnostics.md) |
| 69-70 | RunningTime L/H | 1 s | runtime (32-bit) | [→](topics/diagnostics.md) |
| 71-75 | AutoTest (status/limit/trip) | — | grid-protection self-test | [→](topics/grid-protection.md) |
| 76 | — | bits | internal status bits | [→](topics/diagnostics.md) |
| 77 | ACInputType | bits | bit 0: 0 grid / 1 generator; bits 1-4 AC-couple and smart-load flow and state; bits 5-15 undocumented | [→](topics/ac-couple-smart-load.md) |
| 78-80 | — | — | 78 reads 0; 79 BMS pack-group count; 80 packed battery-type echo | [→](topics/diagnostics.md) |
| 81-106 | BMS block | various | battery data over CAN1; IR 81/82 are **0.1 A** (PDF 0.01 A); IR 90-94 (12000XP) and IR 105 (12000XP, 6000XP) are not BMS data | [→](topics/bms.md) |
| 107 | BatVoltSample_INV | 0.1 V | inverter-side battery sample (USART2 bank field is 0.01 V, served ÷10) | [→](topics/battery.md) |
| 108 | T1 (aux temp) | 0.1 °C | 12K BT temperature — reads 0 | [→](topics/temperatures-fans.md) |
| 109-112 | T2-T5 | 0.1 °C | reads 0 | [→](topics/temperatures-fans.md) |
| 113 | ParallelInfo | — | master/slave, phase, parallel count | [→](topics/parallel.md) |
| 114 | — | | reads 0 | [→](topics/diagnostics.md) |
| 115-119 | — | ASCII | mirror of the serial number (HR 2-6) — PDF blank | [→](topics/diagnostics.md) |
| 120 | VBusP | 0.1 V | half-bus voltage | [→](topics/inverter-power.md) |
| 121-126 | GenVolt / GenFreq, (GenPower, Egen day/all) | 0.1 V / 0.01 Hz | generator V/F traced; **IR 123-126 are generator power/energy on the 18kPV and XR 60 only**; uptime, status and flag words on the 12000XP (IR 126 bit 8 = AC-First active there and on the 6000XP) | [→](topics/generator.md) |
| 127-138 | EPS split-phase V/P/S/E (L1N/L2N) | — | split-phase EPS detail | [→](topics/off-grid-output.md) |
| 139 | — | | reads 0 | [→](topics/diagnostics.md) |
| 140-143 | AFCI_CurrCH1-4 | mA | arc-fault current (from the UART4 AFCI board); **18kPV:** IR 140/141 grid L1-N/L2-N V, IR 142/143 current limits | [→](topics/arc-fault.md) |
| 144 | AFCIFlag | bits | latched arc flags; clear via HR 179 bit 2; **18kPV:** limit reason codes | [→](topics/arc-fault.md) |
| 145-148 | AFCI_ArcCH1-4 | — | real-time arc; **18kPV:** IR 145 is two status codes | [→](topics/arc-fault.md) |
| 149-152 | AFCI_MaxArcCH1-4 | — | max arc | [→](topics/arc-fault.md) |
| 153-235 | *(beyond the PDF)* | various | served on ceaa-07xx: IR 154-169 from a RAM struct (read 0 live), AC-couple power IR 153, grid legs IR 193/194, LOAD tab IR 170/211/212/232, … | [grid](topics/grid.md), [off-grid-output](topics/off-grid-output.md), [load-power](topics/load-power.md), [generator](topics/generator.md), [ac-couple-smart-load](topics/ac-couple-smart-load.md), [diagnostics](topics/diagnostics.md) |
| 400-519 | FaultHist[0..19] | — | **fault history**: 20 entries × (HR 12-14 time copy, fault bit, 0, 0), newest first | [→](topics/event-history.md) |
| 521-598 | *(beyond the PDF)* | various | extended block (e.g. IR 554 VbusN, IR 582 ExitReason1) | [→](topics/diagnostics.md) |
| 600-899 | — | | the DSP's debug array; 600-603 = bits behind the last stop ([docs/73](../../73-dsp-debug-table.md)) | [→](topics/event-history.md) |
| 1000-1119 | WarnHist[0..19] | — | **warning history**, same layout with the warning bit | [→](topics/event-history.md) |
| **5000-5126** | **per-pack battery bank** | — | **undocumented**; filled by EG4 batteries over CAN `0x4xx`; HR 5000-5017 is a separate block on the XR 60, 18kPV and 12000XP | [→](topics/battery-packs.md) |
| **10000-10039** | **Daybreak capability / feature status** | — | **Daybreak-only** (block 0): `"DAYB"` magic, schema, SUPPORTED / ACTIVE / SAVED feature masks; ⬜ not implemented (T29) | [→](IR10000_10039-Daybreak-capability.md) |
| 10040-10999 | Daybreak feature blocks 1-24 | — | **Daybreak-only**, exception 2 unless the owning feature is ACTIVE ([`docs/51`](../../51-daybreak-feature-flags.md)) | — |

## Index — holding registers (func `0x03/0x06/0x10`)

| HR | name | unit / range | note | doc |
|---|---|---|---|---|
| 0-1 | model code (not in the Modbus PDF) | packed | HMI Basic `Model:` = HR 1/HR 0 in hex; HR 0 battery type / Lithium Type / power-rating code, HR 1 UART4 AFCI poll | [→](topics/identity.md) |
| 2-6 | SN[0..9] | ASCII | device serial number | [→](topics/identity.md) |
| 7-8 | FWCode[0..3] (not named in the Modbus PDF) | ASCII | firmware family code, `ceaa` / `ccaa` / `FAAB` | [→](topics/identity.md) |
| 9 | Slave Ver / Com Ver | 0-255 | redundant-CPU / comm-CPU FW ver | [→](topics/identity.md) |
| 10 | Cntl Ver / FWVer | 0-255 | control-CPU (DSP) FW ver / code | [→](topics/identity.md) |
| 11 | ResetSetting | bits | clear records / defaults / reboot / BMS switch | [→](topics/commands.md) |
| 12-14 | Time year…second | — | real-time clock | [→](topics/device-settings.md) |
| 15 | Com Addr | 0-150 | Modbus slave address | [→](topics/device-settings.md) |
| 16 | Language | 0-1 | PDF 0 English / 1 German — **no effect** on ceaa-07xx (English-only panel) | [→](topics/device-settings.md) |
| 17-19 | — | | rsvd. GridBOSS: [test mode, device type](topics/gridboss-service.md) | — |
| 20 | PVInputModel | 0/3/4 | 12000XP uses 0 DC source input, 3 same for 2 MPPTs, 4 PV1/PV2 independent. ⚠️ GridBOSS: [smart-port mode](topics/gridboss-smart-ports.md) | [→](topics/pv.md) |
| 21 | FuncEn | bits | traced: bit 9 Normal/Standby (forced to Normal at boot), bit 12 ISO; most others PDF-only | [→](topics/function-switches.md) |
| 22 | StartPVVolt | 0.1 V (900-5000) | PV start voltage — not served (constant, write rejected) | [→](topics/pv.md) |
| 23-24 | ConnectTime / ReconnectTime | s | grid connect / reconnect wait; factory range 1-255 (PDF wider) | [→](topics/grid-protection.md) |
| 25-62 | grid-code protection + reactive (V/F levels, Q(V), PF) | per grid code | protection curves; none on the HMI; HR 41, 54-58 not served | [→](topics/grid-protection.md) |
| 63 | PowerSoftStartSlope | ‰/min | loading rate; factory accepts 0-1000 (PDF 1-4000) | [→](topics/inverter-power.md) |
| 64-89 | AC-charge / charge-priority / forced-discharge schedule | % / hour\|min | AC-charge windows HR 68-73 traced (lo = hour, hi = minute); HR 75 = HMI `PVChg First Stop SOC`; HR 67, 74, 76-89 not served on 12000XP. **18kPV: all served + on the LCD**; HR 66/74/82 are 0.1 kW, not % | [→](topics/schedules.md) |
| 90-91 | EPSVoltageSet / EPSFreqSet | 1V / 1Hz | off-grid output V/F; HR 90 values 208/220/230/240/200/127 (277 rejected) | [→](topics/off-grid-output.md) |
| 92-97 | LockIn/LockOut GridV (PF curve), LockIn/LockOut Power (Q(V)), Q(V) delay, OverFDerate delay | — | reactive-curve params — not served | [→](topics/reactive-power.md) |
| 98 | AutoTestStart | 0-1 | start grid self-test (see IR 71-75) | [→](topics/grid-protection.md) |
| 99-102 | ChargeVoltRef/CutVolt/ChargeCurr/DischgCurr | 0.1V / 1 A | lead-acid charge/discharge (HR 101/102 whole A) | [→](topics/battery-setup.md) |
| 103 | MaxBackFlow | % | HMI `Export Power Percent` | [→](topics/grid-power.md) |
| 104 | DischgChgSWCMD | 0-2 | discharge↔charge command — not served | [→](topics/discharge-limits.md) |
| 105 | EOD | % (10-100; PDF 10-90) | HMI `On Grid EOD SOC` | [→](topics/discharge-limits.md) |
| 106-109 | Tempr limits (lead-acid) | 0.1 °C | charge/discharge temp limits | [→](topics/battery-setup.md) |
| 110 | FunctionEn1 | bits | traced: bit 0 PV Grid Off, bit 3 Battery Shared, bit 7 Buzzer Enable, bit 14 Green Function, bit 15 Battery ECO (7/14/15 beyond the PDF); HMI-only: bits 5-6 CT Sample Ratio, bit 10 Hybrid Mode; others PDF-only | [→](topics/function-switches.md) |
| 111 | — | | rsvd | — |
| 112 | SetSystemType | 0-3 | 0 not parallel / 1 single-phase / 3 three-phase (2 unused) | [→](topics/parallel.md) |
| 113 | SetComposedPhase | 1-3 | phase U/V/W (PDF R/S/T); gated on HR 112 | [→](topics/parallel.md) |
| 114 | ClearFunction | 1 | clear parallel fault code — not served | [→](topics/discharge-limits.md) |
| 115-116, 118-119 | OVFDerateStartPoint / PtoUserStartdischg / VbatStartDerating / CTPowerOffset | — | 115-118 not served; HR 119 = HMI `CT Power Offset` (signed W) | [→](topics/discharge-limits.md) |
| 120 | stSysEnable | bits | AC Chg Based On adds values 4 (Volt+Time) / 5 (SOC+Time) beyond the PDF | [→](topics/function-switches.md) |
| 121, 124-125 | Q2_QV / OVFDerateEnd / SOCLowLimitForEPS | — | HR 125 = HMI `Discharge Cut-off SOC` (off-grid); 121-124 not served | [→](topics/reactive-power.md) |
| 126-131 | OptimalChg_DisChg | bits | 48-slot × 2-bit charge/discharge time table; not on the HMI, consumer found | [→](topics/ac-charge.md) |
| 132-137 | BatCell limits, under-freq derate, SpecLoadCompensate | — | names per PDF; not served | [→](topics/battery-setup.md) |
| 138-143 | Charge/Dischg/ACChg/ChgFirst/ForcedDischg/ActivePowerPercentCMD | 0.1 % | names per PDF; not served | [→](topics/battery-setup.md) |
| 144 | FloatChargeVolt | 0.1 V | lead-acid float voltage; writable only when the battery type is lead-acid | [→](topics/battery-setup.md) |
| 145 | OutputPrioConfig | 0-3 | PDF 0 bat-first / 1 PV-first / 2 AC-first — **not on the HMI and not served** on ceaa-07xx | [→](topics/off-grid-output.md) |
| 146 | LineMode | 0-1 | 0 APL / 1 UPS (PDF's 2 GEN not storable) | [→](topics/grid.md) |
| 147-148 | Battery capacity / nominal voltage | Ah / 0.1 V | unmatched batteries (HR 147 = HMI `Lead-acid Capacity`; Battery Type is HR 0 bits 8-9) | [→](topics/battery-setup.md) |
| 149-151 | Equalization volt/interval/time | 0.1 V / day / h | lead-acid equalization (HR 151 hours, 0 = off; HR 149 writes 48.0-59.0 V) | [→](topics/battery-setup.md) |
| 152-157 | AC-First load time windows | hour\|min | 3 AC-First windows. **18kPV (App 1B): not served** (reads 0; writes dropped/refused) | [→](topics/ac-first.md) |
| 158-161 | ACChg start/end by V/SOC | 0.1V / % | AC-charge thresholds | [→](topics/ac-charge.md) |
| 162-165 | BatLow/BatLowBack V+SOC | 0.1V / % | battery-low **warning** points (HMI `Battery Warning Volt/SOC`); 163/165 not served | [→](topics/discharge-limits.md) |
| 166-169 | BatLowtoUtility V/SOC, ACChgBatCurrent, OngridEOD_Voltage | 0.1V / % / A | 166/167 not served; HR 168 AC Charge Battery Current, HR 169 On Grid EOD Volt | [→](topics/discharge-limits.md) |
| 170-175 | relay override, SOCCurve | — | HR 170 relay-override word; 171-175 not served | [→](topics/diagnostics.md) |
| 176-180 | grid/gen power caps, fans, FunctionEn2, AFCI threshold | 0.1 kW / W / bits | ⚠️ HR 176 Max Grid In Power: **unit depends on firmware** (0.1 kW from 12000XP `ceaa-07xx` / 6000XP `ccaa-xx12xx`, whole W before; [table](topics/grid-power.md#hr-176-and-177-by-firmware-version)); HR 177 Max Gen Input Power; HR 178 fans 1/2; HR 179 bits beyond PDF (8 GenBoost, 11 AC Couple, 12 PV Arc, 13 Smart Load, **14 RSD inverted**, 15 Grid Always On) | [temperatures-fans](topics/temperatures-fans.md), [grid-power](topics/grid-power.md), [generator](topics/generator.md), [arc-fault](topics/arc-fault.md), [function-switches-2](topics/function-switches-2.md) |
| 181-193 | VoltWatt / Q(V) / Q(P) | — | not served | [→](topics/reactive-power.md) |
| 194-198 | GenChg start/end V/SOC, MaxGenChgCurr | 0.1V / % / A | generator charge | [→](topics/generator.md) |
| 199-223 | *(beyond the PDF)* | various | HMI fields served here: PV charge first stop 201, grid type and peak shaving 203-212 (18kPV), Smart Load 213-217, AC Couple 220-223 | [battery-setup](topics/battery-setup.md), [grid](topics/grid.md), [grid-power](topics/grid-power.md), [schedules](topics/schedules.md), [discharge-limits](topics/discharge-limits.md), [ac-couple-smart-load](topics/ac-couple-smart-load.md), [diagnostics](topics/diagnostics.md) |
| 224-255 | *(beyond the PDF)* | various | HMI fields served here: Grid CT / N-PE 226, Charge limits 227/228, Gen Cool Time 237, fans 3-5 246/247, Recovery Threshold 253/254. ⚠️ GridBOSS: [smart-port settings](topics/gridboss-smart-ports.md) | [battery-setup](topics/battery-setup.md), [temperatures-fans](topics/temperatures-fans.md), [grid-power](topics/grid-power.md), [generator](topics/generator.md), [discharge-limits](topics/discharge-limits.md), [function-switches-2](topics/function-switches-2.md), [diagnostics](topics/diagnostics.md) |
| 4095-4999 | *(read-guard band)* | — | factory rejects reads landing here (exception 2) | — |
| **10000-10039** | **Daybreak feature control** | mask / cmd | **Daybreak-only** (block 0): `FEAT_EN[0..7]` feature-enable mask (default 0 = factory mirror), `FEAT_CMD` save/reload/clear; ⬜ not implemented (T29/T30) | [→](HR10000_10039-Daybreak-feature-control.md) |
| 10040-10999 | Daybreak feature blocks 1-24 | — | **Daybreak-only** settings/commands, exception 2 unless the owning feature is ACTIVE ([`docs/51`](../../51-daybreak-feature-flags.md)) | — |

## Annex tables (in the topic files)

- **Operating modes** (State, IR 0): [`operating-state`](topics/operating-state.md).
- **Fault codes E000-E031 / Warning codes W000-W031**:
  [`faults`](topics/faults.md).

## LCD gloss (EG4 12000XP manual)

Where the register maps 1:1 onto a field the inverter shows on its own LCD, the
topic file carries an **"On the LCD (EG4 12000XP manual)"** section that
gives the HMI menu/tab, the on-screen label, a plain-language definition, and —
for settings — the **factory default**. These are interoperability facts taken
from the published EG4 12000XP user manual (HMI `DATA MENU` field names map to
`IR*` files; `SETTINGS` labels and defaults map to `HR*` files); they are a
user-facing gloss, not a change to the register semantics established elsewhere
in this tree.

Two LCD features have defaults worth recording here (both traced to registers
beyond the PDF, see [`schedules`](topics/schedules.md) and [`ac-couple-smart-load`](topics/ac-couple-smart-load.md)):

- **Smart Load** (Discharge tab; enable HR 179 bit 13, values HR 213-217) — default **Disable**;
  Start PV 0.5 kW, Start Volt 54 V / End 48 V, Start SOC 90 % / End 60 %.
- **AC Couple** (Discharge tab; enable HR 179 bit 11, values HR 220-223) — default **Disable**;
  Start SOC 50 % / End 90 %, Start Volt 50.0 V / End 54.0 V.

Other manual defaults not otherwise captured above: CT Power Offset 0 W, Fan
Slope / Max Speed 70 %, Buzzer Enable **Enable**, Green Function **Disable**,
ISO (insulation) **Disable**, RSD Enable **Enable**.

## Test coverage

Every topic file ends with a **`## Test coverage`** section that names the
tests exercising each register (and flags the registers with no test yet), so the
coverage gaps are visible register-by-register. The tests live in
[`../../tests/`](../../../tests); run them with `make test` (host unit tests) and
`make test-sim` / `make test-window` (the Unicorn black-box and focused
time-window suites). **The second kind, `make regsweep` and `make wrsem` are the older harness and switched off**
([AGENTS.md](../../../AGENTS.md#build--test-before-you-push)); new tests go into `make test-regressions`. The key entry points the sections point at:

- **`test_arm_sim.py`** — black-box dongle reads/writes over the emulated UART
  (CAN telemetry → input regs, time, charge current, AC-First → IR 126).
- **`arm_sim_contract.py`** — the shared `SAFETY_TELEMETRY` (safety-CPU → input
  regs), `RTC_WALK`, and relay specs both images are held to.
- **`timewindow_contract.py` / `test_timewindow.py`** — AC-First (HR 152-157) and
  AC-charge (HR 68-73) window evaluators vs the RTC.
- **`settings_persist_contract.py` / `test_persist_crossimage.py`** — the pinned
  settings table (HR → slot/offset/width/scale, mirror of
  [`include/inv/settings_map.h`](../../../include/inv/settings_map.h)) round-tripped
  cross-image: ours writes a record the factory reads back, and vice-versa. Covers
  all **62** persisted holdings — slot 0: 15, 20, 21, 68-73, 99, 101-103, 105, 107,
  109, 110, 112, 119, 120, 147, 151-157; slot 5: 23, 25-40, 43-53, 59-66, 75.
- **`dsppush_contract.py` / `test_dsp_push.py`** — which holding writes are pushed
  to the DSP config blocks.
- **`regsweep_contract.py` / `test_regsweep.py`** (T23, `make regsweep`) — the
  **whole-surface** sweep: reads every IR 0-159, IR 5000-5126, HR 0-255 on both
  images from one seeded state and diffs them into the committed
  [parity scoreboard](regsweep-scoreboard.md). The per-image ledger of match /
  ours-red / known-diff; also pins the dongle framing rules (≤40, no 40-group
  crossing).
- **`wrsem_contract.py` / `test_wrsem_sweep.py`** (T24, `make wrsem`) — the
  **write-semantics** sweep: every ranged HR probed at min-1/min/max/max+1, fresh
  boot per value, the factory verdict committed in
  [`wrsem_expected.py`](../../../tests/wrsem_expected.py) and ours checked for
  parity. Deviations (not-writable, tighter-than-spec, one-sided) are
  [`docs/31` Q11](../../31-factory-quirks.md).
- **`test_bms_can.c`, `test_acfirst.c`, `test_rtc.c`, `test_modbus.c`,
  `test_dsp_config.c`, `test_variant.c`, `test_hmi.c`** — pure host unit tests for
  the decoders/evaluators behind the registers.

**Keep each file's section current when you add or change a test** — see
[`AGENTS.md`](../../../AGENTS.md) ("Build & test").
