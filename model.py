"""Shared data format. Every member imports this; nobody redefines it."""
import json
from dataclasses import dataclass, asdict
from pathlib import Path

@dataclass
class Task:
    id: str; w: float; s: float; m: float; D: float   # MI, MB, MB, s

@dataclass
class Node:
    id: str; type: str; cap: float; mem: float; bw: float
    lat: float; P: float; c: float   # MIPS, MB, MB/s, s, W, cost/MI

@dataclass
class Instance:
    name: str; seed: int; load: str; dt: float; e_tx: float   # dt in s, e_tx in J/MB
    tasks: list; nodes: list

    def save(self, path):
        Path(path).write_text(json.dumps(asdict(self), indent=1))

    @classmethod
    def load_file(cls, path):
        d = json.loads(Path(path).read_text())
        d["tasks"] = [Task(**t) for t in d["tasks"]]
        d["nodes"] = [Node(**n) for n in d["nodes"]]
        return cls(**d)
