"""python run.py path/to/data.zip   (or the unzipped folder)"""
import sys
from pathlib import Path
import pems, greedy
from generator import TrafficRule, generate, SIZES, LOADS
from evaluator import Evaluator

def main(source):
    out = Path("instances"); out.mkdir(exist_ok=True)
    for ds in ["PEMS03", "PEMS04", "PEMS07", "PEMS08"]:
        try:
            x, report = pems.load(source, ds)
        except FileNotFoundError as e:
            print("SKIPPED:", e); continue
        print(report)
        rule = TrafficRule(x)
        for size in SIZES:
            for load in LOADS:
                solved = 0
                for seed in range(10):
                    inst = generate(rule, ds, size, load, seed)
                    inst.save(out / f"{inst.name}.json")
                    ev = Evaluator(inst)
                    p = greedy.solve(ev)
                    solved += p is not None and ev.evaluate(p)["feasible"]
                print(f"  {size:6} {load:6}: 10 saved, Greedy feasible {solved}/10")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
