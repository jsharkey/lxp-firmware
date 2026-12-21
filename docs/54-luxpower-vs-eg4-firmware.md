# EG4 ↔ Luxpower: model mapping and how far the firmware diverges (12000XP first)

**Question.** Are the EG4 12000XP, 18kPV and 6000XP rebadged Luxpower inverters,
and if so, how different is EG4's firmware from Luxpower's own?

**Short answer.**

- ✅ **Same vendor, same firmware families.** Luxpower's update server serves the
  same model codes (`ceaa`, `FAAB`, `ccaa`, `CBAA`) under the same device types EG4
  uses (`SNA_US_12K`, `LXP_LB_8_12K`, `SNA_US_6000`). Every file name that both
  servers carry has the same CRC32. For every pair we downloaded, the images are
  **byte-identical**. That includes every image this repo has researched except the
  canonical 12000XP `ceaa-07xx_vE_260214`.
- ✅ **The 12000XP 07 image is an EG4 branch.** Luxpower never published a
  `ceaa-07xx`. Its newest is **`ceaa-06xx_vE_260117`** (com) +
  **`CEAA-xx08_vE_260128`** (DSP), released as `ceaa-0608`. EG4's `ceaa-0709` says
  it is "based on `ceaa-0607`". The 06 → 07 com delta is about **6 % of
  instructions**. It carries EG4's features (generator timers, max-grid-input
  limit, quick charge, recovery thresholds and others) and EG4-flavoured defaults.
  It changes no core architecture.

Images are private, in `lxp-factory`. This doc carries only facts: names, hashes,
addresses, similarity figures and register values.

## 1. Model mapping

The strongest evidence is the vendor's own device-type codes. EG4's app and
Luxpower's app talk to the same back end (`…/WManage/web/maintain/appLocalUpdate`),
one on `monitor.eg4electronics.com` and one on `server.luxpowertek.com`. Both use
the same `firmwareDeviceType` keys.

| EG4 model | device type (both servers) | Luxpower model (web) | firmware codes (com / DSP / MPPT) | evidence |
|---|---|---|---|---|
| **12000XP** (off-grid, 12 kW) | `SNA_US_12K` | **SNA-US 12K** (`SNA12K-US`) | `ceaa-NNxx` / `CEAA-xxNN` | ✅ same device type + byte-identical 03/04/05 images; spec sheets match (24 kW PV, split phase) |
| **18kPV** (hybrid, 12 kW AC) | `LXP_LB_8_12K` | **LXP-LB-US 12K** (`GSL-H-12KLV-US`) | `FAAB-NNxx` / `FAAB-xxNN` Para075 + `fAAB-xxNN` Para375 | ✅ same device type + byte-identical `FAAB-1Bxx`; spec sheets match (18 kW PV, 200 A passthrough) |
| **6000XP** (off-grid, 6 kW) | `SNA_US_6000` | **SNA-US 6000** | `ccaa-xxNNxx` / `CCAA-xxxxNN` / `CBAA-NNxxxx` | ✅ same device type + byte-identical `ccaa-1C1212` triple; forum users call it "SNA-US 6000 (aka 6000XP)" |

Notes:

- ⚠️ **`ccaa` is the 6000XP, not the 12000XP.** `fw_archive.py`'s family
  classifier puts `ccaa*` under `12000XP_SNA_US_12K`. The server lists
  (`SNA_US_6000` → `ccaa-xx15xx`, `CCAA-xxxx15`) and the changelogs
  (`ccaa-1C1212` = MPPT `1C`, com `12`, DSP `12`) put it on the 6000XP. Read
  `catalog.csv`'s "family" column with that in mind.
- The Luxpower server also carries model families EG4 doesn't ship here: `cfaa`
  (SNA 12K EU), `chaa`/`ciaa` (SNA3 Gen3), `cBAA`/`cBaa` (SNA 3-6K / LPF5K), `AAAA`,
  `AAAB` and `ACAB` (hybrids), `GAAA`/`GBaA` (three-phase "trip") and more. It holds
  427 records (recordIds 1–1474), against EG4's 126.
- Web sources give only "similar" or "same specs". None states an official
  rebadge. The firmware evidence below settles it.

## 2. Same images on both servers

Method: sweep `getUploadFileAnalyzeInfo` on Luxpower's server, then compare
`(fileName, crc32)` with EG4's `catalog.csv`. Where the CRCs matched, download
from both and `cmp` the flat images.

| EG4 family | rows also on Lux server (same CRC32) | byte-compared (all identical) |
|---|---|---|
| 12000XP `ceaa`/`CEAA` + 6000XP `ccaa`/`CCAA` (catalog's "12000XP" family) | 18 / 23 | `ceaa-03xx_CommApp_vE_241104`, `ceaa-04xx_vE_app_241219`, **`ceaa-05xx_com_vE_250325`** (Lux name `ceaa-05xx_vE_250325`), `CEAA-xx05_vE_241219`, `CEAA-xx07_dsp_vE_250325`, **`ccaa-xx12xx_comm_250806`**, `CCAA-xxxx12_dsp_251010_3` |
| 18kPV `FAAB`/`fAAB` | 28 / 40 | **`FAAB-1Bxx_20240528_App`** |
| MPPT `CBAA` | 5 / 5 | `CBAA-1Cxxxx_mppt_250805` |
| 18kPV external `EXT2`/`EXT3` | 2 / 2 | — |
| LCD (DWIN) files | 0 / 40 | — the LCD is branded: Lux ships `…_S12KLux_…`, EG4 ships `…_S12KEG4_…` / `S12KEG4MINUS` / `FlexBoss` |
| battery BMS | 0 / 8 | — (EG4's own packs) |

**Not on the Lux server** (EG4 builds, or ones Lux re-released under a new date):
`ccaa-xx14xx_260122` and `CCAA-xxxx14_260214`; `ccaa-xx15xx_260519` (Lux has a
different `ccaa-xx15xx_260520`); `FAAB-17xx`/`xx17`; `FAAB-1Exx_20241120_V3`
(Lux has `…_20241217_V4`); `FAAB-20xx…(5950-6010Hz)`; `FAAB-21xx_20250429`;
`FAAB-xx27` Para (Lux has `xx28`); and the EG4-only `ceaa-07xx` / `CEAA-xx09` pair,
which is on neither server.

No brand string (`EG4`, `Lux…`) appears in any of the com images (05, 06, 07).
Branding lives in the LCD files, the default settings (§4) and the cloud
platform, not in a com build switch.

**Changelog lineage.** The server changelogs come in two streams: `platform=EG4`
(codes prefixed `EG4_`) and `DEFAULT` (what Luxpower's own platform returns).
For the 12000XP they stay together through 05 (`EG4_ceaa-0507` and `ceaa-0507`
are the same image). Then they split: `DEFAULT` goes to `ceaa-0608`, two items
("optimize encryption of subsequent updates", "PV first-activation charge
limit"), while `EG4` goes to `EG4_ceaa-0709`, "based on `ceaa-0607`", 15 items.
No `0607` image appears on either server.

## 3. Deep dive: 12000XP com, Lux `ceaa-06xx_vE_260117` vs EG4 `ceaa-07xx_vE_260214`

| | Lux 05 (shared) | **Lux 06** | **EG4 07** (canonical) |
|---|---|---|---|
| record / source | EG4 188 = Lux 1185 | Lux 1375 | `lxp-factory/12000xp/arm-firmware` |
| flat md5 (`hex2bin.py`) | `28de0fe04cca6bb8329cdbb735921671` | `9ee5203e46612da601ad87483843d6d8` | `fc5b44bd13f6e3494e6f6cd67d70ad38` |
| App vectors | `0x08005000` (SP `0x2000ae70`, reset `0x0802efb9`), **plus a bootloader** at `0x08000000` | `0x08005000` (SP `0x2000e430`, reset `0x0802edb5`) | `0x08005000` (SP `0x2000dfd8`, reset `0x08030001`) |
| App present bytes | 233 328 (+10 752 bootloader) | 231 051 | 238 856 |
| functions (`recurse.py`) | 1 083 | 1 005 | 1 035 |

### 3a. Static: function-level diff

Tool: `recurse.py` symbol lists on each image, then a function matcher (scratch
script, not committed). Each function is tokenised as mnemonic plus operands,
with branch targets masked. A literal-pool load becomes its class (RAM, code,
flash or peripheral address) or, when it points at a C string, the string itself.
Struct displacements are masked too. Functions are paired by exact token hash,
then by best `difflib` ratio (≥ 0.5). "Weighted similarity" is Σ(ratio × insns)
over matched functions ÷ matched insns.

| pair | identical funcs | changed | only-left / only-right (insns) | **weighted similarity** |
|---|---|---|---|---|
| Lux 05 → Lux 06 | 854 | 101 | 128 (4 592) / 50 (3 540) | **0.982** |
| **Lux 06 → EG4 07** | 781 | 199 | 25 (3 672) / 55 (3 268) | **0.937** |

- **Lineage: EG4 07 is built on the Lux 06 code.** 98 functions changed from
  05 to 06. In 07, 47 of them are identical to the 06 version, 25 are closer to
  06 and 18 are ties. The 8 that look closer to 05 are encoding noise when
  inspected (`ldr` vs `ldr.w` as literal-pool distance changes, register
  allocation). None is a real reversion. *(Static; medium-high.)*
- **Link order moved.** The large Modbus handlers sit at `0x08033bd0`/`0x08033d28`
  in Lux 06 but at `sub_0801f438`/`sub_0801f596` in EG4 07. So 07 is not a binary
  patch of 06, but a rebuild with the module order changed. The settings record
  moved too: HR 0's halfword is at `0x2000cd1f` on Lux 06 (found dynamically)
  against `0x2000c867` on EG4 07 (`0x2000c85c+0xb`). **No RAM or flash address
  transfers between them.**
- **Where the 6 % lives** (biggest changed, EG4 07 names; ratio, insns 06→07):
  HR read `sub_0801f438` (0.74, 4232→4869) and HR write `sub_0801f596`
  (0.74, 4109→4744), which serve the new settings; `sub_08018d44` (0.84,
  1900→2034); the HR getter `sub_0801d48c` (0.87, 762→905); the sanitiser
  `sub_08013808` (0.88, 889→1006); the IR getter `sub_0801deec` (0.93,
  1281→1405); `sub_080172d0` (0.81); the HR 0x2c byte store `sub_08012f06`
  (0.77, 154→236); the config-push block-0 filler `sub_08026830` (0.97,
  1236→1319); `fn_Smart_Load` / `fn_AC_Couple` (0.76 / 0.74).
- **New in 07, no counterpart in 06** (6-gram token containment in the other
  image ≈ 0): `sub_0801319a` (277), `sub_08024d34` (217, parallel settings sync),
  `sub_0801887c` (201, enable-deriver), `sub_0800f1dc` (152, boot-time HMI task
  copy), `sub_08012944` (131, power-rating words), `sub_08012bae` (101, battery
  defaults loader), `sub_08035474` (101, health/AC-First evaluator →
  IR 125/126), `sub_08024c34`, `sub_08025a2a` (parallel adopt), `sub_08034b24`.
  Some of these may be 06 code restructured past what token matching can see.
  "No counterpart" is the matcher's verdict, not proof the logic is absent from 06.
  *(Static; medium.)*
- **Strings.** Every HMI string that [`docs/11`](11-12000xp-revisions.md) lists as
  "new in 07" is **absent from Lux 06**. That covers the EG4 changelog features
  (`Gen Charge Time:`, `Gen Cool Time:`, `Gen Quick Charge Start:`,
  `Max Grid In Power:`, `Quick Charge Start:`, `System Charge SOC/Volt Limit:`,
  `Recovery Threshold SOC/Volt:`, `Buzzer On ExCfg Enable:`, `Psmart:`,
  `Peps_port:`, `Pgrid_side:`). It also covers the three docs/11 guessed "likely
  arrived in 06xx": `PVChg First Stop SOC:`, `PVChg First Stop Volt:` and
  `Hybrid Mode:`. **That guess is wrong for Luxpower's 06**: all three are
  07-only. Lux 06's only new HMI string over 05 is `LED Light Factor:`, which 07
  keeps. `PV&AC Take Load Jointly:` is in Lux 06 but not in EG4 07.

### 3b. Dynamic: the whole Modbus surface, cold boot

Tool: `tests/regsweep_contract.py`'s `FactoryBackend` (USART3 register slave,
same CAN + RTC seed), run on each image with its own `recurse.py` symbols, over
IR 0-159, IR 5000-5126 and HR 0-255 (543 registers).

⚠️ **Harness caveat.** On Lux 05 and Lux 06 one 40-register chunk per boot
sometimes went **silent**, and the framing probes did too, after the first few
transactions (HR 120-159 on 06, HR 200-239 on 05). The EG4 07 image never does
this. Re-reading each such chunk on a **fresh boot** answers it, and the values
match EG4 07's. So it is a harness/restore artefact, not missing registers. Read
those non-07 images with fresh boots.

Result: **529 of 543 registers read the same.** The 14 that differ:

| reg | Lux 06 | EG4 07 | why |
|---|---|---|---|
| HR 9 | `0x0600` | `0x0700` | com firmware version byte (05 reads `0x0500`) |
| HR 0 | `0x8AC0` | `0x9AC0` | **default Lithium Type** (b10-14): **2 `Pylon`** on Lux, **6 `Lux`** on EG4 |
| IR 80 | 1034 | 1050 | echo of HR 0 b10-14 (bits 2-6), follows the brand |
| IR 97, 101, 103 | 150, 0, 0 | 20048, 7700, 231 | BMS decode under the brand preset (below) |
| IR 5 | 77 | 24653 (`0x604D`) | 07 packs **SOH** in the high byte; 06 serves SOC only |
| HR 75 | 0 | 101 | 07-new `PVChg First Stop SOC` (served as HR 75) |
| HR 201 | 0 | 595 | 07-new `PVChg First Stop Volt` |
| HR 253 / 254 | 0 / 0 | 10 / 30 | 07-new `Recovery Threshold SOC / Volt` (changelog #7) |
| HR 176 | **24000** | **240** | Lux 06: W (as the Modbus PDF says); EG4 07: **0.1 kW**, the new `Max Grid In Power` (changelog #4) |
| IR 77 | 0 | 32 | 07's `sub_0801a678` always sets bit 5 ([`IR077`](wiring/ARM-UART5-dongle/IR077-ACInputType.md)) |
| IR 125 | `0x0901` | `0x8901` | health word `d890` bit 15 (07's new `sub_08035474` area) |

**Brand-preset test (dynamic, both directions).** Poke HR 0 b10-14 in RAM after
boot, before the CAN seed:

- EG4 07 forced to brand **2** → IR 80/97/101/103 = **1034/150/0/0**, exactly
  Lux 06's values.
- Lux 06 forced to brand **6** (HR 0 at `0x2000cd1f`) → **1050/20048/7700/231**,
  exactly EG4 07's.

So those four registers are a **default-setting difference, not a code
difference**. IR 5 does not follow the brand: under brand 6, Lux 06 still serves
77. The SOH byte is a real 07 code change. It fits EG4 changelog #8, SOH reporting.
*(Dynamic, both images; high for the brand link, medium for the #8 attribution.)*

### 3c. DSP: EG4 `CEAA-xx09_vE_260113` vs Lux `CEAA-xx08_vE_260128` — open

EG4's xx09 is dated **before** Lux's xx08, so the numbering is per stream, not a
timeline. An 8-word shingle Jaccard (address-sensitive, a weak metric on C28x)
gives Lux 06↔07 0.33, 07↔08 0.41, 06↔08 0.27, but **xx09 ↔ any Lux DSP ≈ 0.12–0.13**.
That hints that xx09 diverges more than consecutive Lux DSPs do. The metric can't
separate real change from relocation, though, so **this is unresolved**. (xx09 is
a vendor-format hex read with `tools/dsp_hex2bin.py`; the Lux DSPs are the
archiver's re-emitted hex, with byte address = 2 × word address and each word
high byte first. The first words agree, so the conversions line up.)

## 4. What this means for the project

- **Everything the repo proved on `FAAB-1Bxx` (18kPV) and `ccaa-xx12xx` (6000XP)
  already holds for the Luxpower LXP-LB-US 12K and SNA-US 6000.** They are the
  same bytes. The same goes for the 05-era 12000XP work and the Luxpower
  SNA-US 12K.
- **For the 12000XP, the Luxpower build differs from EG4 07 in the EG4 feature
  set**: the HRs listed above, the generator timers, the HMI rows, the SOH byte,
  the HR 176 unit, and parallel/battery defaults code. It also differs in
  **defaults** (Lithium Type 2 vs 6). A variant descriptor could model
  "Lux 06 vs EG4 07" as a **firmware-revision axis plus a defaults table**,
  alongside the model axis in `include/inv/variant.h`. Don't treat it as a separate
  product.
- **Lux 06 is a usable second oracle.** It boots in the same harness (App at
  `0x08005000`, same `ArmSim`) with its own symbols. A behaviour that matches on
  both 06 and 07 is generic Luxpower. One that differs is a candidate EG4 feature
  or quirk.

## 5. Correction to docs/11 and reference/README: the 05 image has a bootloader

[`docs/11`](11-12000xp-revisions.md) and [`reference/README`](../reference/README.md)
describe `ceaa-05xx_com_vE_250325` as **monolithic**, with App vectors at
`0x08000000`. That is incomplete. The 05 `.hex` holds **two** images:

- a ~10.5 KB **bootloader**, `0x08000000–0x080029FF` (SP `0x200008d0`, reset
  `0x08002981`, the same SP as the 6000XP `ccaa-xx12xx` bootloader). It carries
  the literal `0x08005000` at `0x08000950` / `0x08000f2c`;
- an **App at `0x08005000`**: vector table SP `0x2000ae70`, reset `0x0802efb9`
  (the usual `ldr;blx`→`SystemInit`, `ldr;bx`→`__main` stub), with its own
  `0x08005000` VTOR literal at `0x08016128`.

So the "05 → 07 moved to bootloader + App" headline is really "the 05 file
bundles the bootloader, the 07 file is App-only". The App base was `0x08005000`
in both, and in the Lux 03/04/06 App-only files too. Emulating 05 from
`0x08000000` still works because the bootloader jumps to the App. *(Static:
vector tables + reset stubs + VTOR literals; high.)* RAM-layout deltas between
05 and 07 in reference/README are unaffected.

## 6. Next (hand-off)

- ✅ **6000XP:** EG4 `ccaa-xx15xx_260519` vs Lux `ccaa-xx15xx_260520`: done, §7.
- **18kPV:** EG4 and Lux share `FAAB-27xx_20260330_App` (same CRC). The Para075
  differs (EG4 `xx27_20260330` vs Lux `xx28_20260414`). Since the 1Bxx reference
  is identical on both, no 18kPV deep dive is needed for the reference itself.
- 12000XP: decode the DSP xx09 vs xx08 delta properly (C28x disassembly).

§7 follows the sources.

Sources for the model names (web, not rating signals): Luxpower SNA-US 12K and
LXP-LB-US 12K spec sheets (luxpowertek.com), the EG4 12000XP / 18kPV / 6000XP
spec sheets, solarpowerstore.ca ("Luxpower or EG4?"), diysolarforum.com threads.

## 7. 6000XP: EG4 `ccaa-xx15xx_260519` vs Lux `ccaa-xx15xx_260520` (release `ccaa-1E1515`)

The pair both servers list today for `SNA_US_6000`. The version numbers match (com
`v2 = 21`, MPPT `CBAA-1E` `v3 = 30`), the dates are one day apart, and the CRCs differ.

| part | EG4 (recordId) | Lux (recordId) | result |
|---|---|---|---|
| MPPT | `CBAA-1Exxxx_260214` (233) | same name (1426) | ✅ byte-identical (hex `cmp`) |
| DSP | `CCAA-xxxx15_260519` (264) | same name (1423) | ✅ byte-identical (hex `cmp`) |
| com | `ccaa-xx15xx_260519` (262) | `ccaa-xx15xx_260520` (1422) | **App differs in 3 bytes** |

**Packaging.** EG4's com file is **App-only**: `0x08005000–0x0802b0d7`,
`0x08031800–0x0803bcff`, `0x0803f600–0x0803f7ff`, 198 616 bytes. Lux's adds
`0x08000000–0x080029ff` plus the block `0x08004e00–0x08004fff`, 209 880 bytes.
That added range is **byte-identical to the bootloader in the researched
`ccaa-xx12xx_comm_250806`**, and the 512-byte `0x08004e00` block is all `0xFF`.
It is the same "App only vs bootloader + App" packaging split as the 12000XP's
07 vs 05 files (§5).

**The whole App delta is 3 bytes, all in one HMI routine** (`tools/hex2bin.py` of
both + byte compare from `0x08005000`):

| addr | EG4 260519 | Lux 260520 |
|---|---|---|
| `0x08007e0c` | `cmp r0, #22` | `cmp r0, #23` |
| `0x08007e56` | `cmp r0, #22` | `cmp r0, #23` |
| `0x08007e60` | `movs r0, #21` | `movs r0, #22` |

The routine is the front-panel **setting 03 Lithium-brand stepper**, the value
that becomes HR 0 bits 10-14. With battery type = lithium (edit byte
`0x2000aacd` = 2), Up moves the edit value at `0x2000aace` (min/max
`0x2000aae9`/`0x2000aaea`) and, once it lands in [limit, 30), jumps it to 30.
Down from that range sets it to limit − 1. So:

- **EG4 260519:** the panel offers brands **0–21, 30, 31**.
- **Lux 260520:** the panel offers **0–22, 30, 31**. Brand **22** becomes reachable.

**Proof.** The identical routine sits at `0x08007df6` in the researched
`ccaa-xx12xx_comm_250806`, with the EG4 bounds (22/21) and RAM `0x20007476`
(value) / `0x20007475` (battery type) / `0x20007491`/`0x20007492` (min/max). Driven
in `tools/seg6k.py`'s emulated segment LCD on that image, setting 03 → Enter ×2
shows the boot brand **6** in the battery area. Up then steps 7 … **21 → 30** → 31 →
0 (wrap), and Down steps 31 → 30 → **21**. *(Dynamic on `ccaa-xx12xx`. Applying it
to the two `15xx` builds is static: same routine, same instruction shape, only the
RAM base and the bounds differ. High.)*

**What brand 22 is.** EG4's changelog for this release (`EG4_ceaa-1E1515`,
2026-07-06) leads with *"Added support for BASCO battery protocol (Battery Brand
Setting 22)"*. Luxpower's `DEFAULT` changelog for `ccaa-1E1515` (2026-06-29) does
not mention BASCO. So **the build EG4 serves cannot pick the BASCO brand from the
front panel, and Luxpower's rebuild a day later can.** Everything else in the App,
the Modbus write path included, is byte-identical. Whatever BASCO support the
firmware has is the same in both, and brand 22 can still be set over Modbus/app
(HR 0 bits 10-14; on `ccaa-xx12xx` that field accepts 0-31, see
[`HR000_001`](wiring/ARM-UART5-dongle/HR000_001-model-code.md)). That 15xx accepts
22 over Modbus is inferred from the identical code, not run. Logged as
[docs/31 Q30](31-factory-quirks.md).

**Inference, not proven:** the Lux 260520 build looks like a one-line rebuild that
widens the panel range for the new brand. EG4 published the 260519 build from the
day before. Nothing in the images says whether that was deliberate.

**Context: how far `15xx` is from the researched `12xx`.** Same matcher as §3a,
`ccaa-xx12xx` (whole flat, bootloader included) vs EG4 `ccaa-xx15xx`: 510 identical
functions, 83 changed, weighted similarity **0.938**. That is about the same
distance as 12000XP Lux 06 → EG4 07. The 6000XP com has almost no ASCII, so there
is no string diff to lean on. No `12xx` App address transfers to `15xx`; the brand
stepper alone shows RAM moved `0x200074xx` → `0x2000aaxx`.

**For the project:** for the 6000XP, EG4 and Luxpower firmware are the same
product. Even their newest builds differ only in which brand indexes the front
panel can step to. A 6000XP target of ours should let the panel reach every
supported brand (the Lux behaviour), unless the decision in Q30 says otherwise.
