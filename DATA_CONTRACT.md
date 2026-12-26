# Rules everyone follows
| Object | Fields (unit) |
|---|---|
| Task | id, w (MI), s (MB), m (MB), D (s) |
| Node | id, type, cap (MIPS), mem (MB), bw (MB/s), lat (s), P (W), c (cost/MI) |
| Instance | name, seed, load, dt (s), e_tx (J/MB), tasks, nodes |

- Solver: `solve(ev, seed, time_limit)` returns a node index per task, or None.
- Scores come only from `Evaluator.evaluate()`.
- The Cloud is the last node.
- Instance files: `instances/<dataset>_<size>_<load>_<seed>.json`, read with `Instance.load_file`.
- PEMS gives traffic only. The task rule and all node values are simulated assumptions.

## Run
    pip install numpy pytest
    python -m pytest -q
    python run.py path/to/data.zip
