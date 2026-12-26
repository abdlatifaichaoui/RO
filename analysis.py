"""python analysis.py path/to/data.zip
Writes data_report.md (task 1.1) and sensitivity.csv (task 1.2)."""
import csv, sys
from pathlib import Path
import numpy as np
import pems, greedy
from generator import TrafficRule, generate, SIZES, LOADS
from evaluator import Evaluator

NAMES = ["flow", "occupancy", "speed"]
FACTORS = [0.5, 0.8, 1.0, 1.2, 1.5]

class Scaled(TrafficRule):
    """Same rule with one task parameter multiplied by a factor."""
    def __init__(self, x, field, factor):
        super().__init__(x); self.field, self.factor = field, factor
    def task(self, t, j, rng):
        task = super().task(t, j, rng)
        setattr(task, self.field, getattr(task, self.field) * self.factor)
        return task

def explore(x, rep):
    T, S, F = x.shape
    out = [f"## {rep['dataset']}",
           f"- {T} time steps (5 min each, about {T/288:.0f} days), {S} sensors, {F} feature(s)",
           f"- Invalid values repaired (NaN or out of range): {rep['bad_values_fixed']}",
           f"- Zero-flow readings: {rep['zero_flow_pct']}% (never used as tasks)",
           "", "| Feature | Min | Median | 95th pct | Max |", "|---|---|---|---|---|"]
    for k in range(F):
        v = x[:, :, k]
        out.append(f"| {NAMES[k]} | {v.min():.3g} | {np.median(v):.3g} | "
                   f"{np.percentile(v, 95):.3g} | {v.max():.3g} |")
    day = x[: T // 288 * 288, :, 0].reshape(-1, 288, S).mean(axis=(0, 2))
    out += ["", f"Average flow per step, by position in the day: lowest {day.min():.0f} "
            f"(step {day.argmin()}), highest {day.max():.0f} (step {day.argmax()}).", ""]
    return "\n".join(out)

def sensitivity(x, ds):
    for field in ["w", "s", "m", "D"]:
        for factor in FACTORS:
            rule = Scaled(x, field, factor)
            for size in SIZES:
                for load in LOADS:
                    ok, lat, energy, stuck = 0, [], [], 0
                    for seed in range(10):
                        try:
                            ev = Evaluator(generate(rule, ds, size, load, seed))
                        except ValueError:      # a task has no feasible node
                            stuck += 1; continue
                        p = greedy.solve(ev)
                        if p is not None:
                            r = ev.evaluate(p)
                            ok += r["feasible"]; lat.append(r["latency_avg"])
                            energy.append(r["energy"] / len(p))
                    yield dict(dataset=ds, param=field, factor=factor, size=size, load=load,
                               greedy_ok=ok, no_node=stuck,
                               latency_avg=round(float(np.mean(lat)), 3) if lat else "",
                               energy_per_task=round(float(np.mean(energy)), 2) if energy else "")

def main(source):
    report, rows = ["# Data exploration", ""], []
    for ds in ["PEMS03", "PEMS04", "PEMS07", "PEMS08"]:
        try:
            x, rep = pems.load(source, ds)
        except FileNotFoundError as e:
            print("SKIPPED:", e); continue
        report.append(explore(x, rep))
        rows += sensitivity(x, ds)
        print("done", ds)
    if not rows:
        sys.exit("no dataset found")
    Path("data_report.md").write_text("\n".join(report), encoding="utf-8")
    with open("sensitivity.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    print("\nGreedy feasible / total, over all sizes and loads")
    print("param " + "".join(f"{'x'+str(k):>8}" for k in FACTORS))
    for field in ["w", "s", "m", "D"]:
        cells = []
        for k in FACTORS:
            sel = [r for r in rows if r["param"] == field and r["factor"] == k]
            cells.append(f"{sum(r['greedy_ok'] for r in sel)}/{10*len(sel)}")
        print(f"{field:6}" + "".join(f"{c:>8}" for c in cells))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
