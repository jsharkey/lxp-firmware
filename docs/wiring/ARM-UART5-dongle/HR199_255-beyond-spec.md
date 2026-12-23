# HR 199-255 — registers served past the Modbus PDF (12000XP extensions)

> **Dongle Modbus**, holding registers (func `0x03`/`0x06`). Authoritative. [Index](registers.md) · [write order and cross-register rules](write-order.md) (they win over any fixed write range here) · [method and rating scale](provenance.md) · [all fields](fields.md)

## Fields

| reg | field | name | description | metadata source |
|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | PV-charge-first stop voltage | Battery voltage that ends PV-charge-first (charge priority), 0.1 V. 12000XP editor 40.0-59.5 V, boot 59.5 V; 18kPV writes 48.0-59.0 V; 6000XP writes 40.0-59.5 V. Its SOC partner is HR 75. On the 12000XP and 6000XP it acts only inside an AC First window (HR 152-157), where PV then powers the loads instead of the battery, which needs hybrid mode ([trace](HR064_089-charge-discharge-schedule.md#what-hr-75-and-hr-201-stop-on-the-xps)); see HR 75 for the firmware that ignores it. | HMI trace |
| HR 202 | ForcedDischgStopVolt | Forced-discharge stop voltage (18kPV) | 18kPV only: the battery voltage at which forced discharge stops, 0.1 V, writes 40.0-56.0 V. Not served on the 12000XP or 6000XP. The stop behaviour is not traced. | HMI trace |
| HR 203 | GridRegulation | Grid regulation / safety standard (18kPV) | 18kPV only: the grid safety standard, an enum 0-31 (0 `UL1741&IEEE1547`, 1 `HECO`, 2 `USA(rule21)`, … 31 `Regulation6`). Writes are gated by HR 1 bit 3: set → only 0, 1, 2, 5, 6; clear → 3, 4, 7-31. | HMI trace |
| HR 204 | BatCapacityMirror | battery capacity (mirror of HR 147) | Battery capacity in Ah (unit medium on the 12000XP). On the 12000XP and 6000XP it reads the same RAM as HR 147 (12000XP `Lead-acid Capacity`); on the 18kPV it is a separate store (`Lead capacity(Ah)`, writes 50-5000), HR 147 not being served there. 6000XP writes 1-65535. | HMI trace |
| HR 205 | GridType | Grid type (18kPV) | 18kPV only: grid type enum, 0 240V/120V, 1 208V/120V, 2 240V, 3 230V, 4 200V/100V. Writes gated by HR 1 bit 3 (set → 0-1, clear → 3-4; 2 never accepted); writing 0 also sets HR 90 EPS voltage to 240. | HMI trace |
| HR 206 | PeakShavingPower1 | Grid peak-shaving power 1 (18kPV) | 18kPV only: grid peak-shaving power limit for set 1, 0.1 kW, 0-25.5 kW. Writes are refused unless peak-shaving (HR 179 bit 7) is enabled. How the limit is enforced is not traced. | HMI trace |
| HR 207 | PeakShavingStartSOC1 | Peak-shaving start SOC 1 (18kPV) | 18kPV only: battery SOC that starts peak-shaving for set 1, 1 %, writes 11-100. | HMI trace |
| HR 208 | PeakShavingStartVolt1 | Peak-shaving start voltage 1 (18kPV) | 18kPV only: battery voltage that starts peak-shaving for set 1, 0.1 V, writes 40.1-59.0 V. | HMI trace |
| HR 209 | PeakShavingT1Start | Peak-shaving window 1 start (lo hour, hi minute) (18kPV) | 18kPV only: start of peak-shaving window 1, low byte hour (≤ 23), high byte minute (≤ 59). What the window does (the Overview: halts grid charging) is not traced. | HMI trace |
| HR 210 | PeakShavingT1End | Peak-shaving window 1 end (lo hour, hi minute) (18kPV) | 18kPV only: end of window 1, same encoding as HR 209. | HMI trace |
| HR 211 | PeakShavingT2Start | Peak-shaving window 2 start (lo hour, hi minute) (18kPV) | 18kPV only: start of window 2, same encoding. | HMI trace |
| HR 212 | PeakShavingT2End | Peak-shaving window 2 end (lo hour, hi minute) (18kPV) | 18kPV only: end of window 2, same encoding. | HMI trace |
| HR 213 | SmartLoadStartVolt | Smart load start voltage | Smart load turns on when battery voltage is at or above this (Volt mode, HR 120), 0.1 V. Default 54.0 V on all three models; 12000XP editor ≥ max(HR 214 + 2.0 V, 40.0 V), ≤ 59.0 V; 18kPV writes 50.0-59.0 V; 6000XP writes HR 214 + 2.0 V to 59.0 V. | HMI trace |
| HR 214 | SmartLoadEndVolt | Smart load end voltage | Smart load turns off when battery voltage drops below this (stays on at exactly the value), 0.1 V. Default 48.0 V; 18kPV writes 40.0-52.0 V; 6000XP writes 40.0 V to HR 213 − 2.0 V. | HMI trace |
| HR 215 | SmartLoadStartSOC | Smart load start SOC | Smart load on-threshold in SOC mode, 1 %, default 90. 12000XP editor ≥ HR 216 + 5, ≤ 100; 18kPV writes 65-100; 6000XP writes HR 216 + 5 to 100. | HMI trace |
| HR 216 | SmartLoadEndSOC | Smart load end SOC | Smart load off-threshold in SOC mode (off below it), 1 %, default 60. 18kPV writes 0-85; 6000XP writes 0 to HR 215 − 5. | HMI trace |
| HR 217 | SmartLoadStartPVPower | Smart load start PV power | Least PV power for smart load, 0.1 kW, 0-25.5 kW, default 0.5 kW. On the 12000XP the load stays engaged while ⌊PV / 100 W⌋ > HR 217 (600 W on, 599 W off at the default), not checked in Battery or PV off-grid. The 6000XP manual's `.05kW` default is a misprint for 0.5 kW. | HMI trace |
| HR 218 | PeakShavingStartSOC2 | Peak-shaving start SOC 2 (18kPV) | 18kPV only: peak-shaving SOC for set 2, 1 %, writes 11-100. Sources differ on its role (the Overview: a second start point; the Menu Map and v2.4.2: where peak-shaving stops); the role is not traced. | HMI trace |
| HR 219 | PeakShavingStartVolt2 | Peak-shaving start voltage 2 (18kPV) | 18kPV only: peak-shaving voltage for set 2, 0.1 V, writes 40.1-59.0 V; role as for HR 218 (not traced). | HMI trace |
| HR 220 | ACCoupleStartSOC | AC couple start SOC | AC coupling starts when SOC is at or below this (SOC mode), 1 %, default 50 (12000XP, 6000XP). 12000XP editor 0 … min(HR 221, 101); 18kPV writes 0-100; 6000XP writes 0 to HR 221. On the 12000XP the controller acts only in Battery off-grid, unless HR 21 b15 export is on. | HMI trace |
| HR 221 | ACCoupleEndSOC | AC couple end SOC | AC coupling stops when SOC is at or above this, 1 %, default 90 (12000XP, 6000XP; 6000XP writes HR 220-101). On the 18kPV the default is 255 and writes are 101-255; whether that means "off" is not settled. | HMI trace |
| HR 222 | ACCoupleStartVolt | AC couple start voltage | AC coupling starts when battery voltage is at or below this (Volt mode), 0.1 V, default 50.0 V. 12000XP editor 40.0 V … min(HR 223, 59.0 V); 18kPV writes 40.0-59.5 V; 6000XP writes 40.0 V to HR 223. | HMI trace |
| HR 223 | ACCoupleEndVolt | AC couple end voltage | AC coupling stops when battery voltage is at or above this, 0.1 V, default 54.0 V (12000XP, 6000XP; 6000XP writes HR 222 to 59.0 V). The 18kPV accepts 61.5-80.0 V, above the other models' range; why is not traced. | HMI trace |
| HR 224 | (unknown) | runtime word `0x2000d0ea` | Served, meaning unknown. 12000XP: runtime word `0x2000d0ea`; 18kPV and 6000XP serve a RAM word and refuse every write. | firmware trace |
| HR 225 | (unknown) | settings word `+0x2c` | Served, meaning unknown: settings word `+0x2c` on the 12000XP; the 18kPV and 6000XP store any word written. | firmware trace |
| HR 226 b2 | GridCTConnection | Grid CT connection | Enables the grid-side CT (12000XP `Grid CT Connection`; checking it shows the CT ratio and direction rows). It also reaches the DSP, where (static analysis only) it turns on grid-CT sharing in a parallel system. The 6000XP's LCD shows it under setting 23 (`CT SET`). Stored on the 18kPV with no screen. | HMI trace |
| HR 226 b3 | RunWithoutGrid | Run without grid (18kPV) | 18kPV `Run without grid` checkbox (Advanced page); the 18kPV sources say it is for systems with no AC input, which is not traced. Not in the 12000XP trace; the 6000XP stores it, no screen. | HMI trace |
| HR 226 b4 | NPEConnectInner | N-PE connect (inner) | Turns the inverter's internal neutral-to-ground bond on or off (a fixed bond, per the manuals; the relay action is not traced). 6000XP factory restore leaves it clear (off), which agrees with Lux p.35 and not with the 6000XP manual v1.7.3's "Enable" default. No 18kPV screen. | HMI trace |
| HR 226 b15 | GenQuickChargeStart | Generator quick charge start | 12000XP `Gen Quick Charge Start` flag. Not a stored setting: bit 15 is filled from runtime byte `0x2000d192` bit 0, written by the quick-charge editor and by firmware. What it starts is not traced. Stored on the 18kPV and 6000XP with no screen. | firmware trace |
| HR 227 | SystemChargeSOCLimit | System charge SOC limit | Whole-system cap on battery SOC during charging, 1 %, 10-101, where 101 (the default) means no limit. 12000XP and 6000XP (LCD setting 36); 18kPV stores a byte (default 101, writes 10-255) with no screen. Enforcement is not traced. | HMI trace |
| HR 228 | SystemChargeVoltLimit | System charge voltage limit | Whole-system cap on battery voltage during charging, 0.1 V, 40.0-59.5 V, default 59.5 V on all three models. Enforcement is not traced. | HMI trace |
| HR 229 | (unknown) | settings word `+0x84` | Served, meaning unknown: settings word `+0x84` on the 12000XP (boot 360); 6000XP accepts 1-65535; not served on the 18kPV. | firmware trace |
| HR 232 | PeakShavingPower2 | Grid peak-shaving power 2 (18kPV) | 18kPV only: grid peak-shaving power limit for set 2, 0.1 kW, 0-25.5 kW; writes need HR 179 bit 7, as HR 206. | HMI trace |
| HR 234 | (unknown) | runtime word `0x2000d178` | Served, meaning unknown: runtime word `0x2000d178` on the 12000XP; the 18kPV refuses writes, the 6000XP takes any word. | firmware trace |
| HR 237 | GenCoolTime | Generator cool-down time | Generator cool-down time, in 0.1 min on every model (12000XP renders `4.2Min` from 42; editor 0-99.9 min). On the 18kPV it is how long the inverter keeps off the AC input after a generator run ends, on top of a fixed 2 min unloaded run; values under 4 act as 4 (0.4 min), and it needs release FAAB-1818 or later. The XPs run the same two timers. The 18kPV stores a byte (default 4, writes 1-255) and the 6000XP 0-255, both with no screen. | HMI trace |
| HR 246 lo b0 | Fan3Slope | Fan 3 slope enable | Fan 3 slope enable (bit 0 of HR 246 low byte), 12000XP only. Stored, served and validated, but the fan task never reads it and no HMI page draws it: no effect on this model. | firmware trace |
| HR 246 lo b1-7 | Fan3MaxSpeed | Fan 3 max speed | Fan 3 max speed, 1 %, 10-100 (write-probed), 12000XP only; no effect, as Fan3Slope. | firmware trace |
| HR 246 hi b0 | Fan4Slope | Fan 4 slope enable | Fan 4 slope enable (bit 0 of HR 246 high byte), 12000XP only. HR 246 is accepted only if both bytes have a max speed of 10-100 %. | HMI trace |
| HR 246 hi b1-7 | Fan4MaxSpeed | Fan 4 max speed | Fan 4 max speed, 1 %, 10-100, 12000XP only. | HMI trace |
| HR 247 b0 | Fan5Slope | Fan 5 slope enable | Fan 5 slope enable (bit 0 of HR 247), 12000XP only. HR 247 checks and stores only its low byte. | HMI trace |
| HR 247 b1-7 | Fan5MaxSpeed | Fan 5 max speed | Fan 5 max speed, 1 %, 10-100, 12000XP only. | HMI trace |
| HR 253 | RecoveryThresholdSOC | Discharge recovery threshold SOC | SOC margin above the discharge cut-off that must be regained before discharge resumes, 1 %. Boot 10 % on the 12000XP and 6000XP (= 6000XP manual's +10 %); editor / writes 2-100 %. Not the Modbus PDF's `BatLowBack*` (HR 163/165). Not served on the 18kPV. | HMI trace |
| HR 254 | RecoveryThresholdVolt | Discharge recovery threshold voltage | Voltage margin above the discharge cut-off before discharge resumes, 0.1 V. Boot 3.0 V on the 12000XP and 6000XP (= 6000XP manual's +3 V); range 1.0-25.0 V. Not served on the 18kPV. | HMI trace |
| HR 255 | (unknown) | runtime byte `0x2000d190` | Served, meaning unknown: runtime byte `0x2000d190` on the 12000XP; the 6000XP refuses every write; not served on the 18kPV. | firmware trace |
| other 199-252 | — | not served | not served on the 12000XP or 6000XP (constant 0); the 18kPV serves RAM behind 200, 233, 236, 241, 242, 244 and 245, which nothing names. Modbus PDF meaning: none (its table ends at HR 198). | firmware trace |

## Behavior

- **The Modbus PDF's holding table ends at HR 198,** so the field names here are ours, from the HMI and LCD labels, and no
  field can rate very high.
- **Some fields exist on one model only:**

  | fields | 12000XP | 18kPV | 6000XP |
  |---|---|---|---|
  | HR 202, 203, 205-212, 218, 219, 232 (forced-discharge stop, grid type and regulation, peak shaving) | — | served | — |
  | HR 246, 247 (fans 3-5) | served | — | — |
  | HR 253, 254 (recovery threshold) | served | — | served |

- **Volt / SOC pairs** (HR 213-216, 220-223): HR 120 picks which half of the pair counts (traced on the
  12000XP).
- **The 18kPV's ranges differ for the same field,** most of all AC couple end: HR 221 takes 101-255 and HR 223 61.5-80.0 V.
- **HR 204 is the same RAM as HR 147** on the 12000XP and 6000XP. The 18kPV doesn't serve HR 147, and stores HR 204 on its own.
- **Fan bytes** (HR 246, 247) use HR 178's format: bit 0 = slope enable, bits 1-7 = max speed %
  ([HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#field-layout)).

## 12000XP

> Firmware: `ceaa-07xx`.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | yes | low (user override) | 400-595 (595 = 59.5 V) |
| HR 202 | ForcedDischgStopVolt | — | — | — | no | n/a (not served) | — |
| HR 203 | GridRegulation | — | — | — | no | n/a (not served) | — |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | (150) |
| HR 205 | GridType | — | — | — | no | n/a (not served) | — |
| HR 206 | PeakShavingPower1 | — | — | — | no | n/a (not served) | — |
| HR 207 | PeakShavingStartSOC1 | — | — | — | no | n/a (not served) | — |
| HR 208 | PeakShavingStartVolt1 | — | — | — | no | n/a (not served) | — |
| HR 209 | PeakShavingT1Start | — | — | — | no | n/a (not served) | — |
| HR 210 | PeakShavingT1End | — | — | — | no | n/a (not served) | — |
| HR 211 | PeakShavingT2Start | — | — | — | no | n/a (not served) | — |
| HR 212 | PeakShavingT2End | — | — | — | no | n/a (not served) | — |
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | yes | high | max(HR 214 + 20, 400) to 590 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | yes | high | (480) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | yes | high | HR 216 + 5 to 100 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | yes | high | (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | yes | high | 0-255 (5 = 0.5 kW) |
| HR 218 | PeakShavingStartSOC2 | — | — | — | no | n/a (not served) | — |
| HR 219 | PeakShavingStartVolt2 | — | — | — | no | n/a (not served) | — |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | yes | high | 0 to min(HR 221, 101) (50) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | yes | high | (90) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | yes | high | 400 to min(HR 223, 590) (500) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | yes | high | (540) |
| HR 224 | (unknown) | — | 1 | 0 | no | low | (0) |
| HR 225 | (unknown) | — | 1 | 0 | no | low | (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | yes | high | 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | low | 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | yes | high | 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | medium | 0-1 (0) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | yes | high | 10-101 (101 = no limit) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | yes | high | 400-595 (595) |
| HR 229 | (unknown) | — | 1 | 0 | no | low | (360) |
| HR 232 | PeakShavingPower2 | — | — | — | no | n/a (not served) | — |
| HR 234 | (unknown) | — | 1 | 0 | no | low | (0) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | yes | high | 0-999 (0) |
| HR 246 lo b0 | Fan3Slope | bool | — | — | no | n/a (unused) | 0-1 (1) |
| HR 246 lo b1-7 | Fan3MaxSpeed | % | 1 | 0 | no | n/a (unused) | 10-100 (70) |
| HR 246 hi b0 | Fan4Slope | bool | — | — | yes | high | 0-1 (1) |
| HR 246 hi b1-7 | Fan4MaxSpeed | % | 1 | 0 | yes | high | 10-100 (70) |
| HR 247 b0 | Fan5Slope | bool | — | — | yes | high | 0-1 (1) |
| HR 247 b1-7 | Fan5MaxSpeed | % | 1 | 0 | yes | high | 10-100 (70) |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | yes | high name, medium default | 2-100 (10) |
| HR 254 | RecoveryThresholdVolt | V | 0.1 | 1 | yes | high name, medium default | 10-250 (30 = 3.0 V) |
| HR 255 | (unknown) | — | 1 | 0 | no | low | (0) |
| other 199-252 | — | — | — | — | no | n/a (not served) | — |

The ranges are the HMI editors' bounds, the only known limits except for the fans, whose Modbus writes were probed. The
defaults are the 07 boot values; HR 246 boots as `0x8D8D` and HR 247 as 141.

### Where each register lives

| reg | served from | shown as (Settings › tab › page) |
|---|---|---|
| HR 201 | `0x2000cdd4` b0-15 | Application p2/4 `PVChg First Stop Volt:`, 0.1 V, 1 dp (`56.7V` from 567). Its SOC sibling, b16-23, is HR 75 |
| HR 204 | `0x2000c8cc` | no row of its own. As HR 147: `Lead-acid Capacity:` (Common p1, lead-acid) writes it, `BatCapacity` (Data › Battery p2) shows it ([HR147_148](HR147_148-battery-capacity.md#trace-evidence-12000xp)) |
| HR 213, 214 | `0x2000c8a2`, `0x2000c8a4` | DisCharge p2 `Smart Load Start Volt:` / `Smart Load End Volt:` (Volt mode), 0.1 V, 1 dp (`53.1V`/`49.7V`) |
| HR 215, 216 | `0x2000c8a6`, `0x2000c8a7` | DisCharge p2 `Smart Load Start SOC:` / `Smart Load End SOC:` (SOC mode), 1 % |
| HR 217 | `0x2000c8a8` | DisCharge p2 `Start PV Power:`, 0.1 kW, 1 dp (raw 5 → `0.5kW`) |
| HR 220, 221 | `0x2000c8ae`, `0x2000c8af` | DisCharge p3 `AC Couple Start SOC:` / `AC Couple End SOC:` (SOC mode), 1 % |
| HR 222, 223 | `0x2000c8aa`, `0x2000c8ac` | DisCharge p3 `AC Couple Start Volt:` / `AC Couple End Volt:` (Volt mode), 0.1 V (`50.5V`/`54.5V`) |
| HR 224 | `0x2000d0ea` (runtime struct `+0x06`) | — |
| HR 225 | `0x2000c888` (settings `+0x2c`) | — |
| HR 226 | `0x2000c87f` b16-31; bit 15 from `0x2000d192` b0 | checkboxes, [table below](#hr-226-bits-on-the-12000xp) |
| HR 227 | `0x2000cddc` b16-23 | Charge p1 `System Charge SOC Limit:`, 1 % (`87%`; boot `101%`) |
| HR 228 | `0x2000cddc` b0-15 | Charge p1 `System Charge Volt Limit:`, 0.1 V (`57.3V`; boot `59.5V`) |
| HR 229 | `0x2000c8e0` (settings `+0x84`) | — |
| HR 234 | `0x2000d178` | — |
| HR 237 | `0x2000cdc8` b24-31 | Charge p3 `Gen Cool Time:`, 0.1 min, 1 dp (`4.2Min` from 42) |
| HR 246 lo (Fan3) | `0x2000c885` | no page draws it (field-table entries 23/24 exist, but the Other page's fixed layout skips them) |
| HR 246 hi (Fan4) | `0x2000c87d` | Other row 4 `Fan4 Slope:` / `Fan4 Max Speed:` |
| HR 247 (Fan5, low byte) | `0x2000c87e` | Other row 5 `Fan5 Slope:` / `Fan5 Max Speed:` |
| HR 253 | `0x2000cdc8` b8-15 (`0x2000cdc9`) | DisCharge p1 `Recovery Threshold SOC:` (SOC mode), 1 % (boot `10%`) |
| HR 254 | `0x2000cdc8` b0-7 | DisCharge p1 `Recovery Threshold Volt:` (Volt mode), 0.1 V (`2.7V` from 27) |
| HR 255 | `0x2000d190` (runtime byte) | — |

**Constant 0, no RAM read** (holding getter `sub_0801d48c`): 199, 200, 202, 203, 205-212, 218, 219, 230-233, 235, 236,
238-245, 248-252. The served ones are mostly the 12000XP's own Settings-menu features, the "appended 07-new block" of
[`docs/39`](../../39-parity-roadmap.md) (#6).

### HR 226 bits on the 12000XP

| bit | shown as |
|---|---|
| 2 | `Grid CT Connection:` Application p3. Checking it reveals the `CT Sample Ratio` and `CT Direction Reversed` rows |
| 4 | `N-PE Connect (Inner):` Application p1 |
| 15 | `Gen Quick Charge Start:` Charge p3 |
| others | no HMI drawer |

- **HR 226 is the high half of the HR 179 word** (FunctionEn2), except bit 15.
- **Bit 15 is a command or state flag, not a stored setting.** It comes from the runtime byte `0x2000d192`, written by the
  quick-charge editor and by `sub_0801887c`.
- **Bit 2 reaches the DSP** as block 0 @`0x1b` bit 2 (DSP `ae04` bit 10; the ARM mirror's group-1 word 1 bit 10, found in the
  emulator by toggling each HR 226 bit on ceaa-07xx). On the xx09 DSP it enables **grid-CT sharing in a parallel system**:
  each unit reports its CT power, the master peak-holds it per phase and broadcasts it, and units without their own reading
  regulate on the shared value ([docs/52](../../52-parallel-operation.md) §9.2; DSP side static only).
- **HR 226 is in parallel settings-sync group 1** (docs/52 §5.3).

### What each field does

- **Smart Load and AC Couple thresholds:** the exact on/off comparisons are
  [below, in Evidence](#runtime-behaviour-of-the-smart-load--ac-couple-thresholds-12000xp-dynamic).
- **Recovery threshold (HR 253, 254)** is the margin above the discharge cut-off that must be regained before discharge
  resumes, not an absolute level. It is not the Modbus PDF's `BatLowBack*` (HR 163/165, "recovery point"), which read 0 and
  reject writes here ([`HR162_165`](HR162_165-BatLow-discharge-cutoff.md)).
- **HR 227 = 101** is the editor's "no limit" value, as for HR 75.
- **Fan 3 has no effect.** Its byte is stored, served and checked, but the fan task `sub_080172d0` reads only fans 1, 2, 4
  and 5, which matches the four fan PWM channels (TIM1 CH1-4). The fan task, boot default and sanitizer are described in
  [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#what-the-fan-bytes-do).

### HMI Settings fields with no holding register

(`PVChg First Stop SOC`, the other half of HR 201's word, *is* served, as **HR 75** `ChgFirstSOCLimit`: bit-walk 16-23 → 0-7,
boot 101; see [`HR064_089`](HR064_089-charge-discharge-schedule.md).)

| HMI field | RAM | why no HR |
|---|---|---|
| `Buzzer On ExCfg Enable` (Common p2) | `0x2000cdc8` b16-23 | HR 237/253/254 serve the other three bytes of the word; no getter case serves b16-23 |

### Writes and side-effects

- **HR 246** is accepted only if both bytes (Fan3 low, Fan4 high) have a max speed of 10-100 %; the slope bit is free.
  Otherwise it gets exception 3 and nothing is stored (`0x6f58`, `0x1514`, `0xc9c8` accepted; `0x8d12`, `0x128d`, `0xca8d`,
  `0x8dcb` rejected). Probed over the dongle write path, fresh boot per value.
- **HR 247** checks and stores only its low byte (Fan5): `0x6f6f` is accepted and stores `0x6f`; `0x0012`, `0x00ca` and
  `0x0100` (low byte 0 %) are rejected.
- **The other registers' Modbus writes aren't characterised:** none is in `wrsem_expected.py` or `SETTINGS_MAP`.

### Why these ratings

| field | basis |
|---|---|
| HR 201 | **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: high:** HMI render + Monitor Center Overview p.23 `PV Charge Priority Stop Volt (V)`. The 12000XP manual is silent (its Application tab, p.54, shows only AC First on p2; Fig 14.20 and §16.2 have no PVChg row) |
| HR 202, 203, 205-212, 218, 219, 232, other 199-252 | **n/a (not served):** constant 0 on ceaa-07xx |
| HR 204 | **Name, high:** the same RAM as HR 147, which HMI `Lead-acid Capacity` writes and `BatCapacity` shows + 12000XP manual p.66 (§16.1 `Lead-acid Capacity`). **Unit Ah, medium,** as for HR 147: the manual gives none |
| HR 213, 214 | **high, name, unit and default:** HMI in 0.1 V + 12000XP manual p.58 (Fig 14.25), p.71 (54 V / 48 V = boot 540/480) |
| HR 215, 216 | **high, name, unit and default:** drawer trace + the unseeded screen shows the boot values `90%`/`60%`, the 12000XP manual's defaults (p.58, p.71). Not seeded |
| HR 217 | **high:** HMI in 0.1 kW + 12000XP manual p.58, p.71 (0.5 kW) |
| HR 220, 221 | **high, name, unit and default:** drawer trace + the unseeded screen shows the boot values `50%`/`90%`, the 12000XP manual's defaults (p.59, p.70-71). Not seeded |
| HR 222, 223 | **high, name, unit and default:** HMI in 0.1 V + 12000XP manual p.59, p.70-71 (50.0 V / 54.0 V = boot 500/540) |
| HR 224, 225, 229, 234, 255 | **low:** firmware trace only, meaning unknown |
| HR 226 b2 | **high:** HMI checkbox, rendered when seeded (`0x2000c87f` bit 18) + Lux SNA-US 12K manual p.33 Application (3), which enables the CT function on the grid side. The 12000XP manual is silent: its Application tab has only 3 pages and no Hybrid page, and §16.2 has none either |
| HR 226 b3 | **low:** not in the 12000XP trace |
| HR 226 b4 | **high:** HMI checkbox, rendered when seeded + 12000XP manual p.54, p.67 |
| HR 226 b15 | **medium:** HMI render only (✓ when `0x2000d192 = 1`). The 12000XP manual is silent: its Charge p3 text and Fig 14.24 (p.57) end at Max. Gen Input Power, and §16.3 (p.69) lists only Generator Boost |
| HR 227, 228 | **high:** HMI render + Monitor Center Overview p.21, p.37 `System Charge SOC Limit(%)` / `System Charge Volt Limit(V)`. The 12000XP manual is silent: Charge p1 and Fig 14.22 (p.55) show only the current limit and lead-acid voltages, and §16.3 Fig 16.3 (p.68) has neither |
| HR 237 | **high:** HMI render + Monitor Center Overview p.24, p.38 `Generator Cool-Down Time(Min)`, in minutes as the render shows. The 12000XP manual is silent, incl. Fig 14.24 and §16.3 (searched cool, cool-down) |
| HR 246 lo (Fan3) | **n/a (unused)** by the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12) on ceaa-07xx: the fan task never reads it, no page draws it, and no byte of DSP blocks 0-11 moves ([evidence](#hr-246-low-byte-fan-3-never-used-on-the-12000xp)). **Meaning, high:** firmware trace + 12000XP manual text "Fan1 – Fan5" (p.59) and its Monitor Center chapter (§16.5 p.71, `Fan speed slope 1 – 5`, `Fan 1 – 5 Max Speed` 10-100 %, the write range probed). Fig 14.27 has no Fan3 row |
| HR 246 hi, HR 247 | **high:** seeded render + 12000XP manual Fig 14.27 "Other Tab" (printed p.59), which has these rows. **Range 10-100 %, high:** probed Modbus writes and the HMI editor (step 5, the same `sub_08006a38` call as Fan1) + 12000XP manual p.71 (§16.5); its p.59 says 0-100 % |
| HR 253 | **Name, high:** drawer trace + the unseeded screen shows the boot value `10%` + 12000XP manual §16.4 p.70 (discharge resumes above the cut-off SOC by a margin) and Monitor Center Overview p.37 `SOC Hysteresis(%)`. **Default, medium:** the manual's +5 % (p.70) isn't the boot 10 %. No figure has a Recovery row (Fig 14.26 p.58, Fig 16.4 p.70) |
| HR 254 | **Name, high:** HMI render + 12000XP manual §16.4 p.70 (margin above the cut-off voltage) and Monitor Center Overview p.37 `Volt Hysteresis(V)`. **Default, medium:** the manual's +2 V "force charge" (p.58, p.70) isn't the boot 3.0 V |

## 18kPV

> Firmware: `FAAB-1Bxx_20240528_App` (display FAAB-1B1C), DWIN LCD V18 build. Trace: `python3 tools/trace18k.py hr 199 256 --writes --defaults` ([method](provenance.md#the-18kpv-columns-18kpv-traced-18kpv-confidence)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | yes | high | 480-590 |
| HR 202 | ForcedDischgStopVolt | V | 0.1 | 1 | yes | high | 400-560 |
| HR 203 | GridRegulation | enum | — | — | yes | high | 0-31, gated by HR 1 b3 |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | 50-5000 |
| HR 205 | GridType | enum | — | — | yes | high | 0, 1, 3, 4, gated by HR 1 b3 |
| HR 206 | PeakShavingPower1 | kW | 0.1 | 1 | yes | high | 0-255, only while HR 179 b7 is set |
| HR 207 | PeakShavingStartSOC1 | % | 1 | 0 | yes | high | 11-100 |
| HR 208 | PeakShavingStartVolt1 | V | 0.1 | 1 | yes | high | 401-590 |
| HR 209 | PeakShavingT1Start | hh:mm | — | — | yes | high | hour 0-23, minute 0-59 |
| HR 210 | PeakShavingT1End | hh:mm | — | — | yes | high | hour 0-23, minute 0-59 |
| HR 211 | PeakShavingT2Start | hh:mm | — | — | yes | high | hour 0-23, minute 0-59 |
| HR 212 | PeakShavingT2End | hh:mm | — | — | yes | high | hour 0-23, minute 0-59 |
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | yes | high | 500-590 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | yes | high | 400-520 |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | yes | high | 65-100 |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | yes | high | 0-85 |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | yes | high | 0-255 |
| HR 218 | PeakShavingStartSOC2 | % | 1 | 0 | yes | high | 11-100 |
| HR 219 | PeakShavingStartVolt2 | V | 0.1 | 1 | yes | high | 401-590 |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | yes | high | 0-100 (100) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | yes | high | 101-255 (255) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | yes | high | 400-595 |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | yes | high | 615-800 |
| HR 224 | (unknown) | — | 1 | 0 | no | low | writes refused |
| HR 225 | (unknown) | — | 1 | 0 | no | low | any word |
| HR 226 b2 | GridCTConnection | bool | — | — | no | low | 0-1 |
| HR 226 b3 | RunWithoutGrid | bool | — | — | yes | high | 0-1 |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | low | 0-1 |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | 0-1 |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | no | low | 10-255 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | no | low | 400-595 (595) |
| HR 229 | (unknown) | — | — | — | no | n/a (not served) | — |
| HR 232 | PeakShavingPower2 | kW | 0.1 | 1 | yes | high | 0-255, only while HR 179 b7 is set |
| HR 234 | (unknown) | — | 1 | 0 | no | low | writes refused |
| HR 237 | GenCoolTime | min | 0.1 | 1 | no | high | 1-255 (4) |
| HR 246 lo b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 lo b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 hi b0 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 hi b1-7 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | — |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 253 | RecoveryThresholdSOC | — | — | — | no | n/a (not served) | — |
| HR 254 | RecoveryThresholdVolt | — | — | — | no | n/a (not served) | — |
| HR 255 | (unknown) | — | — | — | no | n/a (not served) | — |
| other 199-252 | — | — | — | — | — | — | — |

### Where each register lives (18kPV)

Voltages and powers show one decimal (`2.1` digits), SOC none (`3.0`).

| reg | served from | VP | shown as |
|---|---|---|---|
| HR 201 | u16 `0x20008a08` | `5170` | Charge › Charge first (PV) (p26, p33) `Stop charge first Volt(V)` (the Lead-acid block is lower on the same page) |
| HR 202 | u16 `0x20008a10` | `5174` | Discharge › Forced discharge (p22, p30) `Stop discharge Volt(V)`, s16 |
| HR 203 | byte `0x200089a7` | `5176` low byte | Advanced (p43-p45) `Grid regulation` drop-down: 32 options (icons 340-371: 0 `UL1741&IEEE1547`, 1 `HECO`, 2 `USA(rule21)`, … 31 `Regulation6`) |
| HR 204 | u16 `0x20008992` | `510C` | Advanced (p43-p45) `Lead capacity(Ah)`, s16 4.0 |
| HR 205 | byte `0x200089a1` | `5112` low byte | Advanced (p43-p45) `Grid type`: 0 `240V/120V`, 1 `208V/120V`, 2 `240V`, 3 `230V`, 4 `200V/100V` |
| HR 206 / 232 | bytes `0x20008a06` / `0x20008a07` | `516F` hi / `5172` hi | Discharge › Grid peak-shaving (p52, p53) `Power1(kW)` / `Power2(kW)` |
| HR 207 / 218 | bytes `0x20008a20` / `0x20008a38` | `5114` lo / `516F` lo | same page, `Start SOC1(%)` / `Start SOC2(%)` |
| HR 208 / 219 | u16 `0x20008a1e` / `0x20008a36` | `5115` / `511C` | same page, `Start Volt1(V)` / `Start Volt2(V)` |
| HR 209-212 | hour/minute byte pairs `0x20008a21`-`0x20008a28` | `5177`-`517A` (swapped) | same page, `Time1` start/end, `Time2` start/end |
| HR 213 / 214 | u16 `0x20008a2c` / `0x20008a2e` | `5117` / `5119` | Discharge › Smart load (p52, p53) `Smart load start/end Volt(V)` |
| HR 215 / 216 | bytes `0x20008a29` / `0x20008a2a` | `5118` hi / lo | same page, `Smart load start/end SOC(%)` |
| HR 217 | byte `0x20008a2b` | `5172` low byte | same page, `Start PV power (kW)` |
| HR 220 / 221 | bytes `0x20008a34` / `0x20008a35` | `5151` hi / lo | Charge › AC couple (p50, p51) `Start SOC(%)` / `End SOC(%)` |
| HR 222 / 223 | u16 `0x20008a30` / `0x20008a32` | `514F` / `5150` | same page, `Start Volt(V)` / `End Volt(V)` |
| HR 224 | `0x20009958` | — | nothing |
| HR 225 | u16 `0x200089fe` | — | nothing |
| HR 226 | `0x200089e2` | bit 3: `5110` bit 12 | bit 3: Advanced (p19) `Run without grid` checkbox (biticon at (555,335), right of the label). Bits 2, 4 and 15 reach no VP |
| HR 227 | byte `0x20008a4e` | — | nothing |
| HR 228 | u16 `0x20008a4c` | — | nothing |
| HR 234 | `0x20008a52` | — | nothing |
| HR 237 | byte `0x20008a4f` | — | nothing |

- **HR 206-212, 218, 219 and 232 are the grid peak-shaving settings.** HR 179 bit 7 enables them
  ([`HR176_180`](HR176_180-power-caps-fans-FunctionEn2.md#18kpv)).
- **HR 226 bits 2 and 4 have no 18kPV screen.** The Advanced page's `CT direction reversed` and `Meter or CT` are other fields.
- **Not served:** HR 199, 229-231, 235, 238-240, 243 and 246-255 read 0 and refuse writes. That includes the fan bytes HR
  246/247 and the recovery thresholds HR 253/254.
- **Served, but nothing names them** (`trace18k.py hr 199 256`; no VP reads them, so they stay in the `other 199-252` row and
  aren't rated): HR 200 (`0x20009b0d`), 233 (`0x20008a50`), 236 (`0x200089e1`), 241 (`0x20008a54`), 242 (`0x20008a56`, boot
  300), 244 (`0x20009ae3`) and 245 (`0x200099c2`).

### Writes and side-effects (18kPV)

The gates were found by diffing the write handler's executed path for an accepted and a refused value.

- **HR 203 and HR 205 depend on HR 1 bit 3** (settings byte `0x200088ee`). It's a factory flag, not a setting, and appears to
  mark split-phase (US) hardware:

  | HR 1 bit 3 | HR 203 accepts | HR 205 accepts |
  |---|---|---|
  | set | 0 UL1741&IEEE1547, 1 HECO, 2 USA(rule21), 5 PR-LUMA, 6 KIUC | 0 240V/120V, 1 208V/120V |
  | clear | 3 SouthAfrica, 4 General, 7-31 (the rest) | 3 230V, 4 200V/100V |

  Grid type 2 (`240V`) is accepted with neither. The emulator boots with the flag clear. A US 18kPV would normally have it
  set; reading HR 1 on a unit would confirm this.
- **Writing HR 205 = 0 also sets the EPS voltage (HR 90) to 240.**
- **HR 206 and HR 232 need peak-shaving enabled.** The handler accepts a value ≤ 255 only while HR 179 bit 7
  (`Grid peak-shaving`) is set; otherwise every write gets an exception. So enable peak-shaving first, then write the power
  limits. Standby (HR 21 bit 9) makes no difference. The SOC, voltage and window registers are writable either way.
- **HR 221** accepts 101-255 with the defaults (start SOC 100, end 255). Whether 255 means "off" isn't settled.
- **HR 224 and HR 234 refuse every write.**

### Why these ratings (18kPV)

The manual's settings figures (18kPV manual pp.47-50) are pictures of these same LCD pages, so a field drawn in a figure with
the same label counts as manual agreement even when the text skips it.

| field | basis |
|---|---|
| HR 201 | **high:** LCD in 0.1 V + 18kPV manual p.48 `Stop PV Charge Priority Volt(V)` and its figure |
| HR 202 | **high:** LCD + 18kPV manual p.48 figure and p.58 (forced discharge, `Stop Discharge Volt`) |
| HR 203 | **high:** LCD drop-down with its 32 values + 18kPV manual p.31, p.50 figure |
| HR 204 | **high:** LCD `Lead capacity(Ah)` + 18kPV manual p.50 (lead-acid capacity) and its figure |
| HR 205 | **high:** LCD with its 5 values + 18kPV manual p.31, p.50 figure |
| HR 206, 232 | **high:** LCD `Power1(kW)` / `Power2(kW)` + 18kPV manual p.55 `Grid Peak-Shaving Power(kW)` / `Grid Peak-Shaving Power2(kW)`, p.49 figure |
| HR 207, 208, 218, 219 | **high:** LCD `Start SOC1/2(%)`, `Start Volt1/2(V)` + 18kPV manual p.55 (`Start Peak-Shaving SOC 1/2`, `Volt 1/2`), p.49 figure |
| HR 209-212 | **high:** LCD `Time1` / `Time2` start and end + 18kPV manual p.55 `T1/T2 Start`, `T1/T2 End`, p.49 figure |
| HR 213-217 | **high:** LCD Discharge › Smart load + 18kPV manual p.49 Discharge-page figure, same labels and units. The manual's text is silent |
| HR 220-223 | **high:** LCD Charge › AC couple + 18kPV manual p.29 (AC-couple start/end SOC and voltage), p.49 figure |
| HR 224, 234 | **low:** served, meaning unknown, writes refused |
| HR 225 | **low:** stored, meaning unknown, no LCD field |
| HR 226 b2, b4, b15 | **low:** stored, no LCD field |
| HR 226 b3 | **high:** LCD checkbox, bit traced + 18kPV manual p.50, whose second Advanced-page figure shows the same checkbox. The text doesn't define it |
| HR 227 | **low:** firmware only (served and range-checked). No LCD field, and the 18kPV manual is silent (searched: system charge, charge limit, quick charge) |
| HR 237 | **high:** 18kPV manual v2.4.2 p.45, p.51 `Generator Cool-Down Time (Min)` + Monitor Center Overview p.24, p.38, p.39 + DSP trace ([below](#generator-cool-down)), which also gives the 0.1 min scale. No LCD field |
| HR 228 | **low:** Monitor Center Overview p.21, p.37 `System Charge Volt Limit(V)` + firmware bounds: writes 400-595 (`tools/write6k.py --18kpv`) = 40.0-59.5 V, a battery-voltage window that fits a charge-voltage limit. No LCD field, 18kPV manual silent. The Modbus PDF has no row past HR 198, so the bounds have nothing to agree with, and the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) doesn't lift a low |
| HR 229, 246, 247, 253-255 | **n/a (not served):** constant 0, writes refused |

<a id="6000xp-serving-ccaa-xx12xx"></a>

## 6000XP

> Firmware: `ccaa-xx12xx_comm_250806`. Read through its own Modbus code in the emulator ([method](provenance.md#the-6000xp-columns-6000xp-traced-6000xp-confidence-6000xp-home)). Defaults are what an emulated boot serves with a blank config store, not necessarily what a shipped unit holds.

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | no | low (user override) | 400-595 (595) |
| HR 202 | ForcedDischgStopVolt | — | — | — | no | n/a (not served) | — |
| HR 203 | GridRegulation | — | — | — | no | n/a (not served) | — |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | yes | high | 1-65535 (150) |
| HR 205 | GridType | — | — | — | no | n/a (not served) | — |
| HR 206 | PeakShavingPower1 | — | — | — | no | n/a (not served) | — |
| HR 207 | PeakShavingStartSOC1 | — | — | — | no | n/a (not served) | — |
| HR 208 | PeakShavingStartVolt1 | — | — | — | no | n/a (not served) | — |
| HR 209 | PeakShavingT1Start | — | — | — | no | n/a (not served) | — |
| HR 210 | PeakShavingT1End | — | — | — | no | n/a (not served) | — |
| HR 211 | PeakShavingT2Start | — | — | — | no | n/a (not served) | — |
| HR 212 | PeakShavingT2End | — | — | — | no | n/a (not served) | — |
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | no | high | HR 214 + 20 to 590 (540) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | no | high | 400 to HR 213 − 20 (480) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | no | high | HR 216 + 5 to 100 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | no | high | 0 to HR 215 − 5 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | no | high | 0-255 (5 = 0.5 kW) |
| HR 218 | PeakShavingStartSOC2 | — | — | — | no | n/a (not served) | — |
| HR 219 | PeakShavingStartVolt2 | — | — | — | no | n/a (not served) | — |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | no | high | 0 to HR 221 (50) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | no | high | HR 220 to 101 (90) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | no | high | 400 to HR 223 (500) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | no | high | HR 222 to 590 (540) |
| HR 224 | (unknown) | — | 1 | 0 | no | low | writes refused (0) |
| HR 225 | (unknown) | — | 1 | 0 | no | n/a (unused) | any word (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | yes | high | 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | low | 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | high | 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | 0-1 (0) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | yes | high | 10-101 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | yes | high | 400-595 (595) |
| HR 229 | (unknown) | — | 1 | 0 | no | low | 1-65535 (360) |
| HR 232 | PeakShavingPower2 | — | — | — | no | n/a (not served) | — |
| HR 234 | (unknown) | — | 1 | 0 | no | low | any word (0) |
| HR 237 | GenCoolTime | min | 0.1 | 1 | no | high (user override) | 0-255 (0) |
| HR 246 lo b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 lo b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 hi b0 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 hi b1-7 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | — |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | no | high | 2-100 (10) |
| HR 254 | RecoveryThresholdVolt | V | 0.1 | 1 | no | high | 10-250 (30) |
| HR 255 | (unknown) | — | 1 | 0 | no | low | writes refused (0) |
| other 199-252 | — | — | — | — | no | n/a (not served) | — |

### Where each register lives (6000XP)

| reg | served from | 6000XP manual v1.7.3 |
|---|---|---|
| HR 201 | u32 `0x20006924` low half | silent |
| HR 204 | u16 `0x2000641c` raw, the same RAM as HR 147 | p.40 setting 3 asks for the battery capacity in Ah |
| HR 213 | u16 `0x200063f2` raw | p.50 setting 31 smart load on voltage 40-59 V, default 54 V |
| HR 214 | u16 `0x200063f4` raw | p.50 setting 31 smart load off voltage 40-59 V, default 48 V |
| HR 215 | byte `0x200063f6` raw | p.50 setting 31 smart load on SOC 0-100 %, default 90 % |
| HR 216 | byte `0x200063f7` raw | p.50 setting 31 smart load off SOC 0-100 %, default 60 % |
| HR 217 | byte `0x200063f8` raw | p.50 setting 31 PV power 0-25.5 kW (0.1 kW steps implied), default printed `.05kW` |
| HR 220 | byte `0x200063fe` raw | p.51 setting 32 AC couple start SOC 0-101 %, default 50 % |
| HR 221 | byte `0x200063ff` raw | p.52 setting 32 AC couple end SOC 0-101 %, default 90 % |
| HR 222 | u16 `0x200063fa` raw | p.51 setting 32 AC couple start voltage 40-59 V, default 50 V |
| HR 223 | u16 `0x200063fc` raw | p.52 setting 32 AC couple end voltage 40-59 V, default 54 V |
| HR 224 | u16 `0x20006b3e` raw | silent |
| HR 225 | u16 `0x200063d5` raw | silent |
| HR 226 | u32 `0x200063cf` high half + byte `0x20006bdf` | bit 4: p.47 setting 26 `Neutral-Ground Bonding`, default enable. Other bits: silent |
| HR 227 | u32 `0x2000692c` bits 16-23 | silent (setting 36 isn't in its list) |
| HR 228 | u32 `0x2000692c` low half | silent (as HR 227) |
| HR 229 | u16 `0x20006430` raw | silent |
| HR 234 | u16 `0x20006bc8` raw | silent |
| HR 237 | u32 `0x20006918` bits 24-31 | silent |
| HR 253 | u32 `0x20006918` bits 8-15 | p.2 spec table: low-DC cut-off return SOC = cut-off SOC + 10 % |
| HR 254 | byte `0x20006918` raw | p.2 spec table: lead-acid low-DC cut-off return voltage = cut-off + 3 V |
| HR 255 | byte `0x20006bdd` raw | silent |

**Not served** (constant 0, no RAM read): HR 202, 203, 205-212, 218, 219, 232, 246, 247 and the other 199-252.

The manual's defaults for HR 213-216 and 220-223 equal the emulated ones. HR 217's `.05kW` is a misprint for 0.5 kW: the Lux
SNA-US 6000 manual gives 0-25.5 kW, default 0.5 kW (p.37 setting 31 `Smart Load PV Power`; p.16 web `Start PV Power(kW)`
[0,25.5]).

**LCD trace** (seeded register RAM → what the panel shows; areas are the manual's p.37 LCD areas; `tools/seg6k.py`):

| reg | field | LCD trace |
|---|---|---|
| HR 204 | BatCapacityMirror | setting 03, custom-capacity view: seeded 87/456/1234 show `87`/`456`/`1.23` Ah (`tools/seg6k.py capacity`, see [HR 147](HR147_148-battery-capacity.md#6000xp-serving-ccaa-xx12xx)) |
| HR 226 b2 | GridCTConnection | setting 23 `CT SET`, first view `CT-EH`: the bit toggles the enable/disable icon |
| HR 227 | SystemChargeSOCLimit | setting 36 `batChg`, second view, area 3 (battery): seeding byte `0x2000692e` (bits 16-23 of the same u32) with 37/86 shows 37/86 (%; code default 101) |
| HR 228 | SystemChargeVoltLimit | setting 36 `batChg`, first view, area 3 (battery): seeding the low byte of u32 `0x2000692c` with 37/86 shows 54.9/59.8 (register × 0.1 V; code default 595 = 59.5) |

**Writes** (`tools/write6k.py`; the accepted ranges are in the table, and HR 229, 237 and 254 were seen to answer anything else with
exception 3, illegal value):

- **Paired limits:** the smart load start must stay 2.0 V or 5 % above the end (HR 213-216), and the AC couple end can't go
  below the start (HR 220-223).
- **Narrower than the manual:** it prints 40-59 V and 0-100 % (smart load) or 0-101 % (AC couple) without the paired limits.
- **HR 204** has no upper limit.
- **HR 224 and HR 255 refuse every write** (exception 3).
- **HR 226** bits 2, 3, 4 and 15 can each be set and cleared.

### Why these ratings (6000XP)

Only HR 204, 227 and 228 are traced on the LCD.

| field | basis |
|---|---|
| HR 201 | **low by user override: never publish** ([overrides](provenance.md#user-overrides)). **Evidence alone: low:** Monitor Center Overview p.23 `PV Charge Priority Stop Volt (V)` + firmware bounds: writes accept 40.0-59.5 V. No LCD field, 6000XP manual silent. The Modbus PDF has no row past HR 198, so the bounds have nothing to agree with, and the [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12) doesn't lift a low |
| HR 202, 203, 205-212, 218, 219, 232, 246, 247, other 199-252 | **n/a (not served):** constant 0 on ccaa-xx12xx |
| HR 204 | **high:** LCD trace (setting 03) + 6000XP manual p.40 setting 3 |
| HR 213-216 | **high:** 6000XP manual p.50 setting 31 + Monitor Center Overview p.26, p.40 `Smart Load Start SOC (%) / Volt (V)`, `Smart Load Stop SOC (%) / Volt (V)` |
| HR 217 | **high:** 6000XP manual p.50 setting 31 + Monitor Center Overview p.26, p.40 `Start PV Power (kW)` |
| HR 220-223 | **high:** 6000XP manual p.51-52 setting 32 + Monitor Center Overview p.26, p.39 `AC Couple Start Volt(V)/SOC (%)`, `AC Couple Stop Volt(V)/SOC (%)` |
| HR 224, 229, 234, 255 | **low:** served, meaning unknown, 6000XP manual silent |
| HR 225 | **n/a (unused)** by the [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12) on ccaa-xx12xx: no ARM reader besides the getter and writer, and no byte of DSP blocks 0-15 moves (`tools/dsppush6k.py`, HR 21 b1 control) |
| HR 226 b2 | **high:** LCD setting 23 `CT SET`, icon follows the bit + Lux SNA-US 6000 manual p.33 setting 23 `External Grid CT`, disable (default) / enable. The EG4 manual is silent. Pushed to the DSP in block 0 `0x1b`. Was low, as the LCD view had been missed |
| HR 226 b3, b15 | **low:** served, 6000XP manual silent |
| HR 226 b4 | **high:** 6000XP manual p.47 setting 26 + its Monitor Center chapters: v1.1.7 p.21 (to v1.3.1) names the web setting `N-PE Connect (Inner)`; v1.6.0 on calls it `N-PE Bond`; Lux SNA-US 6000 manual p.35 setting 26 calls it `N-PE Connect Function`.<br>**Default disable:** the [factory restore](provenance.md#6000xp-factory-restore-defaults) (`All to Default`) rebuilds the word at `0x200063cf` from zero, keeping only HR 226 bits 5-6, so bit 4 is clear on every grid-type selector. That agrees with Lux p.35, so Lux wins over the enable of the 6000XP manual p.47 ([Q32](../../31-factory-quirks.md)) |
| HR 227, 228 | **high:** LCD trace (setting 36) + Monitor Center Overview p.21, p.37 `System Charge SOC Limit(%)` / `System Charge Volt Limit(V)`. 6000XP manual silent |
| HR 237 | **high (user override: publish the cool-down time as on the 12000XP; evidence alone: low (served, 6000XP manual silent, no LCD field)).** The ARM runs the same timers as the 12000XP's ([trace](#generator-cool-down)) |
| HR 253, 254 | **high:** the 6000XP manual gives the margin twice: v1.6.3 p.26, p.31 (On Grid EOD, in its Monitor Center chapter; also v1.3-v1.6.0) resumes discharge above EOD SOC + 10 % or EOD voltage + 3 V, and v1.7.3 p.2 (table above) the same. Both equal the emulated defaults, 10 % and 3.0 V. It gives the margin, not a setting for it |

## XR 60

> Firmware: `FCAA-07xx_M3_App_20260713`. Assessed on its own firmware and manual only; the XR 60 has no LCD, so nothing is traced or rated above medium ([method](provenance.md#the-xr-60-columns-xr-60-traced-xr-60-confidence-xr-60-home)).

| reg | field | unit | scale | decimals | traced | confidence | range (default) |
|---|---|---|---|---|---|---|---|
| HR 201 | PVChgFirstStopVolt | V | 0.1 | 1 | no | low name, medium unit | 800-1180 (1050) |
| HR 202 | ForcedDischgStopVolt | V | 0.1 | 1 | no | low name, medium unit | 750-1180 (750) |
| HR 203 | GridRegulation | enum | — | — | no | low | 3-4, 7-65535 (0) |
| HR 204 | BatCapacityMirror | Ah | 1 | 0 | no | low | 50-5000 (0) |
| HR 205 | GridType | enum | — | — | no | low | only 3,4 (0) |
| HR 206 | PeakShavingPower1 | kW | 0.1 | 1 | no | low | 0-255 while HR 179 bit 7 is set, else refused (0) |
| HR 207 | PeakShavingStartSOC1 | % | 1 | 0 | no | low | 11-100 (50) |
| HR 208 | PeakShavingStartVolt1 | V | 0.1 | 1 | no | low name, medium unit | 751-1180 (1000) |
| HR 209 | PeakShavingT1Start | hh:mm | — | — | no | low | hour 0-23, minute 0-59 (0) |
| HR 210 | PeakShavingT1End | hh:mm | — | — | no | low | hour 0-23, minute 0-59 (0) |
| HR 211 | PeakShavingT2Start | hh:mm | — | — | no | low | hour 0-23, minute 0-59 (0) |
| HR 212 | PeakShavingT2End | hh:mm | — | — | no | low | hour 0-23, minute 0-59 (0) |
| HR 213 | SmartLoadStartVolt | V | 0.1 | 1 | no | low name, medium unit | 850-1180 (1000) |
| HR 214 | SmartLoadEndVolt | V | 0.1 | 1 | no | low name, medium unit | 750-950 (800) |
| HR 215 | SmartLoadStartSOC | % | 1 | 0 | no | medium | 65-100 (90) |
| HR 216 | SmartLoadEndSOC | % | 1 | 0 | no | medium | 0-85 (60) |
| HR 217 | SmartLoadStartPVPower | kW | 0.1 | 1 | no | medium | 0-255 (5) |
| HR 218 | PeakShavingStartSOC2 | % | 1 | 0 | no | low | 10-100 (50) |
| HR 219 | PeakShavingStartVolt2 | V | 0.1 | 1 | no | low name, medium unit | 751-1180 (1000) |
| HR 220 | ACCoupleStartSOC | % | 1 | 0 | no | medium | 0-100 (100) |
| HR 221 | ACCoupleEndSOC | % | 1 | 0 | no | medium | 101-255 (255) |
| HR 222 | ACCoupleStartVolt | V | 0.1 | 1 | no | low name, medium unit | 750-1130 (750) |
| HR 223 | ACCoupleEndVolt | V | 0.1 | 1 | no | low name, medium unit | 800-1180 (1180) |
| HR 224 | (unknown) | — | — | — | no | low | writes refused (0) |
| HR 225 | (unknown) | — | — | — | no | low | any value (0) |
| HR 226 b2 | GridCTConnection | bool | — | — | no | low | 0-1 (0) |
| HR 226 b3 | RunWithoutGrid | bool | — | — | no | low | 0-1 (0) |
| HR 226 b4 | NPEConnectInner | bool | — | — | no | low | 0-1 (0) |
| HR 226 b15 | GenQuickChargeStart | bool | — | — | no | low | 0-1 (0) |
| HR 227 | SystemChargeSOCLimit | % | 1 | 0 | no | low | 10-255 (101) |
| HR 228 | SystemChargeVoltLimit | V | 0.1 | 1 | no | low | 750-1180 (1180) |
| HR 229 | (unknown) | — | — | — | no | n/a (not served) | — |
| HR 232 | PeakShavingPower2 | kW | 0.1 | 1 | no | low | 0-255 while HR 179 bit 7 is set, else refused (0) |
| HR 234 | (unknown) | — | — | — | no | low | writes refused (0) |
| HR 237 | GenCoolTime | min | 1 | 0 | no | medium | 1-255 (4) |
| HR 246 lo b0 | Fan3Slope | — | — | — | no | n/a (not served) | — |
| HR 246 lo b1-7 | Fan3MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 246 hi b0 | Fan4Slope | — | — | — | no | n/a (not served) | — |
| HR 246 hi b1-7 | Fan4MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 247 b0 | Fan5Slope | — | — | — | no | n/a (not served) | — |
| HR 247 b1-7 | Fan5MaxSpeed | — | — | — | no | n/a (not served) | — |
| HR 253 | RecoveryThresholdSOC | % | 1 | 0 | no | low | 5-80 (5) |
| HR 254 | RecoveryThresholdVolt | — | — | — | no | low | 20-100 (20) |
| HR 255 | (unknown) | — | — | — | no | n/a (not served) | — |
| other 199-252 | — | — | — | — | — | — | — |

### Where each register lives (XR 60)

| reg | served from |
|---|---|
| HR 201 | `0x2000d68c` u16 |
| HR 202 | `0x2000d694` u16 |
| HR 203 | `0x2000d62b` u8 |
| HR 204 | `0x2000d616` u16 |
| HR 205 | `0x2000d625` u8 |
| HR 206 | `0x2000d68a` u8 |
| HR 207 | `0x2000d6a4` u8 |
| HR 208 | `0x2000d6a2` u16 |
| HR 209 | `0x2000d6a6` u8, `0x2000d6a5` u8 |
| HR 210 | `0x2000d6a8` u8, `0x2000d6a7` u8 |
| HR 211 | `0x2000d6aa` u8, `0x2000d6a9` u8 |
| HR 212 | `0x2000d6ac` u8, `0x2000d6ab` u8 |
| HR 213 | `0x2000d6b0` u16 |
| HR 214 | `0x2000d6b2` u16 |
| HR 215 | `0x2000d6ad` u8 |
| HR 216 | `0x2000d6ae` u8 |
| HR 217 | `0x2000d6af` u8 |
| HR 218 | `0x2000d6bc` u8 |
| HR 219 | `0x2000d6ba` u16 |
| HR 220 | `0x2000d6b8` u8 |
| HR 221 | `0x2000d6b9` u8 |
| HR 222 | `0x2000d6b4` u16 |
| HR 223 | `0x2000d6b6` u16 |
| HR 224 | `0x2000e942` u16 |
| HR 225 | `0x2000d682` u16 |
| HR 226 | `0x2000d666` u16 |
| HR 227 | `0x2000d6d2` u8 |
| HR 228 | `0x2000d6d0` u16 |
| HR 229 | constant 0 |
| HR 232 | `0x2000d68b` u8 |
| HR 234 | `0x2000d6d6` u16 |
| HR 237 | `0x2000d6d3` u8 |
| HR 246 | constant 0 |
| HR 247 | constant 0 |
| HR 253 | `0x2000d6ec` u8 |
| HR 254 | `0x2000d6ea` u16 |
| HR 255 | constant 0 |

### Why these ratings (XR 60)

| field | basis |
|---|---|
| other 199-252 | not assessed: outside the factory register range |
| HR 201 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The firmware does read it in the PV-first routine, which gives the 0.1 V scale |
| HR 202 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The firmware does read it in the forced-discharge routine, which gives the 0.1 V scale |
| HR 203 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Black-box: a write reloads the grid-protection registers (HR 23-58 and more), which fits |
| HR 204, HR 209, HR 210, HR 211, HR 212 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Served; its use is not traced |
| HR 205 | **low:** the name comes from our work on other models, and no XR 60 document gives it. The DSP takes different voltage thresholds from it (📖), and writing 4 changes HR 90, which fits |
| HR 206, HR 232 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Writes are refused until HR 179 bit 7 is set, then 0-255 is accepted |
| HR 207, HR 218 | **low:** the name comes from our work on other models, and no XR 60 document gives it. The write limits follow HR 105, so it is a state of charge in %; its use is not traced |
| HR 208, HR 219 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The write limits keep it above the discharge cut-off voltage HR 169, which gives the 0.1 V scale |
| HR 213, HR 214 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The firmware does compare it with the battery voltage in the smart-load routine, which gives the 0.1 V scale |
| HR 215, HR 216 | **medium:** black-box (`tools/xr60_trace.py settings`): the smart load goes on at the start SOC and off at the end SOC. The manual names both |
| HR 217 | **medium:** black-box (`tools/xr60_trace.py settings`): the smart load also needs this much PV power, and 12 means 1200 W, so the scale is 0.1 kW. The manual names the setting |
| HR 220, HR 221 | **medium:** black-box (`tools/xr60_trace.py settings`): AC couple goes on at or below the start SOC and off at the end SOC, which is how the manual describes the Existing PV Link |
| HR 222, HR 223 | **low name, medium unit:** the name comes from our work on other models, and no XR 60 document gives it. The firmware does compare it with the battery voltage in the AC-couple routine, which gives the 0.1 V scale |
| HR 224, HR 225 | **low:** served, but the meaning is not traced |
| HR 226 b2, HR 226 b4, HR 226 b15, HR 227, HR 228 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Served; its use is not traced |
| HR 226 b3 | **low:** the name comes from our work on other models, and no XR 60 document gives it. While it is on, the ARM drops the grid warnings 16-18 from IR 63 |
| HR 229 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 234 | **low:** served, but the meaning is not traced |
| HR 237 | **medium:** the manual names a generator cooldown time in minutes, and the DSP counts it as value × 60000 ticks of its 1 ms timer (📖). It treats anything under 4 as 4 |
| HR 246 lo b0, HR 246 lo b1-7, HR 246 hi b0, HR 246 hi b1-7, HR 247 b0, HR 247 b1-7 | **n/a (not served):** the register answers a constant and reads no RAM |
| HR 253 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Served; its use is not traced |
| HR 254 | **low:** the name comes from our work on other models, and no XR 60 document gives it. Its limits of 20-100 look like a percentage, not a voltage |
| HR 255 | **n/a (not served):** the register answers a constant and reads no RAM |

## Evidence

### Labels by source

| field | source | label | what it says (our words) |
|---|---|---|---|
| HR 199-255 (all) | Modbus PDF p.26 | — | holding table ends at HR 198 (`MaxGenChgBatCurr`); no row for any register here |
| HR 201 PVChgFirstStopVolt | 12000XP HMI | `PVChg First Stop Volt:` Application p2 | editable, 0.1 V |
|  | 18kPV LCD | `Stop charge first Volt(V)` Charge › Charge first (PV) (p26, p33) | editable, 0.1 V |
|  | 18kPV manual p.48 (+ p.48 figure) | `Stop PV Charge Priority Volt(V)` | battery voltage that is the target for PV charge priority |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `Stop Charge first SOC(%)/Volt(V)` | threshold where PV charging of the battery stops |
|  | Lux LXP-LB-US 12K manual p.35 (18kPV) | `Charge first Volt(V)` | target battery voltage for PV charge first |
|  | Monitor Center Overview p.23, p.34 | `PV Charge Priority Stop Volt (V)`; `PV Charge Priority Stop SOC(%)/Volt` | charge-first mode ends when the battery reaches this voltage |
|  | Monitor Center: 18kPV manual v2.4.2 p.45, p.51 (Installer Settings) | `PV Charge Priority Stop SOC (%)/Volt (V)` | battery charging stops once SOC or voltage goes past the limit |
| HR 202 ForcedDischgStopVolt | 18kPV LCD | `Stop discharge Volt(V)` Discharge › Forced discharge (p22, p30) | editable, 0.1 V |
|  | 18kPV manual p.48, p.58 (+ p.48 figure) | `Stop discharge` (p.48); `Stop Discharge Volt(V)` (p.58, Working Mode section) | forced discharge runs until the battery reaches this voltage |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Stop Discharge SOC(%)/Volt(V)` | thresholds that end forced discharge |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Stop discharge` | forced discharge stops at this SOC or voltage |
|  | Monitor Center Overview p.25, p.35 | `Stop Discharge SOC(%)/Volt(V)`; `Stop Discharge SOC(%)/Volt` | forced discharge stops when the battery falls to the set point |
|  | Monitor Center: 18kPV manual v2.4.2 p.46 | `Stop Discharge SOC(%)/Volt(V)` | same |
| HR 203 GridRegulation | 18kPV LCD | `Grid regulation` drop-down, Advanced (p43-p45) | 32 options, 0 `UL1741&IEEE1547` … 31 `Regulation6` |
|  | 18kPV manual p.31, p.50 (+ p.50 figure) | `Grid Regulation` (p.50) | p.31: choose grid type and regulation on the Advanced page and keep them consistent; p.50: pick the grid safety standard |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Grid Regulation` | selects the grid regulation |
|  | Lux LXP-LB-US 12K manual p.14 (18kPV) | `Grid type and regulation selection` | US standards it passed (IEEE 1547, Rule 21, HECO 14H), chosen on the Advanced page |
|  | Monitor Center Overview p.22, p.40 | `Grid Regulation` | select the grid safety regulation |
|  | Monitor Center: 18kPV manual v2.4.2 p.49 | `Grid Regulation` | same |
| HR 204 BatCapacityMirror | 12000XP HMI | `Lead-acid Capacity:` Common p1 (writes it, as HR 147); `BatCapacity` Data › Battery p2 (renders it) | battery capacity |
|  | 12000XP manual p.66 (§16, Monitor Center chapter) | `Lead-acid Capacity` | total capacity of a lead-acid bank; no unit |
|  | 18kPV LCD | `Lead capacity(Ah)` Advanced (p43-p45) | editable, Ah |
|  | 18kPV manual p.50 (+ p.50 figure) | `Battery type` | with lead-acid selected, enter the battery capacity |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Lead Capacity (Ah)` | capacity of the lead-acid battery |
|  | 6000XP LCD | setting 03 custom-capacity view | shows the value in Ah (`87`/`456`/`1.23`) |
|  | 6000XP manual p.40 setting 3 | `Battery Capacity (Ah)` | step 2 of lead-acid setup: enter the capacity |
|  | Lux LXP-LB-US 12K manual p.36 (18kPV) | `Battery type` | with lead-acid selected, enter the capacity |
|  | Monitor Center Overview p.19, p.37 | `Battery Type` | for batteries without communications, choose a battery capacity |
|  | Monitor Center: 18kPV manual v2.4.2 p.47; 6000XP manual v1.1.7 p.20, v1.6.3 p.27 | `Lead-acid Capacity` | total capacity of the lead-acid bank |
| HR 205 GridType | 18kPV LCD | `Grid type`, Advanced (p43-p45) | 0 `240V/120V`, 1 `208V/120V`, 2 `240V`, 3 `230V`, 4 `200V/100V` |
|  | 18kPV manual p.31, p.50 (+ p.50 figure) | `Grid type` (p.50) | 240/120 V or 220/208 (p.50) |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Grid Type` | split phase 240/120 VAC, three phase, etc. |
|  | Lux LXP-LB-US 12K manual p.14, p.36 (18kPV) | `Grid type` | 240/120 V or 208/120 V |
|  | Monitor Center Overview p.22, p.40 | `Grid Type` | pick the grid type, e.g. split phase 240/120 or 208/120 V |
|  | Monitor Center: 18kPV manual v2.4.2 p.49 | `Grid Type` | same |
| HR 206 / HR 232 PeakShavingPower1/2 | 18kPV LCD | `Power1(kW)` / `Power2(kW)` Discharge › Grid peak-shaving (p52, p53) | editable, 0.1 kW |
|  | 18kPV manual p.49 (+ p.49 figure), p.55 | `Grid peak-shaving Power(kW)` (p.49); `Grid Peak-Shaving Power(kW)/Grid Peak-Shaving Power2(kW)` (p.55, Working Mode section) | most power the inverter may draw from the grid |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Peak-Shaving Power (kW)` | the same limit |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Grid peak-shaving power(kW)` | max grid draw; must be set above 0.2 kW |
|  | Monitor Center Overview p.25, p.32 | `Grid Peak-Shaving Power 1-2(kW)`; `Grid Peak-Shaving Power(kW)/Grid Peak-Shaving Power2(kW)` | the maximum power drawn from the grid |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Grid Peak-Shaving Power(kW)` | same |
| HR 207 / HR 218 PeakShavingStartSOC1/2 | 18kPV LCD | `Start SOC1(%)` / `Start SOC2(%)` (p52, p53) | editable, 1 % |
|  | 18kPV manual p.49, p.55 | `Grid peak-shaving Start SOC/Volt` (p.49); `Start Peak-Shaving SOC 1(%)/Start Peak-Shaving SOC 2(%)` (p.55) | SOC at which peak-shaving starts |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start SOC1/Volt1`; `Start SOC2/Volt2` | set 1 = where peak-shaving starts; set 2 = where it **stops**, above set 1 + 5 % |
|  | Monitor Center Overview p.25, p.32 | `Start Peak-Shaving Volt(V)/SOC(%) 1-2`; `Start Peak-Shaving SOC 1(%)/Start Peak-Shaving SOC 2(%)` | the start point of peak-shaving (one per set) |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Start Peak-Shaving Volt/SOC 1(V)`; `Start Peak-Shaving Volt/SOC 2(V)` | set 1 starts peak-shaving, set 2 stops it |
| HR 208 / HR 219 PeakShavingStartVolt1/2 | 18kPV LCD | `Start Volt1(V)` / `Start Volt2(V)` (p52, p53) | editable, 0.1 V |
|  | 18kPV manual p.49, p.55 | `Grid peak-shaving Start SOC/Volt` (p.49); `Start Peak-Shaving Volt 1(V)/Start Peak-Shaving Volt 2(V)` (p.55) | battery voltage at which peak-shaving starts |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start SOC1/Volt1`; `Start SOC2/Volt2` | as for HR 207/218 |
|  | Monitor Center Overview p.25, p.32 | `Start Peak-Shaving Volt(V)/SOC(%) 1-2`; `Start Peak-Shaving Volt 1(V)/Start Peak-Shaving Volt 2(V)` | as for HR 207/218 |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Start Peak-Shaving Volt/SOC 1(V)`; `Start Peak-Shaving Volt/SOC 2(V)` | as for HR 207/218 |
| HR 209-212 PeakShavingT1/T2 Start/End | 18kPV LCD | `Time1` start/end, `Time2` start/end (p52, p53) | hh:mm |
|  | 18kPV manual p.55 (+ p.49 figure) | `T1/T2 Start`; `T1/T2 End` | the two peak-shaving time windows |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Peak-Shaving Start Time1-2`; `Peak-Shaving End Time1-2` | when grid charging is halted / resumes |
|  | Monitor Center Overview p.26, p.32 | `Peak-Shaving Start Time 1-2`, `Peak-Shaving End Time 1-2`; `T1/T2 Start/End` | time of day grid charging is halted, and when it resumes |
|  | Monitor Center: 18kPV manual v2.4.2 p.53 | `Peak-Shaving Start Time 1-2`; `Peak-Shaving End Time 1-2` | same |
| HR 213 / HR 215 SmartLoadStartVolt / SOC | 12000XP HMI | `Smart Load Start Volt:` (Volt mode) / `Smart Load Start SOC:` (SOC mode), DisCharge p2 | 0.1 V / 1 % |
|  | 12000XP manual p.58 (Fig 14.25) | `Smart Load Start Volt` (54V); `Smart Load Start SOC` (90%) | the point where smart load turns on |
|  | 18kPV LCD | `Smart load start Volt(V)` / `Smart load start SOC(%)` Discharge › Smart load (p52, p53) | 0.1 V / 1 % |
|  | 18kPV manual p.49 figure | same labels | figure only; text silent |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Smart Load Start Volt(V)/SOC(%)` | the upper battery threshold that turns the smart load on |
|  | 6000XP manual p.50 setting 31 | `Smart Load On Range` | Volt 40-59 V (default 54 V), SOC 0-100 % (default 90 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | voltage / SOC at which smart load takes effect |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Smart load start SOC` | worked example: on at 90 % |
|  | Lux SNA-US 6000 manual p.16, p.37 (6000XP) | `Smart Load Start SOC(%)`, `Smart Load Start Volt(V)` (p.16 web); `Smart Load On Volt/Soc` (p.37 setting 31) | VOL 40-59 V (54 V), SOC 0-100 % (90 %) |
|  | Monitor Center Overview p.26, p.40 | `Smart Load Start SOC (%) / Volt (V)` | the high battery limit that turns smart load on |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Smart Load Start Volt(V)`, `Smart Load Start SOC(%)` (12000XP); `Smart Load Start SOC (%) / Volt (V)` (18kPV, 6000XP) | same |
| HR 214 / HR 216 SmartLoadEndVolt / SOC | 12000XP HMI | `Smart Load End Volt:` / `Smart Load End SOC:` DisCharge p2 | 0.1 V / 1 % |
|  | 12000XP manual p.58 (Fig 14.25) | `Smart Load End Volt` (48V); `Smart Load End SOC` (60%) | the point where smart load turns off |
|  | 18kPV LCD | `Smart load end Volt(V)` / `Smart load end SOC(%)` (p52, p53) | 0.1 V / 1 % |
|  | 18kPV manual p.49 figure | same labels | figure only |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Smart Load End Volt(V)/SOC(%)` | the lower battery threshold that turns it off |
|  | 6000XP manual p.50 setting 31 | `Smart Load Off Range` | Volt 40-59 V (default 48 V), SOC 0-100 % (default 60 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | smart load end voltage / SOC |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Smart load end SOC` | worked example: off below 85 % |
|  | Lux SNA-US 6000 manual p.16, p.38 (6000XP) | `Smart Load End SOC(%)`, `Smart Load End Volt(V)` (p.16); `Smart Load Off Volt/Soc` (p.38) | VOL 40-59 V (48 V), SOC 0-100 % (60 %) |
|  | Monitor Center Overview p.26, p.40 | `Smart Load Stop SOC (%) / Volt (V)` | the low battery limit that turns smart load off |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Smart Load End Volt(V)`, `Smart Load End SOC(%)` (12000XP); `Smart Load Stop SOC (%) / Volt (V)` (18kPV, 6000XP) | same |
| HR 217 SmartLoadStartPVPower | 12000XP HMI | `Start PV Power:` DisCharge p2 | 0.1 kW (`0.5kW` at boot) |
|  | 12000XP manual p.58 (Fig 14.25) | `Start PV Power` (0.5kW) | smart load acts once PV power is above this |
|  | 18kPV LCD | `Start PV power (kW)` (p52, p53) | 0.1 kW |
|  | 18kPV manual p.49 figure | same label | figure only |
|  | 18kPV LCD Menu Map PDF p.11, p.18 | `Start PV Power (kW)` | the least PV power for smart load to run |
|  | 6000XP manual p.50 setting 31 | `PV Power Range` | 0-25.5 kW, default printed `.05kW` |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (2)` | smart load acts once PV is above the value |
|  | Lux LXP-LB-US 12K manual p.32 (18kPV) | `Start PV power` | example 300 W: on above it, off below it |
|  | Lux SNA-US 6000 manual p.16, p.37 (6000XP) | `Start PV Power(kW)` [0,25.5]; `Smart Load PV Power` | 0-25.5 kW, default 0.5 kW |
|  | Monitor Center Overview p.26, p.40 | `Start PV Power (kW)` | the least PV power for smart load output |
|  | Monitor Center: 12000XP manual §16.4 p.71; 18kPV manual v2.4.2 p.53; 6000XP manual v1.6.3 p.26, p.31 | `Start PV Power(kW)` (12000XP); `Start PV Power (kW)` | same |
| HR 220 / HR 222 ACCoupleStartSOC / Volt | 12000XP HMI | `AC Couple Start SOC:` (SOC mode) / `AC Couple Start Volt:` (Volt mode), DisCharge p3 | 1 % / 0.1 V |
|  | 12000XP manual p.59 (Fig 14.28) | `AC Couple Start SOC` (50%); `AC Couple Start Volt` (50.0V) | start point for AC coupling |
|  | 18kPV LCD | `Start SOC(%)` / `Start Volt(V)` Charge › AC couple (p50, p51) | 1 % / 0.1 V |
|  | 18kPV manual p.29 (+ p.49 figure) | `Start SOC/Voltage (%/V)` | where the AC-coupled inverters turn on when off-grid (50-70 % suggested) |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `Start SOC(%)`; `Start Volt(V)` (under `AC Couple`) | threshold at which AC-coupled power starts charging the battery off-grid |
|  | 6000XP manual p.24, p.51 setting 32 | `Start SOC/Voltage (%/V)` (p.24); `AC Couple Start Range` (p.51) | Volt 40-59 V (50 V), SOC 0-101 % (50 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (3)` | start SOC and start voltage for AC coupling |
|  | Lux LXP-LB-US 12K manual p.21 (18kPV) | `Start SOC(%)` | where the AC-coupled inverters turn on off-grid |
|  | Lux SNA-US 6000 manual p.16, p.39 (6000XP) | `AC Couple Start SOC(%)`, `AC Couple Start Volt(V)` (p.16); `AC couple Start Volt/Soc` (p.39) | VOL 40-59 V (50 V), SOC 0-101 % (50 %) |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Start Volt(V)/SOC (%)` | AC coupling starts at this voltage / SOC |
|  | Monitor Center: 12000XP manual §16.4 p.70; 18kPV manual v2.4.2 p.46, p.53; 6000XP manual v1.6.3 p.26, p.31 | `AC Couple Start Volt(V)`, `AC Couple Start SOC(%)` (12000XP); `AC Couple Start Volt(V)/SOC (%)` | same |
| HR 221 / HR 223 ACCoupleEndSOC / Volt | 12000XP HMI | `AC Couple End SOC:` / `AC Couple End Volt:` DisCharge p3 | 1 % / 0.1 V |
|  | 12000XP manual p.59 (Fig 14.28) | `AC Couple End SOC` (90%); `AC Couple End Volt` (54.0V) | end point for AC coupling |
|  | 18kPV LCD | `End SOC(%)` / `End Volt(V)` Charge › AC couple (p50, p51) | 1 % / 0.1 V |
|  | 18kPV manual p.29 (+ p.49 figure) | `End SOC/Voltage (%/V)` | where the AC-coupled inverters shut down when off-grid (90 % suggested) |
|  | 18kPV LCD Menu Map PDF p.10, p.17 | `End SOC(%)`; `End Volt(V)` (under `AC Couple`) | threshold at which AC-coupled charging stops off-grid |
|  | 6000XP manual p.25, p.52 setting 32 | `End SOC/Voltage (%/V)` (p.25); `AC Couple End Range` (p.52) | Volt 40-59 V (54 V), SOC 0-101 % (90 %) |
|  | Lux SNA-US 12K manual p.37 (12000XP) | `Discharge (3)` | cut-off SOC for AC coupling |
|  | Lux LXP-LB-US 12K manual p.21 (18kPV) | `End SOC(%)` | where the AC-coupled inverters shut down off-grid |
|  | Lux SNA-US 6000 manual p.16, p.40 (6000XP) | `AC Couple End SOC(%)`, `AC Couple End Volt(V)` (p.16); `AC couple End Volt/Soc` (p.40) | VOL 40-59 V (54 V), SOC 0-101 % (90 %) |
|  | Monitor Center Overview p.26, p.39 | `AC Couple Stop Volt(V)/SOC (%)` | AC coupling stops at this voltage / SOC |
|  | Monitor Center: 12000XP manual §16.4 p.70-71; 18kPV manual v2.4.2 p.46, p.53; 6000XP manual v1.6.3 p.26, p.31 | `AC Couple End Volt(V)`, `AC Couple End SOC(%)` (12000XP); `AC Couple End Volt(V)/SOC (%)` (p.46, v1.6.3 p.26); `AC Couple Stop Volt(V)/SOC (%)` (p.53, v1.6.3 p.31) | same |
| HR 224, 225, 229, 234, 255 (unknown) | others | — | silent: no HMI/LCD field, manual or Monitor Center entry names them |
| HR 226 b2 GridCTConnection | 12000XP HMI | `Grid CT Connection:` checkbox, Application p3 | checking it shows the `CT Sample Ratio` and `CT Direction Reversed` rows |
|  | Lux SNA-US 12K manual p.33 (12000XP) | `Application (3)` | enables the CT function on the grid side; CT ratio 1000:1 default |
|  | others | — | silent (12000XP manual, 18kPV and 6000XP sources, Monitor Center Overview) |
| HR 226 b3 RunWithoutGrid | 18kPV LCD | `Run without grid` checkbox, Advanced (p19) | on/off |
|  | 18kPV manual p.50 figure | same checkbox | figure only; text silent |
|  | 18kPV LCD Menu Map PDF p.12, p.19 | `Run without Grid` | for a true off-grid system; clears the "No AC Connection" warning |
|  | Monitor Center: 18kPV manual v2.4.2 p.48 (Installer Settings) | `Run Without Grid` | for off-grid use with no AC input |
| HR 226 b4 NPEConnectInner | 12000XP HMI | `N-PE Connect (Inner):` checkbox, Application p1 | on/off |
|  | 12000XP manual p.54 | `N-PE Connect (Inner)` | turns the inverter's internal neutral-ground bond on or off (static, not dynamic) |
|  | 6000XP manual p.47 setting 26 | `Neutral-Ground Bonding Function` | internal N-G bond; standby needed to change; default printed Enable |
|  | Lux SNA-US 12K manual p.32 (12000XP) | `Application (1)` | lists N-PE enable on the first Application page |
|  | Lux SNA-US 6000 manual p.35 (6000XP) | `N-PE Connect Function` | Enable / Disable (default) |
|  | Monitor Center: 12000XP manual §16 p.67; 6000XP manual v1.1.7 p.21, v1.6.3 p.28 | `N-PE Bond` (12000XP p.67, 6000XP v1.6.3); `N-PE Connect (Inner)` (6000XP v1.1.7) | bonds AC neutral to ground inside the inverter |
| HR 226 b15 GenQuickChargeStart | 12000XP HMI | `Gen Quick Charge Start:` checkbox, Charge p3 | on/off, drawn from runtime byte `0x2000d192` |
|  | others | — | silent (12000XP manual incl. Fig 14.24 and §16.3; see the note under the second table) |
| HR 227 SystemChargeSOCLimit | 12000XP HMI | `System Charge SOC Limit:` Charge p1 | 1 %, boot `101%` |
|  | 6000XP LCD | setting 36 `batChg`, second view, area 3 | shows the % value |
|  | Monitor Center Overview p.21, p.37 | `System Charge SOC Limit(%)` | the SOC the battery is never charged past; a whole-system cap |
| HR 228 SystemChargeVoltLimit | 12000XP HMI | `System Charge Volt Limit:` Charge p1 | 0.1 V, boot `59.5V` |
|  | 6000XP LCD | setting 36 `batChg`, first view, area 3 | shows register × 0.1 V |
|  | Monitor Center Overview p.21, p.37 | `System Charge Volt Limit(V)` | the voltage the battery is never charged past; a whole-system cap |
| HR 237 GenCoolTime | 12000XP HMI | `Gen Cool Time:` Charge p3 | 0.1 min, 1 dp (`4.2Min` from 42) |
|  | 18kPV manual v2.4.2 p.45, p.51 | `Generator Cool-Down Time (Min)` | how long to let the generator cool before it is used again |
|  | Monitor Center Overview p.24, p.38, p.39 | `Generator Cool-Down Time(Min)` | p.24 and p.39: a rest period before the generator's output is taken again; p.38: how long the generator runs unloaded after the battery hits its stop point, before shutdown |
|  | Monitor Center: 18kPV manual v2.4.2 p.45, p.51 | `Generator Cool-Down Time (Min)` | the rest period before the generator output is re-engaged |
| HR 246 lo Fan3 (slope b0, max speed b1-7) | 12000XP HMI | `Fan3 Max Speed:` / `Fan3 Slope:` field-table entries 23/24 | labels exist, but no page draws them |
|  | 12000XP manual p.59 | `Fan1 – Fan5 Slope`; `Fan1 – Fan5 Max Speed` | per-fan slope enable and maximum speed; Fig 14.27 has no Fan3 row |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `Other` | max speed and slope curve for five fans |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan 1 – 5 Max Speed`; `Fan speed slope 1 – 5` | max speed 10-100 %; slope default or new |
| HR 246 hi / HR 247 lo Fan4, Fan5 (slope b0, max speed b1-7) | 12000XP HMI | `Fan4 Slope:` / `Fan4 Max Speed:` (Other row 4); `Fan5 Slope:` / `Fan5 Max Speed:` (row 5) | checkbox + % |
|  | 12000XP manual p.59 (Fig 14.27) | `Fan1 – Fan5 Slope`; `Fan1 – Fan5 Max Speed` | per-fan slope enable and maximum speed (range printed 10-100 % for slope, 0-100 % for speed) |
|  | Lux SNA-US 12K manual p.38 (12000XP) | `Other` | max speed and slope curve for five fans |
|  | Monitor Center: 12000XP manual §16.5 p.71 | `Fan 1 – 5 Max Speed`; `Fan speed slope 1 – 5` | max speed 10-100 %; slope default or new |
| HR 253 RecoveryThresholdSOC | 12000XP HMI | `Recovery Threshold SOC:` DisCharge p1 (SOC mode) | 1 %, boot `10%` |
|  | 12000XP manual p.58 | — (no field) | resume rule after a cut-off, given as behaviour only |
|  | 6000XP manual v1.7.3 p.2 (spec table) | — (no field) | cut-off return SOC = cut-off SOC + 10 % |
|  | Monitor Center Overview p.37 | `SOC Hysteresis(%)` | a second SOC threshold that widens the band in which charging and discharging trigger |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off SOC(%)` (12000XP); `On Grid EOD Voltage(V)/SOC(%)`, `On Grid EOD SOC(%)` (6000XP) | 12000XP: force-charge 3 %, discharge back after 5 %; 6000XP: discharge resumes above EOD SOC + 10 % |
| HR 254 RecoveryThresholdVolt | 12000XP HMI | `Recovery Threshold Volt:` DisCharge p1 (Volt mode) | 0.1 V, boot 3.0 V |
|  | 12000XP manual p.58 | — (no field) | force charge of +2 V after the cut-off voltage |
|  | 6000XP manual v1.7.3 p.2 (spec table) | — (no field) | lead-acid cut-off return voltage = cut-off + 3 V |
|  | Monitor Center Overview p.37 | `Volt Hysteresis(V)` | a second voltage threshold that widens the band in which charging and discharging trigger |
|  | Monitor Center: 12000XP manual §16.4 p.70; 6000XP manual v1.6.3 p.26, p.31 | `Discharge Cut-off Voltage(V)` (12000XP); `On Grid EOD Voltage(V)/SOC(%)`, `On Grid EOD Voltage(V)` (6000XP) | 12000XP: force charge +2 V, discharge only above 48 V; 6000XP: discharge resumes above EOD voltage + 3 V |
| other 199-252 | others | — | silent |

| field | our description vs the Monitor Center |
|---|---|
| HR 201 PVChgFirstStopVolt | adds: per-model ranges and the HR 75 partner |
| HR 202 ForcedDischgStopVolt | agrees; adds: 18kPV only, range |
| HR 203 GridRegulation | adds: encoding and the HR 1 bit 3 gate |
| HR 204 BatCapacityMirror | adds: it mirrors HR 147 on two models; the per-model ranges |
| HR 205 GridType | adds: encoding, gate and the HR 90 side-effect |
| HR 206 PeakShavingPower1 | adds: unit, range and the HR 179 b7 write gate |
| HR 207 PeakShavingStartSOC1 | adds: range |
| HR 208 PeakShavingStartVolt1 | adds: range |
| HR 209 PeakShavingT1Start | adds: byte encoding |
| HR 210 PeakShavingT1End | adds: byte encoding |
| HR 211 PeakShavingT2Start | adds: byte encoding |
| HR 212 PeakShavingT2End | adds: byte encoding |
| HR 213 SmartLoadStartVolt | agrees; adds: the ≥ comparison, cross-bound with HR 214, per-model ranges |
| HR 214 SmartLoadEndVolt | agrees; adds: the < comparison and ranges |
| HR 215 SmartLoadStartSOC | agrees; adds: cross-bound and ranges |
| HR 216 SmartLoadEndSOC | agrees; adds: cross-bound and ranges |
| HR 217 SmartLoadStartPVPower | agrees; adds: the strict comparison and off-grid exception |
| HR 218 PeakShavingStartSOC2 | conflicts with the Menu Map / v2.4.2 on start vs stop; not settled |
| HR 219 PeakShavingStartVolt2 | as HR 218 |
| HR 220 ACCoupleStartSOC | agrees; adds: ≤ comparison, off-grid-only engagement, ranges |
| HR 221 ACCoupleEndSOC | agrees; adds: ≥ comparison; the 18kPV's odd 101-255 range |
| HR 222 ACCoupleStartVolt | agrees; adds: ≤ comparison, ranges |
| HR 223 ACCoupleEndVolt | agrees; adds: ≥ comparison and the 18kPV range |
| HR 226 b3 RunWithoutGrid | agrees (v2.4.2 Installer Settings) |
| HR 226 b4 NPEConnectInner | agrees (12000XP §16, 6000XP v1.1.7/v1.6.3); Overview silent |
| HR 226 b15 GenQuickChargeStart | — (silent; see note) |
| HR 227 SystemChargeSOCLimit | adds: the 101 = off sentinel and range |
| HR 228 SystemChargeVoltLimit | adds: unit, range and default |
| HR 232 PeakShavingPower2 | adds: unit, range, write gate |
| HR 237 GenCoolTime | adds: the 0.1 min scale; the Overview gives two different meanings (p.24/p.39 vs p.38), and the 18kPV follows the first |
| HR 246 lo b0 Fan3Slope | — (silent; 12000XP §16.5 names fans 1-5 as a range) |
| HR 246 lo b1-7 Fan3MaxSpeed | — (as above) |
| HR 246 hi b0 Fan4Slope | agrees (12000XP §16.5); Overview silent |
| HR 246 hi b1-7 Fan4MaxSpeed | agrees (12000XP §16.5 range 10-100); Overview silent |
| HR 247 b0 Fan5Slope | agrees (12000XP §16.5); Overview silent |
| HR 247 b1-7 Fan5MaxSpeed | agrees (12000XP §16.5); Overview silent |
| HR 253 RecoveryThresholdSOC | narrows: the Overview frames it as a general charge/discharge hysteresis; the 12000XP manual's +5 % resume doesn't match the 10 % default |
| HR 254 RecoveryThresholdVolt | narrows: as HR 253; the 12000XP manual's +2 V doesn't match the 3.0 V default |

The Monitor Center is silent on: HR 224 (unknown), HR 225 (unknown), HR 226 b2 GridCTConnection, HR 229 (unknown), HR 234 (unknown), HR 255 (unknown), other 199-252.

The Modbus PDF names nothing in this block, so it appears once, on the first row. Rows for 18kPV-only registers list only
18kPV sources and the Monitor Center.

**Not cited as HR 226 b15:** the Overview's Monitor-tab buttons `GEN Quick Start` (runs the generator about 20 minutes) and
`Start Quick Charge` (an hour of AC charging, inverter in bypass) (p.7; also 6000XP manual v1.1.7 p.27, 18kPV manual v2.4.2
p.57). Either could be what `Gen Quick Charge Start` triggers; the trace doesn't show which.

### Trace evidence (12000XP)

- **Modbus end (bit-walks of `sub_0801d48c`):** each RAM bit of the sources above maps to the stated register bit; byte-wide sources fill bits 0-7; HR 226 takes `0x2000c87f` bits 16-31 and ORs `0x2000d192` bit 0 into bit 15; HR 227 = `0x2000cddc` bits 16-23; HR 237/253/254 = bytes 3/1/0 of `0x2000cdc8`.
- **HMI end:** Settings field table `0x200008d0` (122 entries × 0x1c; label pointer `+8`, value drawer `+0xc`; labels assigned by `sub_0800593e`). Drawers: 46 `System Charge Volt Limit` `sub_08009af4` (`0x2000cddc` u16, 400-595, fmt 6); 47 `System Charge SOC Limit` `sub_08009b54` (`>>16 & 0xff`, 10-101); 48/49 `PVChg First Stop Volt/SOC` `sub_08009ba8`/`sub_08009c04` (`0x2000cdd4` u16 / `>>16 & 0xff`); 58 `Recovery Threshold SOC` `sub_0800a370` (`ubfx 0x2000cdc8, #8, #8`, 2-100); 59 `Recovery Threshold Volt` `sub_0800a3c4` (byte 0, 10-250, fmt 6); 102 `Gen Cool Time` `sub_08008650` (`>> 24`, 0-999, fmt 0x17); 15 `Buzzer On ExCfg Enable` `sub_080085c2` (`(w << 8) >> 24` = bits 16-23); 61 `Start PV Power` `sub_08009fc2` (`0x2000c8a8`, 0-255); 63-66 Smart Load V/SOC `sub_0800a054`… (`0x2000c8a2/a4/a6/a7`); 68-71 AC Couple `sub_0800a210`/`sub_0800a270`/`sub_0800a2d0`/`sub_0800a326` (`0x2000c8aa/ac/ae/af`); 108 `Gen Quick Charge Start` `sub_0800909a` (`0x2000d0e4+0xae` = `0x2000d192`); 32 `Grid CT Connection` `sub_08008090` (`0x2000c87f` bit 18); 39 `N-PE Connect (Inner)` `sub_08008854` (bit 20); 25-28 Fan4/Fan5 (`0x2000c87d`/`0x2000c87e`); 23/24 Fan3 (`0x2000c885`). Fan3's entries are drawn by no page: the Other page `sub_0800d5dc` draws ids 0x11, 0x14/0x13, 0x16/0x15, 0x1a/0x19, 0x1c/0x1b without branching, and no `sub_08010760` call site passes 0x17/0x18 (details in [HR176_180](HR176_180-power-caps-fans-FunctionEn2.md#trace-evidence-12000xp)).
- <a id="render-checks"></a>**Render checks** (factory HMI in the emulator, RAM seeded after boot):
  - Charge p1: `0x2000cddc = (87<<16)|573` → `System Charge Volt Limit: 57.3V`, `System Charge SOC Limit: 87%`.
  - Application p2: `0x2000cdd4 = (88<<16)|567` → `PVChg First Stop Volt:56.7V`, `PVChg First Stop SOC: 88%`.
  - Common p2: `0x2000cdc8 = (42<<24)|(1<<16)|(33<<8)|27` → `Buzzer On ExCfg Enable: ✓`; Charge p3 → `Gen Cool Time: 4.2Min`.
  - Charge p3: `0x2000d192 = 1` → `Gen Quick Charge Start: ✓`.
  - Application p1/p3: `0x2000c881 = 0x14` (HR 226 b2, b4) → `N-PE Connect (Inner): ✓`, `Grid CT Connection: ✓`.
  - Other: `0x58` → `Fan4 ☐ 44%`, `0x6f` → `Fan5 ✓ 55%`, `(33<<1)|1` → ✓ 33 %, `(22<<1)` → ☐ 22 %; plus all five fans seeded at once (`0x2000c885 = 0x43`, `0x2000c87d = 0x58`, `0x2000c87e = 0x6f`) → `Fan4 ☐ 44%`, `Fan5 ✓ 55%`, and Fan3's 33 % on no screen.
  - DisCharge p1-p3, **Volt mode** (`0x2000c88f = 0x80`): `0x2000c8da = 455` → `Battery Warning Volt: 45.5V` (HR 162); `0x2000c8de = 410` → `Discharge Cut-off Volt: 41.0V` (HR 100); `0x2000c903 = 467` → `On Grid EOD Volt: 46.7V` (HR 169); `0x2000cdc8` byte 0 = 27 → `Recovery Threshold Volt: 2.7V`; `0x2000c880 = 0xA0` → `Smart Load Enable ✓`, `Grid Always On ✓`, `AC Couple Enable ☐` (HR 179 b13/b15 set, b11 clear); `0x2000c8a2/a4 = 531/497` → `53.1V`/`49.7V`; `0x2000c8aa/ac = 505/545` → `50.5V`/`54.5V`.
  - DisCharge **SOC mode**: seeded renders did not reach the page in the harness (the route landed on the Other page content three times — a harness gap, see provenance.md › Harness limits). The SOC fields rest on the drawer trace plus the unseeded crawl, which shows exactly the getter's boot values: `Battery Warning SOC 20%` (HR 164), `Recovery Threshold SOC 10%` (HR 253), Smart Load `0.5kW` / `90%` / `60%` (HR 217/215/216), AC Couple `50%` / `90%` (HR 220/221).

### HR 246 low byte (fan 3): never used on the 12000XP

- **Readers of `0x2000c885`:** the HR getter, default init, the boot sanitizer, and the drawers and editors
  `sub_08008394`/`sub_080083d8` that no page draws. The fan task `sub_080172d0` never reads it. A seeded `0x43` (✓ 33 %) appears
  on no Settings screen.
- **DSP:** flipping bit 0, or changing the max speed from 70 to 30 %, moves no byte. Each value was written on its own fresh
  boot of ceaa-07xx, then DSP config blocks 0-11 were built and compared over the full 64-byte frame, residue offsets included.
  Control: HR 21 bit 1 moves block 0 `0x2c` in the same run.
- **The high byte (Fan4) is live.**

### Names and terminology

- **HR 201:** 12000XP HMI `PVChg First Stop Volt`, 18kPV LCD `Stop charge first Volt(V)` and 18kPV manual "Stop PV Charge
  Priority Volt(V)" (p.48) are the same setting, the target battery voltage that ends PV-charge-first.
- **HR 224, 225, 229, 234, 255:** no HMI field, Modbus PDF row or manual entry names them.
- **HR 253, 254:** the Modbus PDF's `BatLowBack*` (HR 163/165) and the HMI's `Recovery Threshold SOC/Volt` are different
  registers on the 12000XP. The 12000XP manual never names the field, only the resume behaviour (+2 V after a voltage cut-off,
  p.58/p.70; +5 % after an SOC cut-off, p.70), so its different margins aren't a conflict.

### Runtime behaviour of the Smart Load / AC Couple thresholds (12000XP, dynamic)

The factory controllers were driven through these thresholds over Modbus (details
in [IR153_235 › controller test](IR153_235-beyond-spec.md#smart-load-port-controllers-vs-the-manual-dynamic-test)).
These are the comparison semantics a reimplementation
needs.

- **Volt vs SOC:** HR 120 DischgCtrlType selects the pair. Use Volt reads the
  battery voltage truncated to 0.1 V; Use SOC reads the BMS SOC, and a BMS that
  is offline clears the latch.
- **HR 213 / 215 (Smart Load start):** on at value **≥** start.
- **HR 214 / 216 (Smart Load end):** off at value **<** end. At exactly the end
  value it stays on.
- **HR 217 (Start PV power):** engaged while ⌊PV / 100 W⌋ > HR 217, checked on
  every pass. With HR 217 = 5 that is 600 W on, 599 W off. The check is skipped
  in Battery off-grid and PV off-grid.
- **HR 222 / 220 (AC Couple start):** on at value **≤** start.
- **HR 223 / 221 (AC Couple end):** off at value **≥** end. The AC Couple
  controller only engages in Battery off-grid, except with HR 21 b15 Export to
  Grid on (on-grid states).
- **No engage delay on the ARM:** a controller engages on the next control pass.

<a id="generator-cool-down"></a>

### Generator cool-down (HR 237)

**Every model scales it the same way: one count is 6 s (0.1 min).**

| model | where the timer runs | scale |
|---|---|---|
| 12000XP (`ceaa-07xx`) | ARM `sub_0801887c`, limit `0x2000d954`, counter `0x2000d95c` | HR 237 × 300 ticks of 20 ms |
| 6000XP (`ccaa-xx12xx`; same code in `ccaa-xx15xx`) | ARM @`0x0801190c`, limit `0x2000725c`, counter `0x20007264`; not pushed to the DSP | HR 237 × 300 ticks of 20 ms |
| 18kPV (`FAAB-1Bxx` + DSP `FAAB-xx1C`) | DSP `0x83878`, value `0x11737`, counter `0x10056` | HR 237 × 60 000 ticks of 100 µs |

**The 18kPV sequence.** The ARM starts and stops the generator; the DSP applies HR 237.

1. **Stop condition met.** `sub_080130dc` sees SOC or voltage reach the end limit and sets `0x200098dd` bit 4 (@`0x080133e4`). It
   goes to the DSP as config block 5 byte `0xb` bit 4 and lands in `0x11544` bit 9.
2. **Unloaded run.** The DSP sets `0x1034a` bit 10 (@`0x83871`, if its own inverter-ready checks pass), and its AC-input check
   `FUN_00090382` then reports the input as not usable. Once the inverter's state shows it off the input (`0x20009aff` bits 6-7), the
   ARM counts a fixed 6000 ticks (2 min, @`0x080134ea`), ends the generator run and clears the bit.
3. **Hold.** From that moment the DSP counts HR 237 × 60 000 ticks before it clears `0x1034a` bit 10. Until then it won't take the
   AC input, so a generator that is still spinning down isn't picked up again.

So on the 18kPV HR 237 is the **rest before the input is used again**, the meaning in the 18kPV manual and the Overview's p.24 and
p.39. The unloaded run (Overview p.38) exists too, but its 2 min are fixed.

- **Value path:** block 3 byte `0x20` (`tools/dsppush18k.py 237=1,3`), stored by the DSP parser `FUN_000966c1` @`0x969f5`, which
  raises anything under 4 to 4. So writes of 1-3 act as 0.4 min.
- **Tick:** `0x83878` is in the routine loaded at `0x837ae` that runs from RAM `0xbfae`. The ePWM1 interrupt calls it on every second
  pass (toggle `0x10029`). TBPRD is 1500, up-down, one interrupt per period, on a 60 MHz ePWM clock: 20 kHz, halved to 10 kHz. The
  120 MHz system clock behind that is the one the firmware passes to its own timer setup.
- **When the hold applies:** the check uses the flag with Micro-grid on (HR 110 bit 2) or with `0x10be9` bit 15 set, which looks
  like "input is the generator port" (inferred).
- **Other DSP builds:** `Para375` xx1C has the same code at `0x83879`, and `Para375` xx27 has the same timer at `0x83921`. It wasn't
  found by pattern in xx17 or xx18, which weren't followed further, although the release notes introduce the setting in FAAB-1818.
- **The XPs** run the same pair of timers in the same order: a fixed 6000 ticks, then HR 237. What each phase holds off isn't traced
  there, so the 18kPV reading is likely but not shown for them.
- **Method:** static Ghidra decompile and disassembly (setup as [docs/56](../../56-6000xp-dsp-ingest-vs-12000xp.md#ghidra-setup-used)). The auto-analysis leaves
  `0x837ae` undisassembled; `tools/ghidra/Gaps.java` recovers it. No DSP was emulated and no unit was timed.

### Conflicts

- **HR 218 and 219, start or stop:** the 18kPV manual p.55 and the Monitor Center Overview call set 2 a second start point;
  the LCD Menu Map and 18kPV manual v2.4.2 say it is where peak-shaving stops. The role isn't traced.
- **HR 237, two meanings:** the Overview gives a rest period before the generator's output is taken again (p.24, p.39), and
  how long the generator runs unloaded before shutdown (p.38). The 18kPV trace settles it as the rest
  ([trace](#generator-cool-down)); on the XPs it is still open.
- **HR 237 on the 12000XP, range:** the HMI editor allows 0-999 (99.9 min), but the value is served from a single byte, which
  holds at most 255.
- **Number of served registers on the 12000XP:** the trace summary counted 26 served and 31 constant 0, but the
  lists in the 12000XP section give 24 and 33.

## Test coverage

_Tests that exercise these registers. **Keep this list current when you add or change a test** (see [AGENTS.md](../../../AGENTS.md))._

- **HR 213, 214, 217, 222, 223** (as controller inputs, Use-Volt mode): [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_ac_couple_controller_and_ir153` / `test_smart_load_controller_and_ir232`. SOC-mode thresholds (HR 215, 216, 220, 221) were checked by hand, not in a test.
- **HR 246, HR 247:** [`tests/test_arm_sim_factory_only.py`](../../../tests/test_arm_sim_factory_only.py) `test_fan_cfg_write_validator` — factory oracle for the per-byte 10-100 % write range, HR 247's ignored high byte, and the byte → RAM placement (Fan3 `0x2000c885`, Fan4 `0x2000c87d`, Fan5 `0x2000c87e`).
- The rest of HR 199-255: **no test yet.** None is in `wrsem_expected.py`, `SETTINGS_MAP`/`SETTINGS_DEFAULTS`, or any contract.

## History

- 2026-12, [user override](provenance.md#user-overrides): HR 201 on the 12000XP (high on evidence) and 6000XP is never published. It
  replaces the earlier override that published it on the 6000XP.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 201, HR 227, HR 228, HR 237 on the 12000XP went from medium to high.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 246 lo b0, lo b1-7 on the 12000XP went from high to n/a (unused).
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 253, HR 254 on the 12000XP went from medium to high name, medium default.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 228 on the 18kPV went from medium to high.
- 2026-12, [Monitor Center rule](provenance.md#monitor-center-documents-owner-decision-2026-12): HR 201, HR 213, HR 214, HR 215, HR 216, HR 217, HR 220, HR 221, HR 222, HR 223, HR 226 b4, HR 227, HR 228, HR 253, HR 254 on the 6000XP went from medium to high.
- 2026-12, [never-used rule](provenance.md#never-used-fields-owner-decision-2026-12): HR 225 on the 6000XP went from low to n/a (unused).
- 18kPV: a note here put the `Run without grid` checkbox (HR 226 b3) on the Basic page. It is on the Advanced page.
- 18kPV: an early probe saw every HR 203 / 205 write of a US value refused, because the emulator boots with HR 1 bit 3 clear.
- 2026-12, **corrected:** HR 228 on the 18kPV and HR 201 on the 6000XP went from high to low. Their medium rested on "firmware
  bounds + Modbus PDF", but the PDF has no row for either, so the Monitor Center rule had no medium to raise.
- 2026-12: HR 201 on the 6000XP went from low to high by user override.
- 2026-12, **corrected:** HR 237 on the 18kPV went from low to high. This file called the 18kPV manual silent; v2.4.2 names the setting
  on p.45 and p.51. The DSP trace added the scale and the meaning.
- 2026-12: HR 237 on the 6000XP went from low to high by user override.
