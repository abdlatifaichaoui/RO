"""Traffic -> tasks -> instances. Infrastructure values are SIMULATED."""
import numpy as np
from model import Task, Node, Instance
from evaluator import Evaluator

SIZES = {"small": (20, 4), "medium": (150, 10), "large": (750, 20)}  # tasks, fog nodes
LOADS = {"low": 90.0, "normal": 60.0, "high": 30.0}                  # window dt (s)

def make_nodes(n_fog, rng):
    u = lambda a, b: round(float(rng.uniform(a, b)), 6)
    fogs = [Node(f"F{i+1}", "fog", u(2000, 6000), u(4096, 16384), u(50, 200),
                 u(.002, .02), u(20, 80), u(1e-5, 2e-5)) for i in range(n_fog)]
    cloud = Node("Cloud", "cloud", 50000, 1_000_000, u(10, 20), u(.1, .3), 200, 3e-5)
    return fogs + [cloud]

class TrafficRule:
    """r = flow / sensor's 95th percentile, clipped to [0,1].
    Urgent if the sensor is above its own 90th percentile of occupancy
    (flow when the dataset has no occupancy)."""
    def __init__(self, x):
        self.x = x
        self.sig = 1 if x.shape[2] > 1 else 0
        self.p95 = np.maximum(np.percentile(x[:, :, 0], 95, axis=0), 1)
        self.p90 = np.percentile(x[:, :, self.sig], 90, axis=0)

    def task(self, t, j, rng):
        r = float(min(self.x[t, j, 0] / self.p95[j], 1))
        urgent = self.x[t, j, self.sig] > self.p90[j]
        D = rng.uniform(1.5, 3) if urgent else rng.uniform(10, 30)
        return Task(f"s{j}_t{t}", round(500 + 4500*r, 2), round(1 + 9*r, 3),
                    round(128 + 896*r, 1), round(float(D), 3))

def generate(rule, dataset, size, load, seed):
    rng = np.random.default_rng(seed)
    n, n_fog = SIZES[size]
    T, S = rule.x.shape[:2]
    t = int(rng.integers(0, T - n))     # start of the time window
    tasks = []
    while len(tasks) < n:               # more tasks than sensors: next time step
        for j in rng.permutation(S):
            if rule.x[t, j, 0] > 0 and len(tasks) < n:
                tasks.append(rule.task(t, int(j), rng))
        t = (t + 1) % T
    inst = Instance(f"{dataset}_{size}_{load}_{seed:02d}", seed, load, LOADS[load],
                    0.5, tasks, make_nodes(n_fog, rng))
    stuck = Evaluator(inst).tasks_without_node()
    if stuck:
        raise ValueError(f"{inst.name}: no feasible node for {stuck[:5]}")
    return inst
