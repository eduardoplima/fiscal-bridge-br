"""Experiment: which classification errors does each comparison of SIAI with the DCA detect, and from which size?

Usage: python3 scripts/detection_experiment.py [YEAR]   (default 2024; about 30 seconds)
Reads data/interim/pilotYEAR_element.csv (compare_siai_siconfi.py), net commitments. Writes docs/detection-YEAR.md,
with results for the whole state only: no municipality is named or counted alone.

Design. A control compares the two reports line by line (one total, groups, or elements within groups). Its statistic is
the largest absolute difference in a line, divided by the total of the DCA, so that all controls share one scale.
- Base: municipalities without the known error (personnel elements sent in group 3). Their natural differences stay in.
- Alarm: statistic above the quantile of the base that gives the chosen rate of false alarms.
- Inserted errors move or remove SIZE x total in a copy of the SIAI figures, from one element drawn in proportion to its
  amount among those large enough. In "same error in both", the DCA receives the same change.
- Detection: share of alarms over municipalities and draws. Only alarms are counted, not whether the line is the right one.
The inserted errors are simulated. A "false alarm" is an alarm with no inserted error: the natural difference behind it may
be a real error that nobody has checked. The base has no known error; it is not proven to be free of error.
"""
import csv
import random
import sys
from collections import defaultdict
from pathlib import Path

from compare_siai_siconfi import GROUPS, PERSONNEL

ROOT = Path(__file__).resolve().parent.parent
SEED, DRAWS, BOOTSTRAP = 2024, 20, 400
SIZES = [0.005, 0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.15, 0.20, 0.25, 0.30]
KNOWN = 0.05  # share of the total in personnel elements of group 3 from which a municipality has the known error
CONTROLS = {"totals": lambda line: "", "groups": lambda line: line[0], "elements": lambda line: line}


def statistic(siai, dca, level):
    """Largest absolute difference in a line of the control, over the total of the DCA."""
    diff = defaultdict(float)
    for sign, table in ((1, siai), (-1, dca)):
        for line, v in table.items():
            diff[CONTROLS[level](line)] += sign * v
    return max(abs(v) for v in diff.values()) / sum(dca.values())


def omit(siai, dca, amount, rng):
    """Expenditure missing from the SIAI."""
    line = pick(siai, amount, rng)
    return line and (add(siai, line, -amount), dca)


def swap_group(siai, dca, amount, rng):
    """Personnel sent in group 3 with the same element, as in the real case."""
    line = pick({k: v for k, v in siai.items() if k[0] == "1"}, amount, rng)
    return line and (add(add(siai, line, -amount), ("3", line[1]), amount), dca)


def swap_element(siai, dca, amount, rng):
    """Expenditure of group 3 sent in another element of group 3 that the municipality uses."""
    group = {k: v for k, v in siai.items() if k[0] == "3" and v > 0}
    line = pick(group, amount, rng)
    others = sorted(set(group) - {line})
    return line and others and (add(add(siai, line, -amount), rng.choice(others), amount), dca)


def swap_in_both(siai, dca, amount, rng):
    """The group swap, with the same change in the DCA."""
    line = pick({k: min(v, dca.get(k, 0)) for k, v in siai.items() if k[0] == "1"}, amount, rng)
    move = lambda t: add(add(t, line, -amount), ("3", line[1]), amount)
    return line and (move(siai), move(dca))


ERRORS = {"omitted expenditure": omit, "wrong group": swap_group, "wrong element, right group": swap_element,
          "wrong group in both reports": swap_in_both}


def add(table, line, amount):
    return {**table, line: table.get(line, 0) + amount}


def pick(table, amount, rng):
    """A line with at least the amount, drawn in proportion to its value; None if there is none."""
    lines = sorted(k for k, v in table.items() if v >= amount)
    return rng.choices(lines, [table[k] for k in lines])[0] if lines else None


def threshold(values, false_alarms):
    """Smallest observed value that leaves at most the given share of the values above it."""
    ordered = sorted(values)
    return ordered[len(ordered) - 1 - int(false_alarms * len(ordered))]


def smallest_detected(rates, target=0.8):
    """Size from which the rate stays at or above the target (linear between sizes); None if it never does.

    Larger sizes that do not fit in the municipalities (None) are left out."""
    rates = rates[:next((i for i, r in enumerate(rates) if r is None), len(rates))]
    if not rates or rates[-1] < target:
        return None
    i = len(rates) - 1
    while i and rates[i - 1] >= target:
        i -= 1
    if i == 0:
        return SIZES[i]
    return SIZES[i - 1] + (SIZES[i] - SIZES[i - 1]) * (target - rates[i - 1]) / (rates[i] - rates[i - 1])


def read(path):
    """{city: (siai, dca)}, each {(group, element): net commitments}, and the cities with the known error."""
    data = defaultdict(lambda: (defaultdict(float), defaultdict(float)))
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["stage"] == "committed":
            for table, column in zip(data[r["city"]], ("siai", "dca")):
                table[r["group"], r["element"]] += float(r[column])
    known = {c for c, (siai, _) in data.items() if (total := sum(siai.values())) > 0
             and sum(v for (g, e), v in siai.items() if g == "3" and e in PERSONNEL) / total > KNOWN}
    return {c: (dict(s), dict(d)) for c, (s, d) in data.items()}, known


def simulate(data, rng):
    """{(error, size): {city: [{control: statistic} per draw]}}; cities where the error does not fit are left out."""
    out = {}
    for name, error in ERRORS.items():
        for size in SIZES:
            cell = out[name, size] = {}
            for city, (siai, dca) in data.items():
                runs = [error(siai, dca, size * sum(dca.values()), rng) for _ in range(DRAWS)]
                if all(runs):
                    cell[city] = [{c: statistic(*run, c) for c in CONTROLS} for run in runs]
    return out


def detection(cell, cities, control, limit):
    """Share of alarms; None if the error fits in fewer than half of the cities."""
    runs = [sum(s[control] > limit for s in cell[c]) / DRAWS for c in cities if c in cell]
    return sum(runs) / len(runs) if len(runs) >= len(cities) / 2 else None


def curves(natural, simulated, cities, false_alarms):
    """{(error, control): [rate per size]} with the alarm calibrated on the same cities."""
    limits = {c: threshold([natural[x][c] for x in cities], false_alarms) for c in CONTROLS}
    return limits, {(e, c): [detection(simulated[e, s], cities, c, limits[c]) for s in SIZES]
                    for e in ERRORS for c in CONTROLS}


def percent(x, digits=0):
    return "-" if x is None else f"{x:.{digits}%}"


def main(year):
    data, known = read(ROOT / "data" / "interim" / f"pilot{year}_element.csv")
    no_siai = {c for c, (s, _) in data.items() if sum(s.values()) <= 0}
    base = {c: v for c, v in data.items() if c not in known | no_siai}
    natural = {c: {k: statistic(*v, k) for k in CONTROLS} for c, v in data.items()}
    rng, cities = random.Random(SEED), sorted(base)
    simulated = simulate(base, rng)
    boot = [rng.choices(cities, k=len(cities)) for _ in range(BOOTSTRAP)]
    out = [f"# Which errors does each comparison detect? {year}", "",
           "Generated by `scripts/detection_experiment.py`, which describes the design. **The inserted errors are simulated.**",
           "Sizes are shares of the total expenditure of the municipality (net commitments). A dash means that the error does",
           "not fit in at least half of the municipalities.", "",
           f"Municipalities with both reports: {len(data) - len(no_siai)}; with the known error: {len(known)}; base: {len(base)}. "
           f"Draws per municipality and size: {DRAWS}.", "", "## Natural differences and alarm", "",
           "Alarm limit by rate of false alarms accepted in the base.", "",
           "| Control | Median difference | 20% false alarms | 10% | 5% |", "|---|---|---|---|---|"]
    for c in CONTROLS:
        values = [natural[x][c] for x in cities]
        out.append(f"| {c} | {percent(threshold(values, .5), 1)} | " +
                   " | ".join(percent(threshold(values, a), 1) for a in (.2, .1, .05)) + " |")
    out += ["", "## Smallest error detected in 80% of the cases", "",
            f"In brackets, 95% bootstrap interval over municipalities ({BOOTSTRAP} resamples), with 10% false alarms.",
            f"*Not detected*: below 80% at every size that fits, up to {SIZES[-1]:.0%}.", "",
            "| Error | Control | 20% false alarms | 10% | 5% |", "|---|---|---|---|---|"]
    by_rate = {a: curves(natural, simulated, cities, a)[1] for a in (.2, .1, .05)}
    resampled = [curves(natural, simulated, b, .1)[1] for b in boot]
    show = lambda x: "not detected" if x is None else percent(x, 1)
    for e in ERRORS:
        for c in CONTROLS:
            sizes = sorted((smallest_detected(r[e, c]) or 9) for r in resampled)
            low, high = (sizes[int(q * BOOTSTRAP)] for q in (.025, .975))
            points = [show(smallest_detected(by_rate[a][e, c])) for a in (.2, .1, .05)]
            if low < 9:
                points[1] += f" [{percent(low, 1)}, {'not detected' if high == 9 else percent(high, 1)}]"
            out.append(f"| {e} | {c} | " + " | ".join(points) + " |")
    out += ["", "## Detection by size, 10% false alarms", "",
            "| Error | Control | " + " | ".join(percent(s, 1) for s in SIZES) + " |", "|---|---|" + "---|" * len(SIZES)]
    for (e, c), rates in by_rate[.1].items():
        out.append(f"| {e} | {c} | " + " | ".join(percent(r) for r in rates) + " |")
    out += ["", "## Fixed tolerance", "",
            "An auditor may fix the tolerance instead of the rate of alarms. Alarms in the base, and smallest error detected in 80%.", "",
            "| Control | Tolerance | Alarms in the base | Omitted | Wrong group | Wrong element |", "|---|---|---|---|---|---|"]
    for c in CONTROLS:
        for limit in (.01, .02, .05):
            found = [smallest_detected([detection(simulated[e, s], cities, c, limit) for s in SIZES])
                     for e in list(ERRORS)[:3]]
            out.append(f"| {c} | {limit:.0%} | {percent(sum(natural[x][c] > limit for x in cities) / len(cities))} | " +
                       " | ".join(map(show, found)) + " |")
    limits = {a: curves(natural, simulated, cities, a)[0] for a in (.2, .1, .05)}
    out += ["", "## The real case", "",
            f"Alarms in the {len(known)} municipalities with personnel elements in group 3, not used to set the limits.", "",
            "| Control | 20% false alarms | 10% | 5% |", "|---|---|---|---|"]
    for c in CONTROLS:
        out.append(f"| {c} | " + " | ".join(f"{sum(natural[x][c] > limits[a][c] for x in known)}" for a in (.2, .1, .05)) + " |")
    text = "\n".join(out) + "\n"
    (ROOT / "docs" / f"detection-{year}.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2024)
