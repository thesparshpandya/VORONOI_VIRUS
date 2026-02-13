# The Voronoi Virus (Prototype)

Turn-based 2D competitive strategy prototype implementing a brute-force Voronoi tessellation and a greedy sampling AI.

Features
- 800x600 window
- Human places a seed by clicking; AI immediately places a counter-seed
- Brute-force per-pixel Voronoi recompute each placement
- Greedy AI sampling 50–100 candidates and estimating area gain
- Linear O(N) area counting via numpy for scoring

Requirements
- Python 3.8+
- See `requirements.txt` (pygame, numpy)

Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r voronoi_virus/requirements.txt
```

Run
```bash
python -m voronoi_virus.main
```

Project layout
```
voronoi_virus/
├── main.py
├── config.py
├── core/
├── entities/
├── systems/
├── rendering/
├── utils/
└── assets/
```

Notes
- This is a prototype focusing on correctness and modularity. The brute-force tessellation is intentionally simple to make a direct comparison baseline for future Fortune's algorithm or GPU shader implementations.
