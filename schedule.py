from __future__ import annotations
import os
from typing import List
from dataclasses import dataclass
from datetime import datetime, timedelta, date as Date
import io

CHECKBOX = "- [ ]"

class Node: pass

@dataclass
class Section:
    id: str
    title: str
    items: List[Node]
    when: str | None = None

@dataclass
class Checkbox(Node):
    field: str
    text: Node

@dataclass
class Text(Node):
    content: str

@dataclass
class RealValue(Node):
    field: str
    content: float | None

# ---------- Calendar basics ----------
today = datetime.now().date()
start_date = Date(2025, 8, 18)  # fixed start; change if you like

# Build 12-week day-by-day calendar (84 days)
dates = [start_date + timedelta(days=i) for i in range(84)]
day_names = [d.strftime("%a") for d in dates]

# ---------- Configurable targets (editable) ----------
PROTEIN_TARGET_G = 240
CARB_TARGET_G    = 100
FAT_TARGET_G     = 60
NITRATE_MG_RANGE = "500-1000 mg nitrate (≈8-16 mmol)"
SODIUM_TARGET_G  = "4-6 g/day of salt (~1.6-2.4 g sodium), adjust to sweat/BP"

# ---------- Meal anchors (fast to assemble; low veggie chewing) ----------
# Macros are approximate to keep you in range; adjust portions in your tracker.
MEAL_ANCHORS = {
    # 1) High-protein bowls/shakes
    "Yogurt-Whey Bowl":  f"0% Greek yogurt 500 g + whey isolate 1 scoop + berries 100 g + PHGG 5 g  (~70P/25C/2F)",
    "Whey Shake":        f"Whey isolate 2 scoops + water (add creatine here)  (~50P/2C/0F)",
    "Casein/Cottage":    f"Casein shake 40 g protein OR low-fat cottage cheese ~400 g  (~40P/8C/2F)",
    # 2) Meat anchors
    "Beef+Egg Skillet":  f"Lean ground beef (cooked) 200 g + eggs 3 + peppers/onions 200 g  (~65P/5C/35F)",
    "Sheet-Pan Chicken": f"Chicken breast (cooked) 250 g + potatoes/rice 250 g cooked + peppers/onions 200 g  (~75P/40C/5F)",
    "Tuna Bowl":         f"Canned tuna 2 tins (drained) + 0% Greek yogurt 150 g + pickles/herbs  (~55P/5C/2F)",
}

# ---------- Utility: phase, days, etc. ----------
def phase_for_week(week_number: int) -> str:
    if week_number in (4, 8):
        return "DELOAD - reduce sets ~40% and loads ~10%, keep RPE ≤7"
    if week_number == 12:
        return "TEST / TAPER - reduce volume ~50%; re-measure strength/cardio"
    return "BUILD - progress load/reps if RPE allows"

def is_nitrate_day(weekday: int) -> bool:
    # Tue (1), Thu (3), Fri (4), Sat (5)
    return weekday in (1, 3, 4, 5)

def is_sauna_day(weekday: int) -> bool:
    # Tue, Thu, Sat default; Sun optional
    return weekday in (1, 3, 5, 6)

def is_heavy_training_day(weekday: int) -> bool:
    # Mon Lower Strength, Thu Lower Hypertrophy, Fri Upper+HIIT, Sat MetCon
    return weekday in (0, 3, 4, 5)

# ---------- Training ----------
def training_block_for_day(weekday: int, week_number: int) -> list:
    lines = []
    if weekday == 0:  # Mon - Lower Strength + wall-sits
        lines += [
            f"{CHECKBOX} Back Squat - 5x3 @ RPE 7-9 (leave 1-2 reps in reserve)",
            f"{CHECKBOX} Deadlift (conventional or trap) - 3x3 @ RPE 7-8",
            f"{CHECKBOX} Seated Leg Press - 3x8 @ RPE 8",
            f"{CHECKBOX} Seated Leg Curl - 3x8 @ RPE 8",
            f"{CHECKBOX} Farmer's Walk - 3x40-60 m heavy (full rest)",
            f"{CHECKBOX} ISOMETRIC: Wall-sit 4x2:00 (2:00 rest)"
        ]
    elif weekday == 1:  # Tue - Zone-2 + Handgrip + Sauna
        lines += [
            f"{CHECKBOX} Zone-2 cardio 40-60 min (elliptical or brisk walk; conversational pace)",
            f"{CHECKBOX} ISOMETRIC: Handgrip 4x2:00/hand @ ~30% MVC (1:00 rest)"
        ]
    elif weekday == 2:  # Wed - Upper Strength
        lines += [
            f"{CHECKBOX} Bench Press - 5x3 @ RPE 7-9",
            f"{CHECKBOX} Seated Row - 4x6-8 heavy",
            f"{CHECKBOX} Lat Pull-Down - 3x6-8 heavy",
            f"{CHECKBOX} Overhead DB Press - 3x5-6",
            f"{CHECKBOX} Barbell Curl - 3x8-10"
        ]
    elif weekday == 3:  # Thu - Lower Hypertrophy + Z2 + Sauna
        lines += [
            f"{CHECKBOX} Leg Press - 4x8-12 @ RPE 8 (different foot angle than Mon)",
            f"{CHECKBOX} Leg Extension - 3x12-15 @ RPE 8",
            f"{CHECKBOX} Seated Leg Curl - 3x12-15 @ RPE 8",
            f"{CHECKBOX} Back Extension - 3x10-12 @ RPE 7-8",
            f"{CHECKBOX} Walking Lunges - 2-3x20-30 steps",
            f"{CHECKBOX} Zone-2 cardio 20-30 min (easy)"
        ]
    elif weekday == 4:  # Fri - Upper Hypertrophy + HIIT
        lines += [
            f"{CHECKBOX} Incline Barbell Press - 4x6-10 @ RPE 8",
            f"{CHECKBOX} Seated Row - 3x8-12",
            f"{CHECKBOX} Lat Pull-Down - 3x8-12 (different grip from Wed)",
            f"{CHECKBOX} Shoulder DB Press - 3x8-10",
            f"{CHECKBOX} Lateral Raise - 3x12-15",
            f"{CHECKBOX} HIIT (elliptical): 4x4:00 @ 85-95% HRmax, 3:00 easy between"
        ]
    elif weekday == 5:  # Sat - MetCon + optional Sauna
        lines += [
            f"{CHECKBOX} Circuit 3-5 rounds (2-3 min rest):",
            "   • Row 500 m hard",
            "   • Kettlebell Swings 15-20",
            "   • Sled Push/Pull 20-30 m",
            "   • Farmer's Walk 40-60 m (moderate)"
        ]
    else:  # Sun - Off/Walk + optional Sauna
        lines += [
            f"{CHECKBOX} Long walk 60-90 min easy",
            f"{CHECKBOX} Mobility 10-15 min (hips/ankles/shoulders)"
        ]

    if week_number in (4, 8):
        lines.insert(0, f"{CHECKBOX} **DELOAD**: cut sets ~40% and load ~10%; keep RPE ≤7")
    if week_number == 12:
        if weekday == 0:
            lines.append(f"{CHECKBOX} (Week 12) Test heavy single/double on squat @ RPE 8-9")
        if weekday == 2:
            lines.append(f"{CHECKBOX} (Week 12) Test heavy single/double on bench @ RPE 8-9")
        if weekday in (4, 5):
            lines.append(f"{CHECKBOX} (Week 12) 2k row time trial (or repeat HIIT benchmark)")
    return lines

# ---------- Heat/Cold ----------
def sauna_cold_for_day(weekday: int) -> list:
    lines = []
    if is_sauna_day(weekday):
        lines += [
            f"{CHECKBOX} Sauna Round 1 - 12-20 min @ 80-90°C",
            f"{CHECKBOX} Cool rinse 1-2 min (room temp/cool)",
            f"{CHECKBOX} Sauna Round 2 - 12-20 min @ 80-90°C",
            f"{CHECKBOX} (Optional) Sauna Round 3 - 10-15 min",
        ]
        if weekday in (0, 2, 3, 4, 5):
            lines.append(f"{CHECKBOX} Avoid aggressive cold ≤6-8 h post-lift/HIIT (contrast on cardio/off days only)")
        else:
            lines.append(f"{CHECKBOX} Contrast OK today; keep cold bouts short (1-2 min)")
    else:
        if weekday in (0, 2, 4):
            lines.append(f"{CHECKBOX} If craving heat: brief sauna ≥6-8 h after lifting only")
        else:
            lines.append(f"{CHECKBOX} No sauna planned")
    return lines

# ---------- Supplements ----------
def supplements_for_day(weekday: int) -> list:
    nitrate_today = weekday in (1, 3, 4, 5)  # Tue/Thu/Fri/Sat
    pre_session_today = weekday != 6        # not on Sunday off-day

    lines = []
    lines += [
        "AM",
        f"  {CHECKBOX} Weigh-in (after bathroom)",
        f"  {CHECKBOX} BP (AM seated) - 3 readings, log average",
        f"  {CHECKBOX} Resting HR/HRV (wearable)",
        f"  {CHECKBOX} L-Citrulline 3 g",
        f"  {CHECKBOX} Omega-3 (EPA+DHA) 2-3 g (split allowed)",
        f"  {CHECKBOX} Vitamin D3 + K2 with first meal",
        f"  {CHECKBOX} Creatine Monohydrate 5 g (with first meal)",
        f"  {CHECKBOX} Hydrate 0.5-1.0 L (add electrolytes if needed)",
    ]
    if weekday in (1, 3):
        lines.append(f"  {CHECKBOX} (Optional) 16-18 h fast today (keep training moderate)")

    lines += ["Pre-session (time as needed)"]
    if pre_session_today:
        lines.append(f"  {CHECKBOX} L-Citrulline 3 g - 45-60 min pre")
    if nitrate_today:
        lines.append(f"  {CHECKBOX} Dietary nitrate: {NITRATE_MG_RANGE} - 2-3 h pre (no antiseptic mouthwash)")
        lines.append(f"  {CHECKBOX} (Optional) Quercetin 500 mg with pre-cardio meal")

    lines += [
        "Mid-day",
        f"  {CHECKBOX} Glycine 1 g + NAC 1 g (first half of daily GlyNAC)",
        f"  {CHECKBOX} (Using your current probiotic) 4-strain probiotic - keep timing consistent",
        f"  {CHECKBOX} (If using prebiotic) PHGG 5 g with food",
    ]
    lines += [
        "Evening",
        f"  {CHECKBOX} Glycine 2 g + NAC 2 g (second half of daily GlyNAC)",
        f"  {CHECKBOX} Taurine 1.5 g (powder or 1000 mg + 500 mg caps)",
        f"  {CHECKBOX} Magnesium 200-400 mg",
        f"  {CHECKBOX} CoQ10 100-200 mg (with fat)",
        f"  {CHECKBOX} Log macros; hit Protein ~{PROTEIN_TARGET_G} g / Carbs ~{CARB_TARGET_G} g / Fat ~{FAT_TARGET_G} g",
    ]
    return lines

# ---------- Hydration/Electrolytes ----------
def hydration_for_day(weekday: int) -> list:
    lines = [
        f"{CHECKBOX} Total fluids ≥ 30-40 mL/kg/day (more if sauna/HIIT)",
        f"{CHECKBOX} Salt target: {SODIUM_TARGET_G} (higher if heavy sweater; monitor BP)",
        f"{CHECKBOX} Add 1-2 electrolyte servings on sauna/HIIT days",
    ]
    return lines

# ---------- Meals & Macros ----------
def meals_for_day(weekday: int, week_number: int) -> list:
    heavy = is_heavy_training_day(weekday)
    lines = [f"{CHECKBOX} Distribute protein across 4 feedings (~0.4-0.6 g/kg each)"]

    # Default 4-meal template (≈240-250P / 80-110C / 45-65F)
    lines += [
        f"  {CHECKBOX} MEAL 1 - {MEAL_ANCHORS['Yogurt-Whey Bowl']}",
        f"  {CHECKBOX} MEAL 2 - {MEAL_ANCHORS['Beef+Egg Skillet']}",
        f"  {CHECKBOX} MEAL 3 - {MEAL_ANCHORS['Sheet-Pan Chicken']}",
        f"  {CHECKBOX} MEAL 4 - {MEAL_ANCHORS['Casein/Cottage']} (pre-sleep)",
    ]
    # Optional add-ons and swaps
    lines += [
        f"  {CHECKBOX} Swap/extra protein options (use as needed to hit target):",
        f"     • {MEAL_ANCHORS['Whey Shake']}",
        f"     • {MEAL_ANCHORS['Tuna Bowl']}",
    ]
    # Carb tuning
    if heavy:
        lines += [
            f"  {CHECKBOX} Carb boost (heavy day): add 25-50 g carbs (rice/potato/tortilla/fruit) around training",
        ]
    else:
        lines += [
            f"  {CHECKBOX} Keep carbs closer to ~100 g/day; bias them around activity",
        ]
    # Fat tuning
    lines += [
        f"  {CHECKBOX} Use olive oil (up to ~2 Tbsp/day total) to bring fats toward ~60 g if short",
    ]
    # Minimal-effort fiber plan
    lines += [
        f"  {CHECKBOX} Fiber (no salad required): PHGG 5-10 g/day + berries 100-200 g + chia/flax 1 Tbsp if needed",
    ]
    # Notes for deload/test weeks
    if week_number in (4, 8):
        lines += [f"  {CHECKBOX} Deload week: keep protein high; carbs can be at the low end unless performance suffers"]
    if week_number == 12:
        lines += [f"  {CHECKBOX} Test/Taper: front-load carbs 1-2 meals pre-test; avoid new foods"]
    return lines

# ---------- Grocery (weekly) ----------
def grocery_for_week(week_number: int) -> list:
    # Quantities target 7 days at ~240 g protein/day; scale to appetite/body size
    lines = [
        "PROTEIN",
        f"  {CHECKBOX} Chicken breast 2.5-3.0 kg (raw)",
        f"  {CHECKBOX} Lean ground beef 90-95% 1.8-2.2 kg (raw)",
        f"  {CHECKBOX} Eggs 2-3 dozen",
        f"  {CHECKBOX} 0% Greek yogurt 3x1 kg tubs",
        f"  {CHECKBOX} Cottage cheese (low-fat) 2x500 g OR casein powder",
        f"  {CHECKBOX} Tuna (canned) 6-10 tins",
        f"  {CHECKBOX} Whey isolate (enough for ~1-2 scoops/day)",
        "",
        "CARBS (simple, quick)",
        f"  {CHECKBOX} Potatoes 3-4 kg and/or microwave rice pouches (8-12)",
        f"  {CHECKBOX} Rice cakes or low-fat tortillas (optional, for carb boosts)",
        f"  {CHECKBOX} Berries (frozen) 1-2 kg",
        "",
        "FATS & FLAVOR",
        f"  {CHECKBOX} Extra-virgin olive oil (1 bottle)",
        f"  {CHECKBOX} Frozen peppers & onions 2-3 kg",
        f"  {CHECKBOX} Garlic (jarred minced) + spice kit (salt/pepper/paprika/cumin/chili)",
        f"  {CHECKBOX} Pickles/hot sauce/mustard (low-cal flavor)",
        "",
        "SUPPLEMENTS / EXTRAS",
        f"  {CHECKBOX} Creatine monohydrate (5 g/day)",
        f"  {CHECKBOX} Omega-3 fish oil (EPA+DHA 2-3 g/day)",
        f"  {CHECKBOX} Vitamin D3 + K2",
        f"  {CHECKBOX} Taurine powder OR 1000 mg + 500 mg caps (1.5 g/day)",
        f"  {CHECKBOX} Glycine + NAC (per your GlyNAC plan)",
        f"  {CHECKBOX} Magnesium",
        f"  {CHECKBOX} CoQ10",
        f"  {CHECKBOX} PHGG (prebiotic) if using",
        f"  {CHECKBOX} Dietary nitrate shots or concentrate (for Tue/Thu/Fri/Sat)",
        f"  {CHECKBOX} Electrolyte mix and/or salt",
    ]
    if week_number in (1, 5, 9):
        lines += ["", "RESTOCK (every ~4 weeks): freezer bags/meal prep containers/parchment paper"]
    return lines

# ---------- Batch cooking (Sunday or any prep day) ----------
def batch_cook_steps() -> list:
    return [
        f"{CHECKBOX} Defrost meats if frozen (night before)",
        f"{CHECKBOX} Preheat oven 425°F/220°C; line sheet pans with parchment",
        f"{CHECKBOX} Chicken: cube, toss with 1-2 Tbsp olive oil, salt, paprika, garlic; roast ~18-22 min to 74°C/165°F",
        f"{CHECKBOX} Potatoes: cube, toss with spray oil/salt/paprika; roast ~25-35 min (flip once)",
        f"{CHECKBOX} Ground beef: brown 2 kg with frozen peppers/onions + garlic + salt/chili; drain if needed",
        f"{CHECKBOX} Rice: cook big batch OR prep microwave pouches",
        f"{CHECKBOX} Portion: make 7-10 protein boxes (200-300 g cooked each) + carb trays",
        f"{CHECKBOX} Label weights/macros on lids; cool fast then refrigerate (≤4 °C); freeze extras",
        f"{CHECKBOX} Food safety: fridge 3-4 days for cooked meats; reheat to steaming",
    ]

# ---------- KPIs ----------
def kpis_for_day(weekday: int, week_number: int) -> list:
    lines = [
        f"{CHECKBOX} Steps ≥ 8-10k",
        f"{CHECKBOX} Sleep ≥ 7 h (log)",
        f"{CHECKBOX} Notes (energy, soreness)",
    ]
    if weekday == 6:  # Sunday
        lines.insert(0, f"{CHECKBOX} Waist (at navel), AM fasted")
        lines += [
            f"{CHECKBOX} Plan grocery run & batch cook for the week",
            f"{CHECKBOX} Review last week's training loads; set top sets and back-off targets",
        ]
        if week_number in (1, 5, 9, 12):
            lines.append(f"{CHECKBOX} Progress photos (front/side/back; same lighting)")
    return lines

# ---------- Day plan composer ----------
def plan(date: Date, week_day: int, week_number: int) -> str:
    buf = io.StringIO()
    weekday = date.weekday()  # 0=Mon..6=Sun
    header = f"{date.strftime('%Y-%m-%d')} (Day {week_day}) Week {week_number} - {date.strftime('%a')}"
    print(header, file=buf)
    print("-" * len(header), file=buf)
    print(f"Phase: {phase_for_week(week_number)}", file=buf)

    # Weekly Shopping & Prep (print on Sundays)
    if weekday == 6:
        print("\nSHOP / STOCK (WEEKLY)", file=buf)
        for line in grocery_for_week(week_number):
            print(line, file=buf)
        print("\nBATCH COOK (90 minutes, hands-off)", file=buf)
        for line in batch_cook_steps():
            print(line, file=buf)

    print("\nTRAINING", file=buf)
    for line in training_block_for_day(weekday, week_number):
        print(line, file=buf)

    print("\nSAUNA / COLD", file=buf)
    for line in sauna_cold_for_day(weekday):
        print(line, file=buf)

    print("\nSUPPLEMENTS", file=buf)
    for line in supplements_for_day(weekday):
        print(line, file=buf)

    print("\nHYDRATION / ELECTROLYTES", file=buf)
    for line in hydration_for_day(weekday):
        print(line, file=buf)

    print("\nMEALS & MACROS", file=buf)
    for line in meals_for_day(weekday, week_number):
        print(line, file=buf)

    print("\nKPIs / LOGGING", file=buf)
    for line in kpis_for_day(weekday, week_number):
        print(line, file=buf)

    return buf.getvalue().rstrip()

# ---------- Print (first day by default) ----------
for i, date in enumerate(dates):
    week_number = (i // 7) + 1
    week_day = (i % 7) + 1

    # Create a directory structure: Week yyyy-mm-dd (the first day of the week starting on monday)
    prev_monday = date - timedelta(days=week_day - 1)
    dir_name = f"Week {prev_monday.strftime('%Y-%m-%d')}"
    print(f"Creating directory: {dir_name}")
    os.makedirs(dir_name, exist_ok=True)

    weekday_name = date.strftime('%A')

    with open(os.path.join(dir_name, f"BP {weekday_name} {date.strftime('%Y-%m-%d')}.md"), "wt+", encoding="utf-8") as f:
        f.write(plan(date, week_day, week_number))
