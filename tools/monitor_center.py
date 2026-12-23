#!/usr/bin/env python3
"""EG4's Monitor Center settings pages against our register data.

Runs the saved Working Mode pages offline (tools/monitor_center_render.js, so with the ranges the site's own scripts set), turns each
range into raw register values and compares it with data/models/*.yaml.

    python3 tools/monitor_center.py            # one line per setting: what the site allows, and what a write accepts
    python3 tools/monitor_center.py --apply    # put the site's ranges in the data (the `site` range)
    python3 tools/monitor_center.py --check    # fail if the data's `site` ranges aren't what the pages give
    python3 tools/monitor_center.py --6000xp   # the same list for the 12000XP's page run as a 6000XP
    python3 tools/monitor_center.py --names    # EG4's parameter names by register, as a table

The pages are private (lxp-factory/monitor-center; --pages to point elsewhere) and give no register numbers: NAMES below ties EG4's
parameter names to our fields by meaning. Hours, minutes and on/off switches are left out. Needs PyYAML, Node and Playwright.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dongle_data as D  # noqa: E402

# model: (page, unit to render it as; None = the saved unit itself, which runs our reference image)
PAGES = {"12000XP": ("EG4-Monitor-Center-WorkingMode-12000XP.html", ("SlaveVersion=0x07", "FwVersion=0x09")),
         "18kPV": ("EG4-Monitor-Center-WorkingMode-18kPV.html", None)}
# The 6000XP uses the 12000XP's page, so that one is run as a 6000XP. Weaker than its own page: whatever the scripts don't set is as the
# server wrote it for the 12000XP. Listed by --6000xp only, and never put in the data.
STAND_IN = {"6000XP": (PAGES["12000XP"][0], ("DeviceType=3", "Standard=ccaa", "SlaveVersion=0x12", "FwVersion=0x12", "PowerRating=4", "UsVersion=1"))}
OTHER_MODEL = "snaProEu612k"      # a hidden copy of a setting, for another inverter
NAMES = {
    "MODEL_BIT_BATTERY_TYPE": "BatteryType", "MODEL_BIT_LITHIUM_TYPE": "LithiumType", "MODEL_BIT_LEAD_ACID_TYPE": "LeadAcidCapacity",
    "MODEL_BIT_MEASUREMENT": "AFCIPollEn", "MODEL_BIT_METER_BRAND": "MeterBrand",
    "HOLD_PV_INPUT_MODE": "PVInputModel", "HOLD_START_PV_VOLT": "StartPVVolt",
    "HOLD_AC_CHARGE_POWER_CMD": "ACChgPowerCMD", "HOLD_AC_CHARGE_SOC_LIMIT": "ACChgSOCLimit",
    "HOLD_FORCED_CHG_POWER_CMD": "ChgFirstPowerCMD", "HOLD_FORCED_CHG_SOC_LIMIT": "ChgFirstSOCLimit",
    "HOLD_FORCED_DISCHG_POWER_CMD": "ForcedDischgPowerCMD", "HOLD_FORCED_DISCHG_SOC_LIMIT": "ForcedDischgSOCLimit",
    "HOLD_LEAD_ACID_CHARGE_VOLT_REF": "ChargeVoltRef_holding", "HOLD_LEAD_ACID_DISCHARGE_CUT_OFF_VOLT": "CutVoltForDischg",
    "HOLD_LEAD_ACID_CHARGE_RATE": "ChargeCurr", "HOLD_LEAD_ACID_DISCHARGE_RATE": "DischgCurr",
    "HOLD_FEED_IN_GRID_POWER_PERCENT": "MaxBackFlow", "HOLD_DISCHG_CUT_OFF_SOC_EOD": "EOD",
    "BIT_CT_SAMPLE_RATIO": "FunctionEn1_CTSampleRatio", "HOLD_SET_MASTER_OR_SLAVE": "SetSystemType",
    "HOLD_SET_COMPOSED_PHASE": "SetComposedPhase", "HOLD_VBAT_START_DERATING": "VbatStartDerating",
    "HOLD_CT_POWER_OFFSET": "wCT_PowerOffset", "HOLD_SOC_LOW_LIMIT_EPS_DISCHG": "SOCLowLimitForEPSDischg",
    "BIT_AC_CHARGE_TYPE": "stSysEnable_ACChargeType", "BIT_GENERATOR_CHARGE_TYPE": "stSysEnable_GenChargeType",
    "HOLD_FLOATING_VOLTAGE": "FloatChargeVolt",
    "_12K_HOLD_LEAD_CAPACITY": {"12000XP": "BatteryCapacity", "6000XP": "BatteryCapacity", "18kPV": "BatCapacityMirror"},
    "HOLD_EQUALIZATION_VOLTAGE": "EqualizationVolt", "HOLD_EQUALIZATION_PERIOD": "EqualizationInterval",
    "HOLD_EQUALIZATION_TIME": "EqualizationTime",
    "HOLD_AC_CHARGE_START_BATTERY_VOLTAGE": "ACChgStartVolt", "HOLD_AC_CHARGE_END_BATTERY_VOLTAGE": "ACChgEndVolt",
    "HOLD_AC_CHARGE_START_BATTERY_SOC": "ACChgStartSOC", "HOLD_AC_CHARGE_END_BATTERY_SOC": "ACChgEndSOC",
    "HOLD_BATTERY_WARNING_VOLTAGE": "BatLowVoltage", "HOLD_BATTERY_WARNING_SOC": "BatLowSOC",
    "HOLD_AC_CHARGE_BATTERY_CURRENT": {"12000XP": "ACChgBatCurrent", "6000XP": "ACChgBatCurrent"}, "HOLD_ON_GRID_EOD_VOLTAGE": "OngridEOD_Voltage",
    "HOLD_MAX_AC_INPUT_POWER": "MaxGridInputPower", "HOLD_MAX_GENERATOR_INPUT_POWER": "GenRatePower",
    "BIT_FAN_1_MAX_SPEED": "Fan1MaxSpeed", "BIT_FAN_2_MAX_SPEED": "Fan2MaxSpeed",
    "OFF_GRID_HOLD_GEN_CHG_START_VOLT": "GenChgStartVolt", "OFF_GRID_HOLD_GEN_CHG_END_VOLT": "GenChgEndVolt",
    "OFF_GRID_HOLD_GEN_CHG_START_SOC": "GenChgStartSOC", "OFF_GRID_HOLD_GEN_CHG_END_SOC": "GenChgEndSOC",
    "OFF_GRID_HOLD_MAX_GEN_CHG_BAT_CURR": "MaxGenChgBatCurr", "_12K_HOLD_CHARGE_FIRST_VOLT": "PVChgFirstStopVolt",
    "_12K_HOLD_STOP_DISCHG_VOLT": "ForcedDischgStopVolt", "_12K_HOLD_GRID_TYPE": "GridType",
    "_12K_HOLD_GRID_PEAK_SHAVING_POWER": "PeakShavingPower1", "_12K_HOLD_GRID_PEAK_SHAVING_POWER_2": "PeakShavingPower2",
    "_12K_HOLD_GRID_PEAK_SHAVING_SOC": "PeakShavingStartSOC1", "_12K_HOLD_GRID_PEAK_SHAVING_SOC_2": "PeakShavingStartSOC2",
    "_12K_HOLD_GRID_PEAK_SHAVING_VOLT": "PeakShavingStartVolt1", "_12K_HOLD_GRID_PEAK_SHAVING_VOLT_2": "PeakShavingStartVolt2",
    "_12K_HOLD_SMART_LOAD_START_VOLT": "SmartLoadStartVolt", "_12K_HOLD_SMART_LOAD_END_VOLT": "SmartLoadEndVolt",
    "_12K_HOLD_SMART_LOAD_START_SOC": "SmartLoadStartSOC", "_12K_HOLD_SMART_LOAD_END_SOC": "SmartLoadEndSOC",
    "_12K_HOLD_START_PV_POWER": "SmartLoadStartPVPower",
    "_12K_HOLD_AC_COUPLE_START_SOC": "ACCoupleStartSOC", "_12K_HOLD_AC_COUPLE_END_SOC": "ACCoupleEndSOC",
    "_12K_HOLD_AC_COUPLE_START_VOLT": "ACCoupleStartVolt", "_12K_HOLD_AC_COUPLE_END_VOLT": "ACCoupleEndVolt",
    "HOLD_SYSTEM_CHARGE_SOC_LIMIT": "SystemChargeSOCLimit", "HOLD_SYSTEM_CHARGE_VOLT_LIMIT": "SystemChargeVoltLimit",
    "_12K_HOLD_GEN_COOL_DOWN_TIME": "GenCoolTime",
}


def render(pages, model):
    page, unit = {**PAGES, **STAND_IN}[model]
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "page.json")
        subprocess.run(["node", os.path.join(HERE, "monitor_center_render.js"), os.path.join(pages, page),
                        os.path.join(pages, "site-scripts"), out, *(unit or ())], check=True)
        with open(out) as f:
            return json.load(f)["controls"]


def compress(codes):
    """[0, 1, 2, 5] -> '0-2, 5', in the data's range notation."""
    runs = []
    for c in sorted(codes):
        if runs and c == runs[-1][1] + 1:
            runs[-1][1] = c
        else:
            runs.append([c, c])
    if "-" not in f"{runs[0][0]}-{runs[0][1]}" or runs[0][0] == runs[0][1]:      # the notation starts with a run, or is a plain list
        return ", ".join(map(str, sorted(codes)))
    return ", ".join(f"{a}-{b}" if a < b else str(a) for a, b in runs)


def raw(control, entry, signed):
    """The raw range of one control as (low, high) or a set of codes; None if it gives none."""
    if control["options"]:
        codes = {int(v) for v, _ in control["options"] if re.fullmatch(r"\d+", v)}
        return codes or None
    m = re.match(r"\[(-?[\d.]+), (-?[\d.]+)", control["shown"] or "")      # "[0, 250/65534]": the first is a single unit's
    if not m:
        return None
    return tuple(int(Decimal(x) / Decimal(str(entry.get("scale", 1)))) for x in m.groups())


def site_ranges(controls, model, fields, data):
    """{(key, field): (EG4 names, range text)}"""
    out = {}
    for name, field in NAMES.items():
        field = field.get(model) if isinstance(field, dict) else field
        found = [(k, e) for k, e in D.entries(data, "HR") if e["field"] == field]
        here = [c for c in controls if c["name"] == name and OTHER_MODEL not in " ".join(c["hidden"])]
        for key, e in found:
            got = [r for r in (raw(c, e, False) for c in here) if r]
            shown = [r for c, r in ((c, raw(c, e, False)) for c in here) if r and not c["hidden"]] or got
            if not shown:
                continue
            if isinstance(shown[0], set):
                text = compress(set().union(*shown))
            else:                                       # shown in two places with two ranges: the wider
                lo, hi = min(r[0] for r in shown), max(r[1] for r in shown)
                text = f"{lo}..{hi}" if lo < 0 else f"{lo}-{hi}"
            out[key, field] = (name, text)
    return out


def apply(model, ranges):
    path = os.path.join(D.DATA, "models", model.lower() + ".yaml")
    with open(path) as f:
        lines = f.read().split("\n")
    for (key, field), (_, text) in ranges.items():
        text = f'"{text}"' if "," in text else text
        at = [i for i, l in enumerate(lines) if f"field: {field}," in l]
        if len(at) != 1:
            sys.exit(f"{model} HR {key}: {len(at)} lines for {field}")
        l = re.sub(r', site: ("[^"]*"|[^,}]*)(?=[,}])', "", lines[at[0]])
        lines[at[0]] = re.sub(r"(range: \{[^}]*)\}", lambda m: f"{m[1]}, site: {text}}}", l, count=1) if "range: {" in l \
            else re.sub(r"\}$", f", range: {{site: {text}}}}}", l)
    with open(path, "w") as f:
        f.write("\n".join(lines))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pages", default=os.path.join(HERE, "..", "..", "lxp-factory", "monitor-center"))
    for a in ("--apply", "--check", "--names"):
        p.add_argument(a, action="store_true")
    p.add_argument("--6000xp", dest="stand_in", action="store_true")
    a = p.parse_args()
    if a.stand_in and (a.apply or a.check or a.names):
        p.error("--6000xp only lists")
    if not os.path.isdir(a.pages):
        sys.exit(f"no pages in {a.pages} (they are private: see docs/65)")
    fields, models, _ = D.load()
    bad, names = 0, {}
    for model in STAND_IN if a.stand_in else PAGES:
        ranges = site_ranges(render(a.pages, model), model, fields, models[model])
        known = {(k, e["field"]): e for k, e in D.entries(models[model], "HR")}
        for (key, field), (name, text) in ranges.items():
            names.setdefault((name, field), {})[model] = key
            r = known[key, field].get("range", {})
            if a.check and r.get("site") != text:
                bad += 1
                print(f"{model} HR {key} {field}: the page gives {text}, the data {r.get('site')}")
            elif not (a.check or a.apply or a.names):
                w = r.get("write")
                same = "" if w in D.WRITE_WORDS or w is None else "same" if D.codes(str(w)) == D.codes(text) else "narrower" \
                    if D.codes(text) < D.codes(str(w)) else "WIDER"
                print(f"{model:8} HR {key!s:9} {field:26} site {text:22} write {w!s:14} {same}")
        if a.apply:
            apply(model, ranges)
        extra = [k for k, e in known.items() if "site" in e.get("range", {}) and k not in ranges]
        if a.check and extra:
            bad += len(extra)
            print(f"{model}: a site range that no page gives: {extra}")
    if a.names:
        print("| EG4's name | our field | " + " | ".join(PAGES) + " |\n|" + "---|" * (2 + len(PAGES)))
        for (name, field), at in sorted(names.items(), key=lambda x: int(re.match(r"\d+", str(min(x[1].values(), key=str)))[0])):
            print(f"| `{name}` | `{field}` | " + " | ".join(f"HR {at[m]}" if m in at else "—" for m in PAGES) + " |")
    if a.check:
        print(f"{bad} differences")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
