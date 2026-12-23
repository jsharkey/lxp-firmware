#!/usr/bin/env python3
"""EG4's Monitor Center settings pages against our register data.

Runs the pages fetched for each model offline (tools/monitor_center_render.js, so with the ranges the site's own scripts set), turns each
range into raw register values and compares it with data/models/*.yaml.

    python3 tools/monitor_center.py            # one line per setting: what the site allows, and what a write accepts
    python3 tools/monitor_center.py --apply    # put the site's ranges in the data (the `site` range)
    python3 tools/monitor_center.py --check    # fail if the data's `site` ranges aren't what the pages give
    python3 tools/monitor_center.py --names    # EG4's parameter names by register, as a table

The pages are private (the lxp-factory checkout; --factory to point elsewhere) and give no register numbers: NAMES, TIMES and GRIDBOSS below
tie EG4's parameter names to our fields by meaning. On/off switches are left out. Needs PyYAML, Node and Playwright.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dongle_data as D  # noqa: E402

SAVED, TOUR = "monitor-center", os.path.join("firmware_archive", "eg4_tour")      # the owner's saved pages, and the ones a script fetched later
# model: (page, unit to render it as; None = the saved unit itself, which runs our reference image)
PAGES = {"12000XP": (SAVED + "/EG4-Monitor-Center-WorkingMode-12000XP.html", ("SlaveVersion=0x07", "FwVersion=0x09")),
         "18kPV": (SAVED + "/EG4-Monitor-Center-WorkingMode-18kPV.html", None),
         # fetched without a GridBOSS on the account, so run as one
         "GridBOSS": (TOUR + "/pages/maintain_workingMode_midbox@ceaa-0507_type11_power7.html", ("DeviceType=9",))}
# The older Remote Set page: only for the settings that Working Mode lacks, as it sets its limits only once a unit is picked.
OLD_PAGES = {"12000XP": (TOUR + "/pages/maintain_remoteSetOffGrid@ceaa-0507_type11_power7.html", None)}
# Models that share another one's page: that page, run as if the unit were theirs. Whatever the scripts don't set is as the server wrote it
# for the page's own model, so only a range that comes out different is taken as this model's ("own" in the list) and goes in the data.
STAND_IN = {"6000XP": ("12000XP", ("DeviceType=3", "Standard=ccaa", "SlaveVersion=0x12", "FwVersion=0x12", "PowerRating=4", "UsVersion=1")),
            "XR 60": ("18kPV", ("DeviceType=6", "SubDeviceType=0", "PowerRating=12", "Dtc=1", "MachineType=1", "VoltClass=1", "Odm=4",
                                "Standard=FCAA", "SlaveVersion=0x07", "FwVersion=0x09", "UsVersion=1"))}
# The GridBOSS's own settings, # being the port. Its page also has the inverters' settings, which aren't its registers. Left out: the generator
# charge start SOC, which the page gives the voltage's range (40-57).
GRIDBOSS = {
    "MIDBOX_HOLD_SL_START_SOC_#": "SmartLoadStartSOC", "MIDBOX_HOLD_SL_END_SOC_#": "SmartLoadEndSOC",
    "MIDBOX_HOLD_SL_START_VOLT_#": "SmartLoadStartVolt", "MIDBOX_HOLD_SL_END_VOLT_#": "SmartLoadEndVolt",
    "MIDBOX_HOLD_AC_START_SOC_#": "ACCoupleStartSOC", "MIDBOX_HOLD_AC_END_SOC_#": "ACCoupleEndSOC",
    "MIDBOX_HOLD_AC_START_VOLT_#": "ACCoupleStartVolt", "MIDBOX_HOLD_AC_END_VOLT_#": "ACCoupleEndVolt",
    "MIDBOX_HOLD_SL_START_PV_P_#": "SheddingStartPVPower",
    "MIDBOX_HOLD_SL_PS_START_SOC_#": "SheddingStartSOC", "MIDBOX_HOLD_SL_PS_END_SOC_#": "SheddingEndSOC",
    "MIDBOX_HOLD_SL_PS_START_VOLT_#": "SheddingStartVolt", "MIDBOX_HOLD_SL_PS_END_VOLT_#": "SheddingEndVolt",
    "HOLD_MAX_GENERATOR_INPUT_POWER": "GenRatePower", "OFF_GRID_HOLD_MAX_GEN_CHG_BAT_CURR": "MaxGenChgBatCurr",
    "OFF_GRID_HOLD_GEN_CHG_START_VOLT": "GenChgStartVolt", "OFF_GRID_HOLD_GEN_CHG_END_VOLT": "GenChgEndVolt",
    "OFF_GRID_HOLD_GEN_CHG_END_SOC": "GenChgEndSOC",
    "MIDBOX_HOLD_GEN_WARN_UP_TIME": "GenWarmUpTime", "MIDBOX_HOLD_GEN_REMOTE_TURN_OFF_TIME": "GenRemoteOffTime",
    **{f"BIT_MIDBOX_SP_MODE_{n}": f"SmartPort{n}Mode" for n in range(1, 5)},
    **{f"HOLD_MIDBOX_{a}_#_{end.upper()}_{unit.upper()}_{n}": f"{b}T{n}{end}{unit}" for a, b in (("SL", "SmartLoad"), ("AC_COUPLE", "ACCouple"))
       for n in (1, 2, 3) for end in ("Start", "End") for unit in ("Hour", "Minute")}}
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
    "_12K_HOLD_LEAD_CAPACITY": {"12000XP": "BatCapacityMirror", "6000XP": "BatteryCapacity", "18kPV": "BatCapacityMirror", "XR 60": "BatCapacityMirror"},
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
    "HOLD_LINE_MODE_INPUT": "LineMode", "BIT_DISCHG_CONTROL_TYPE": "stSysEnable_DischgCtrlType",
}
# The time windows. The peak-shaving ones have a plain number for a name.
TIMES = {f"HOLD_{a}_{end.upper()}_{unit.upper()}{n and '_' + n}": f"{b}{end}{unit}{n}"
         for a, b in (("AC_CHARGE", "ACChg"), ("AC_FIRST", "ACFirst"), ("FORCED_CHARGE", "ChgFirst"), ("FORCED_DISCHARGE", "ForcedDischg"))
         for n in ("", "1", "2") for end in ("Start", "End") for unit in ("Hour", "Minute")}
TIMES.update({f"LSP_HOLD_DIS_CHG_POWER_TIME_{37 + i}": "PeakShavingT" + t for i, t in enumerate(
    f"{n}{end}{unit}" for n in (1, 2) for end in ("Start", "End") for unit in ("Hour", "Minute"))})


def render(factory, page, unit):
    with tempfile.TemporaryDirectory() as tmp:
        out, scripts = os.path.join(tmp, "page.json"), os.path.join(factory, SAVED, "site-scripts")
        if page.startswith(TOUR):                       # these came with newer scripts, but not the libraries
            os.symlink(os.path.join(factory, TOUR, "scripts"), os.path.join(tmp, "js"))
            os.symlink(os.path.join(scripts, "lib"), os.path.join(tmp, "lib"))
            scripts = tmp
        subprocess.run(["node", os.path.join(HERE, "monitor_center_render.js"), os.path.join(factory, page), scripts, out, *(unit or ())], check=True)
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


def raw(control, entry):
    """The raw range of one control as (low, high) or a set of codes; None if it gives none."""
    if control["options"]:
        codes = {int(v) for v, _ in control["options"] if re.fullmatch(r"\d+", v)}
        return codes or None
    m = re.match(r"\[(-?[\d.]+), (-?[\d.]+)", control["shown"] or "")      # "[0, 250/65534]": the first is a single unit's
    if not m:
        return None
    return tuple(int(Decimal(x) / Decimal(str(entry.get("scale", 1)))) for x in m.groups())


def names(model):
    """[(EG4's name, our field)]"""
    if model == D.old.GB:
        return [(n.replace("#", p), f) for n, f in GRIDBOSS.items() for p in ("1234" if "#" in n else "1")]
    return [(n, f.get(model) if isinstance(f, dict) else f) for n, f in {**NAMES, **TIMES}.items()]


def site_ranges(controls, model, data):
    """{(key, field): (EG4 name, range text)}"""
    out = {}
    for name, field in names(model):
        found = [(k, e) for k, e in D.entries(data, "HR") if e["field"] == field and e["rating"] != "inherited"]
        here = [c for c in controls if c["name"] == name and OTHER_MODEL not in " ".join(c["hidden"])]
        for key, e in found:
            got = [r for r in (raw(c, e) for c in here) if r]
            shown = [r for c, r in ((c, raw(c, e)) for c in here) if r and not c["hidden"]] or got
            if not shown:
                continue
            if isinstance(shown[0], set):
                text = compress(set().union(*shown))
            else:                                       # shown in two places with two ranges: the wider
                lo, hi = min(r[0] for r in shown), max(r[1] for r in shown)
                text = f"{lo}..{hi}" if lo < 0 else f"{lo}-{hi}"
            if out.setdefault((key, field), (name, text))[1] != text:
                sys.exit(f"{model} HR {key} {field}: {name} gives {text}, not {out[key, field][1]} as {out[key, field][0]} does")
    return out


def own(controls, base):
    """The names of the settings whose range the scripts set for this model."""
    def by_name(cs):
        out = {}
        for c in cs:
            out.setdefault(c["name"], []).append(c["shown"])
        return out
    a, b = by_name(controls), by_name(base)
    return {n for n in a if a[n] != b.get(n)}


def all_ranges(factory, models):
    """{model: (every range, the ones that go in the data)}"""
    jobs = {m: p for m, p in PAGES.items()}
    jobs.update({m: (PAGES[base][0], unit) for m, (base, unit) in STAND_IN.items()})
    jobs.update({("old", m): p for m, p in OLD_PAGES.items()})
    with ThreadPoolExecutor(4) as pool:
        controls = dict(zip(jobs, pool.map(lambda j: render(factory, *j), jobs.values())))
    for m in OLD_PAGES:
        have = {c["name"] for c in controls[m]}
        controls[m] += [c for c in controls.pop(("old", m)) if c["name"] not in have]
    out = {}
    for m, cs in controls.items():
        ranges = site_ranges(cs, m, models[m])
        mine = own(cs, controls[STAND_IN[m][0]]) if m in STAND_IN else None
        out[m] = ranges, {k: v for k, v in ranges.items() if mine is None or v[0] in mine}
    return out


def apply(model, ranges):
    path = os.path.join(D.DATA, "models", model.lower().replace(" ", "") + ".yaml")
    with open(path) as f:
        lines = f.read().split("\n")
    for (key, field), (_, text) in ranges.items():
        text = f'"{text}"' if "," in text else text
        at = [i for i, l in enumerate(lines) if f"field: {field}," in l and l.strip(" -{").startswith((f"{key}:", "field:"))]
        if len(at) != 1:
            sys.exit(f"{model} HR {key}: {len(at)} lines for {field}")
        l = re.sub(r', site: ("[^"]*"|[^,}]*)(?=[,}])', "", lines[at[0]])
        lines[at[0]] = re.sub(r"(range: \{[^}]*)\}", lambda m: f"{m[1]}, site: {text}}}", l, count=1) if "range: {" in l \
            else re.sub(r"\}$", f", range: {{site: {text}}}}}", l)
    with open(path, "w") as f:
        f.write("\n".join(lines))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--factory", default=os.path.join(HERE, "..", "..", "lxp-factory"), help="the lxp-factory checkout")
    for a in ("--apply", "--check", "--names"):
        p.add_argument(a, action="store_true")
    a = p.parse_args()
    factory = os.path.abspath(a.factory)
    if not os.path.isdir(os.path.join(factory, SAVED)):
        sys.exit(f"no pages in {factory} (they are private: see docs/65)")
    _, models, _ = D.load()
    bad, table, inverters = 0, {}, [m for m in [*PAGES, *STAND_IN] if m != D.old.GB]
    for model, (listed, ranges) in all_ranges(factory, models).items():
        known = {(k, e["field"]): e for k, e in D.entries(models[model], "HR")}
        for (key, field), (name, text) in (ranges if a.check or a.apply else listed).items():
            if model != D.old.GB and name not in TIMES:
                table.setdefault((name, field), {})[model] = key
            r = known[key, field].get("range", {})
            if a.check and r.get("site") != text:
                bad += 1
                print(f"{model} HR {key} {field}: the page gives {text}, the data {r.get('site')}")
            elif not (a.check or a.apply or a.names):
                w = r.get("write")
                same = "" if w in D.WRITE_WORDS or w is None else "same" if D.codes(str(w)) == D.codes(text) else "narrower" \
                    if D.codes(text) < D.codes(str(w)) else "WIDER"
                print(f"{model:8} HR {key!s:9} {field:26} site {text:22} write {w!s:14} {same:9} {'own' if model in STAND_IN and (key, field) in ranges else ''}".rstrip())
        if a.apply:
            apply(model, ranges)
        extra = [k for k, e in known.items() if "site" in e.get("range", {}) and k not in ranges]
        if a.check and extra:
            bad += len(extra)
            print(f"{model}: a site range that no page gives: {extra}")
    if a.names:
        print("| EG4's name | our field | " + " | ".join(inverters) + " |\n|" + "---|" * (2 + len(inverters)))
        for (name, field), at in sorted(table.items(), key=lambda x: int(re.match(r"\d+", str(min(x[1].values(), key=str)))[0])):
            print(f"| `{name}` | `{field}` | " + " | ".join(f"HR {at[m]}" if m in at else "—" for m in inverters) + " |")
    if a.check:
        print(f"{bad} differences")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
