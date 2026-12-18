# HR 199-255 — registers served past the protocol PDF (12000XP extensions)

> **Dongle Modbus**, holding register (func `0x03`/`0x06`). Authoritative. See the [index](registers.md).

The EG4 protocol PDF's holding table ends at **HR 198**. The ceaa-07xx holding
getter (`sub_0801d48c`) nevertheless serves real RAM for **26 registers in 199-255**;
the other 31 return a constant 0 (`reads=[]`). Most of the live ones are the
12000XP's own Settings-menu features (Smart Load, AC Couple, System Charge limit,
PV-charge-first stop, generator quick-charge / cool-down, discharge recovery
threshold, fans 3-5). Names below are **ours** (from the HMI labels) — the PDF has
none. This is the "appended 07-new block" noted in [`docs/39`](../../39-parity-roadmap.md) (#6).

| reg | our name | unit | 07 boot | RAM (bits) | HMI field (Settings › tab › page) |
|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | 0.1 V | 595 | `0x2000cdd4` b0-15 | Application p2 `PVChg First Stop Volt` (its SOC sibling, b16-23, is HR 75) |
| HR 204 | (mirror of HR 147) | Ah | 150 | `0x2000c8cc` | none (same RAM as HR 147 battery capacity) |
| HR 213 | SmartLoadStartVolt | 0.1 V | 540 | `0x2000c8a2` | DisCharge p2 `Smart Load Start Volt` |
| HR 214 | SmartLoadEndVolt | 0.1 V | 480 | `0x2000c8a4` | DisCharge p2 `Smart Load End Volt` |
| HR 215 | SmartLoadStartSOC | % | 90 | `0x2000c8a6` | DisCharge p2 `Smart Load Start SOC` |
| HR 216 | SmartLoadEndSOC | % | 60 | `0x2000c8a7` | DisCharge p2 `Smart Load End SOC` |
| HR 217 | SmartLoadStartPVPower | 0.1 kW | 5 | `0x2000c8a8` | DisCharge p2 `Start PV Power` |
| HR 220 | ACCoupleStartSOC | % | 50 | `0x2000c8ae` | DisCharge p3 `AC Couple Start SOC` |
| HR 221 | ACCoupleEndSOC | % | 90 | `0x2000c8af` | DisCharge p3 `AC Couple End SOC` |
| HR 222 | ACCoupleStartVolt | 0.1 V | 500 | `0x2000c8aa` | DisCharge p3 `AC Couple Start Volt` |
| HR 223 | ACCoupleEndVolt | 0.1 V | 540 | `0x2000c8ac` | DisCharge p3 `AC Couple End Volt` |
| HR 224 | — | raw | 0 | `0x2000d0ea` (runtime struct `+0x06`) | none |
| HR 225 | — | raw | 0 | `0x2000c888` (settings `+0x2c`) | none |
| HR 226 | FunctionEn2 high half + quick-charge | bits | 0 | `0x2000c87f` b16-31, `0x2000d192` b0 → bit 15 | see bit table |
| HR 227 | SystemChargeSOCLimit | % | 101 | `0x2000cddc` b16-23 | Charge p1 `System Charge SOC Limit` |
| HR 228 | SystemChargeVoltLimit | 0.1 V | 595 | `0x2000cddc` b0-15 | Charge p1 `System Charge Volt Limit` |
| HR 229 | — | raw | 360 | `0x2000c8e0` (settings `+0x84`) | none |
| HR 234 | — | raw | 0 | `0x2000d178` | none |
| HR 237 | GenCoolTime | 0.1 min | 0 | `0x2000cdc8` b24-31 | Charge p3 `Gen Cool Time` |
| HR 246 | Fan3 (lo) / Fan4 (hi) config | packed | 0x8D8D | `0x2000c885` / `0x2000c87d` | Other `Fan4 Slope/Max Speed` (Fan3 has a field-table entry but is not on the 12000XP page) |
| HR 247 | Fan5 config (lo byte) | packed | 141 | `0x2000c87e` | Other `Fan5 Slope/Max Speed` |
| HR 253 | RecoveryThresholdSOC | % | 10 | `0x2000cdc8` b8-15 (`0x2000cdc9`) | DisCharge p1 `Recovery Threshold SOC` (SOC mode) |
| HR 254 | RecoveryThresholdVolt | 0.1 V | 30 | `0x2000cdc8` b0-7 | DisCharge p1 `Recovery Threshold Volt` (Volt mode) |
| HR 255 | — | raw byte | 0 | `0x2000d190` | none |

Constant 0 (no RAM read): **199, 200, 202, 203, 205-212, 218, 219, 230-233, 235, 236, 238-245, 248-252.**

**HR 226 bits:** bit 2 = `Grid CT Connection` (Application p3), bit 4 = `N-PE Connect
(Inner)` (Application p1), **bit 15 = `Gen Quick Charge Start`** (Charge p3; sourced from
the runtime byte `0x2000d192` bit 0, not from the settings word). Other bits: no HMI drawer.

**Fan bytes (HR 246/247, same as HR 178):** bit 0 = Slope enable, bits 1-7 = Max Speed %.

**Recovery Threshold** is the discharge-resume margin above the cut-off (manual:
"forced charge +2 V / +5 %"); it is distinct from the PDF's HR 163/165
`BatLowBack*` (which read 0 and reject writes, [`HR162_165`](HR162_165-BatLow-discharge-cutoff.md)).

## HMI Settings fields with no holding register

(`PVChg First Stop SOC`, the other half of HR 201's word `0x2000cdd4` b16-23, *is* served — as **HR 75** `ChgFirstSOCLimit`, bit-walk 16-23 → 0-7, boot 101; see [`HR064_089`](HR064_089-charge-discharge-schedule.md).)

| HMI field | RAM | why no HR |
|---|---|---|
| `Buzzer On ExCfg Enable` (Common p2) | `0x2000cdc8` b16-23 | HR 237/253/254 serve the other three bytes of the word; no getter case serves b16-23 |

## Side-effects of writing

Not characterised: none of HR 199-255 is in `wrsem_expected.py` or `SETTINGS_MAP`.
The HMI editors' bounds (from the drawers) are the only known limits:
PVChg First Stop Volt / System Charge Volt Limit 40.0-59.5 V; System Charge SOC
Limit 10-101 % (101 = no limit); Smart Load Start Volt ≥ max(End + 2.0 V, 40.0 V),
≤ 59.0 V; Smart Load Start SOC ≥ End + 5, ≤ 100; AC Couple Start Volt 40.0 V … min(End, 59.0 V);
AC Couple Start SOC 0 … min(End, 101); Start PV Power 0-25.5 kW; Gen Cool Time
0-99.9 min; Recovery Threshold SOC 2-100 %, Volt 1.0-25.0 V.

## Provenance & confidence

> Method and rating scale: [provenance.md](provenance.md). Firmware: ceaa-07xx (07 image).
> The PDF is silent on every register here, so the best possible rating is **high**
> (HMI trace + manual). Where the manual is also silent the rating is **medium**.

### Summary (for downstream register maps)

| reg | field | name | unit | scale | decimals | 12000XP traced | 12000XP confidence | 18kPV traced | 18kPV confidence | metadata source |
|---|---|---|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | PV-charge-first stop voltage | V | 0.1 | 1 | no | medium (HMI render; manual + PDF silent) | — | — | HMI trace |
| HR 204 | BatCapacityMirror | battery capacity (mirror of HR 147) | Ah | 1 | 0 | no | medium (firmware trace: same RAM as HR 147) | — | — | firmware trace |
| HR 213 | SmartLoadStartVolt | Smart load start voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace |
| HR 214 | SmartLoadEndVolt | Smart load end voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace |
| HR 215 | SmartLoadStartSOC | Smart load start SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = manual default; not seeded) | — | — | HMI trace |
| HR 216 | SmartLoadEndSOC | Smart load end SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = manual default; not seeded) | — | — | HMI trace |
| HR 217 | SmartLoadStartPVPower | Smart load start PV power | kW | 0.1 | 1 | yes | high | — | — | HMI trace |
| HR 220 | ACCoupleStartSOC | AC couple start SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = manual default; not seeded) | — | — | HMI trace |
| HR 221 | ACCoupleEndSOC | AC couple end SOC | % | 1 | 0 | yes | high (drawer trace + unseeded screen shows the getter's boot value = manual default; not seeded) | — | — | HMI trace |
| HR 222 | ACCoupleStartVolt | AC couple start voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace |
| HR 223 | ACCoupleEndVolt | AC couple end voltage | V | 0.1 | 1 | yes | high | — | — | HMI trace |
| HR 224 | (unknown) | runtime word `0x2000d0ea` | — | 1 | 0 | no | low (firmware trace only, meaning unknown) | — | — | firmware trace |
| HR 225 | (unknown) | settings word `+0x2c` | — | 1 | 0 | no | low (firmware trace only, meaning unknown) | — | — | firmware trace |
| HR 226 b2 | GridCTConnection | Grid CT connection | bool | — | — | no | medium (HMI render; manual + PDF silent) | — | — | HMI trace |
| HR 226 b4 | NPEConnectInner | N-PE connect (inner) | bool | — | — | yes | high | — | — | HMI trace |
| HR 226 b15 | GenQuickChargeStart | Generator quick charge start | bool | — | — | no | medium (HMI render; manual silent) | — | — | HMI trace |
| HR 227 | SystemChargeSOCLimit | System charge SOC limit | % | 1 | 0 | no | medium (HMI render; manual + PDF silent) | — | — | HMI trace |
| HR 228 | SystemChargeVoltLimit | System charge voltage limit | V | 0.1 | 1 | no | medium (HMI render; manual + PDF silent) | — | — | HMI trace |
| HR 229 | (unknown) | settings word `+0x84` | — | 1 | 0 | no | low (firmware trace only; boot 360) | — | — | firmware trace |
| HR 234 | (unknown) | runtime word `0x2000d178` | — | 1 | 0 | no | low (firmware trace only) | — | — | firmware trace |
| HR 237 | GenCoolTime | Generator cool-down time | min | 0.1 | 1 | no | medium (HMI render; manual silent) | — | — | HMI trace |
| HR 246 lo b0 | Fan3Slope | Fan 3 slope enable | bool | — | — | no | medium (drawer trace + manual "Fan1-Fan5"; Fan3 not on the 12000XP page) | — | — | firmware trace |
| HR 246 lo b1-7 | Fan3MaxSpeed | Fan 3 max speed | % | 1 | 0 | no | medium (same) | — | — | firmware trace |
| HR 246 hi b0 | Fan4Slope | Fan 4 slope enable | bool | — | — | yes | high | — | — | HMI trace |
| HR 246 hi b1-7 | Fan4MaxSpeed | Fan 4 max speed | % | 1 | 0 | yes | high | — | — | HMI trace |
| HR 247 b0 | Fan5Slope | Fan 5 slope enable | bool | — | — | yes | high | — | — | HMI trace |
| HR 247 b1-7 | Fan5MaxSpeed | Fan 5 max speed | % | 1 | 0 | yes | high | — | — | HMI trace |
| HR 253 | RecoveryThresholdSOC | Discharge recovery threshold SOC | % | 1 | 0 | no | medium (drawer trace + unseeded screen `10%` = getter boot 10; manual silent on the field) | — | — | HMI trace |
| HR 254 | RecoveryThresholdVolt | Discharge recovery threshold voltage | V | 0.1 | 1 | no | medium (HMI render; manual names only the +2 V behaviour, not the field) | — | — | HMI trace |
| HR 255 | (unknown) | runtime byte `0x2000d190` | — | 1 | 0 | no | low (firmware trace only) | — | — | firmware trace |
| other 199-252 | — | not served | — | — | — | no | low (reads constant 0 on ceaa-07xx) | — | — | firmware trace |

### Per-source detail

PDF column: the protocol PDF stops at HR 198 (protocol p.26) for every row.

| field | attribute | factory HMI (traced) | 12000XP manual | rating |
|---|---|---|---|---|
| HR 201 | name / unit | `PVChg First Stop Volt:` Application p2/4; 0.1 V, 1 dp (`56.7V` from 567; boot `59.5V`) | not described (the manual's Application tab has no AC First / PVChg page) | medium |
| HR 213/214 | name / unit / default | `Smart Load Start Volt:` / `Smart Load End Volt:` DisCharge p2 (Volt mode); 0.1 V, 1 dp (`53.1V`/`49.7V`) | "Smart Load Start Volt" 54 V / "End Volt" 48 V (p.58, Fig 14.25; p.71) — = boot 540/480 | high |
| HR 215/216 | name / unit / default | `Smart Load Start SOC:` / `End SOC:` DisCharge p2 (SOC mode); 1 % (boot screen `90%`/`60%`) | 90 % / 60 % (p.58; p.71) | high (not seeded) |
| HR 217 | name / unit | `Start PV Power:` DisCharge p2; 0.1 kW, 1 dp (boot raw 5 → `0.5kW`) | "Start PV Power" 0.5 kW (p.58; p.71) | high |
| HR 220/221 | name / unit / default | `AC Couple Start SOC:` / `End SOC:` DisCharge p3 (SOC mode); 1 % (boot screen `50%`/`90%`) | 50 % / 90 % (p.59; p.70-71) | high (not seeded) |
| HR 222/223 | name / unit / default | `AC Couple Start Volt:` / `End Volt:` DisCharge p3 (Volt mode); 0.1 V (`50.5V`/`54.5V`) | 50.0 V / 54.0 V (p.59; p.70-71) — = boot 500/540 | high |
| HR 226 b2 | name | `Grid CT Connection:` Application p3 (✓ when seeded; checking it reveals `CT Sample Ratio` and `CT Direction Reversed` rows) | not described | medium |
| HR 226 b4 | name | `N-PE Connect (Inner):` Application p1 (✓ when seeded) | N-PE connect on the Application tab (p.54) | high |
| HR 226 b15 | name | `Gen Quick Charge Start:` Charge p3 (✓ when `0x2000d192 = 1`) | not described | medium |
| HR 227 | name / unit | `System Charge SOC Limit:` Charge p1; 1 % (`87%`; boot `101%`) | not described | medium |
| HR 228 | name / unit | `System Charge Volt Limit:` Charge p1; 0.1 V (`57.3V`; boot `59.5V`) | not described | medium |
| HR 237 | name / unit | `Gen Cool Time:` Charge p3; 0.1 min, 1 dp (`4.2Min` from 42) | not described | medium |
| HR 246/247 | encoding | Fan4 seeded `(33<<1)|1` → `Fan4 Slope ✓`, `33%`; Fan5 `(22<<1)` → `☐`, `22%` | "Fan1 – Fan5 Slope / Max Speed" (p.59; p.71) | high |
| HR 253 | name / unit | `Recovery Threshold SOC:` DisCharge p1 (SOC mode); 1 % (boot `10%`) | resume after "+5 %" (p.70, Discharge Cut-off SOC) — behaviour, not the field | medium |
| HR 254 | name / unit | `Recovery Threshold Volt:` DisCharge p1 (Volt mode); 0.1 V (`2.7V` from 27; boot 30 = 3.0 V) | "force charge +2 V" behaviour (p.58, p.70) | medium |

### Trace evidence

- **Modbus end (bit-walks of `sub_0801d48c`):** each RAM bit of the sources above maps to the stated register bit; byte-wide sources fill bits 0-7; HR 226 takes `0x2000c87f` bits 16-31 and ORs `0x2000d192` bit 0 into bit 15; HR 227 = `0x2000cddc` bits 16-23; HR 237/253/254 = bytes 3/1/0 of `0x2000cdc8`.
- **HMI end:** Settings field table `0x200008d0` (122 entries × 0x1c; label pointer `+8`, value drawer `+0xc`; labels assigned by `sub_0800593e`). Drawers: 46 `System Charge Volt Limit` `sub_08009af4` (`0x2000cddc` u16, 400-595, fmt 6); 47 `System Charge SOC Limit` `sub_08009b54` (`>>16 & 0xff`, 10-101); 48/49 `PVChg First Stop Volt/SOC` `sub_08009ba8`/`sub_08009c04` (`0x2000cdd4` u16 / `>>16 & 0xff`); 58 `Recovery Threshold SOC` `sub_0800a370` (`ubfx 0x2000cdc8, #8, #8`, 2-100); 59 `Recovery Threshold Volt` `sub_0800a3c4` (byte 0, 10-250, fmt 6); 102 `Gen Cool Time` `sub_08008650` (`>> 24`, 0-999, fmt 0x17); 15 `Buzzer On ExCfg Enable` `sub_080085c2` (`(w << 8) >> 24` = bits 16-23); 61 `Start PV Power` `sub_08009fc2` (`0x2000c8a8`, 0-255); 63-66 Smart Load V/SOC `sub_0800a054`… (`0x2000c8a2/a4/a6/a7`); 68-71 AC Couple `sub_0800a210`/`sub_0800a270`/`sub_0800a2d0`/`sub_0800a326` (`0x2000c8aa/ac/ae/af`); 108 `Gen Quick Charge Start` `sub_0800909a` (`0x2000d0e4+0xae` = `0x2000d192`); 32 `Grid CT Connection` `sub_08008090` (`0x2000c87f` bit 18); 39 `N-PE Connect (Inner)` `sub_08008854` (bit 20); 25-28 Fan4/Fan5 (`0x2000c87d`/`0x2000c87e`); 23/24 Fan3 (`0x2000c885`).
- <a id="render-checks"></a>**Render checks** (factory HMI in the emulator, RAM seeded after boot):
  - Charge p1: `0x2000cddc = (87<<16)|573` → `System Charge Volt Limit: 57.3V`, `System Charge SOC Limit: 87%`.
  - Application p2: `0x2000cdd4 = (88<<16)|567` → `PVChg First Stop Volt:56.7V`, `PVChg First Stop SOC: 88%`.
  - Common p2: `0x2000cdc8 = (42<<24)|(1<<16)|(33<<8)|27` → `Buzzer On ExCfg Enable: ✓`; Charge p3 → `Gen Cool Time: 4.2Min`.
  - Charge p3: `0x2000d192 = 1` → `Gen Quick Charge Start: ✓`.
  - Application p1/p3: `0x2000c881 = 0x14` (HR 226 b2, b4) → `N-PE Connect (Inner): ✓`, `Grid CT Connection: ✓`.
  - Other: fans as above.
  - DisCharge p1-p3, **Volt mode** (`0x2000c88f = 0x80`): `0x2000c8da = 455` → `Battery Warning Volt: 45.5V` (HR 162); `0x2000c8de = 410` → `Discharge Cut-off Volt: 41.0V` (HR 100); `0x2000c903 = 467` → `On Grid EOD Volt: 46.7V` (HR 169); `0x2000cdc8` byte 0 = 27 → `Recovery Threshold Volt: 2.7V`; `0x2000c880 = 0xA0` → `Smart Load Enable ✓`, `Grid Always On ✓`, `AC Couple Enable ☐` (HR 179 b13/b15 set, b11 clear); `0x2000c8a2/a4 = 531/497` → `53.1V`/`49.7V`; `0x2000c8aa/ac = 505/545` → `50.5V`/`54.5V`.
  - DisCharge **SOC mode**: seeded renders did not reach the page in the harness (the route landed on the Other page content three times — a harness gap, see provenance.md › Harness limits). The SOC fields rest on the drawer trace plus the unseeded crawl, which shows exactly the getter's boot values: `Battery Warning SOC 20%` (HR 164), `Recovery Threshold SOC 10%` (HR 253), Smart Load `0.5kW` / `90%` / `60%` (HR 217/215/216), AC Couple `50%` / `90%` (HR 220/221).

### Terminology / discrepancies

- No PDF names exist for HR 199-255; the field names are ours, from HMI labels.
- **HR 226 bit 15 is not in the settings word:** it comes from the runtime byte `0x2000d192` (written by the quick-charge editor and by `sub_0801887c`), i.e. a command/state flag rather than a persisted setting.
- **HR 204 duplicates HR 147** (same RAM `0x2000c8cc`).
- **`System Charge SOC Limit` (HR 227) and `PVChg First Stop SOC` (HR 75) default to 101 %**, the editors' "disabled" sentinel (max 101).
- HR 224/225/229/234/255 are served but no HMI field, PDF row or manual entry names them.
- The PDF's `BatLowBack*` (HR 163/165, "recovery point") and the HMI's `Recovery Threshold SOC/Volt` (HR 253/254) are different registers on this image — the latter is a *margin* (default 10 % / 3.0 V), not an absolute level.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **No test yet.** None of HR 199-255 is in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.
