import numpy as np, pytest
import pems, greedy
from generator import TrafficRule, generate, SIZES
from evaluator import Evaluator
from model import Instance

@pytest.fixture
def folder(tmp_path):
    x = np.random.default_rng(0).random((2000, 50, 3)) * [500, .5, 70]
    x[5, 3, 0] = np.nan; x[9, 2, 1] = -1
    np.savez(tmp_path / "PEMS08.npz", data=x)
    return tmp_path

def test_clean(folder):
    x, rep = pems.load(folder, "PEMS08")
    assert rep["bad_values_fixed"] == 2 and np.isfinite(x).all() and x.min() >= 0

@pytest.mark.parametrize("size", SIZES)
def test_instances(folder, tmp_path, size):
    rule = TrafficRule(pems.load(folder, "PEMS08")[0])
    a = generate(rule, "PEMS08", size, "high", 3)
    assert a == generate(rule, "PEMS08", size, "high", 3)      # reproducible
    assert len(a.tasks) == SIZES[size][0]
    ev = Evaluator(a)
    assert not ev.tasks_without_node()
    a.save(tmp_path / "i.json")
    assert Instance.load_file(tmp_path / "i.json") == a
    p = greedy.solve(ev)
    assert p is None or ev.evaluate(p)["feasible"]

def test_flow_only(tmp_path):
    np.savez(tmp_path / "PEMS03.npz", data=np.random.default_rng(1).random((2000, 40, 1)) * 500)
    rule = TrafficRule(pems.load(tmp_path, "PEMS03")[0])
    assert len(generate(rule, "PEMS03", "medium", "normal", 0).tasks) == 150

def test_units(folder):
    inst = generate(TrafficRule(pems.load(folder, "PEMS08")[0]), "x", "small", "low", 0)
    ev, t, n = Evaluator(inst), inst.tasks[0], inst.nodes[0]
    assert ev.L[0, 0] == pytest.approx(t.s/n.bw + n.lat + t.w/n.cap)
