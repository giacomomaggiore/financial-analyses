# Model Portfolio Analytics

Independent research by [Giacomo Maggiore](https://giacomomaggiore.com). For personal interest only; not financial advice.

| Project | Start here |
| --- | --- |
| 01 — Model portfolio backtest | [Project guide](01_MODEL_PORTFOLIO_BACKTEST/01_readme.md) |
| 02 — Model portfolio factor regression | [Project guide](02_MODEL_PORTFOLIO_FACTOR_REGRESSION/02_readme.md) |
| 03 — Global 90/60 and managed futures | [Project guide](03_PARETO_SUPERIORITY_90_60/03_readme.md) |
| 04 — Economics after AI | [Project guide](04_ECONOMICS_POST_AI/04_readme.md) |
| 05 — Diversified futures trend following | [Project guide](05_TREND_FOLLOWING_FUTURES/05_readme.md) |
| 06 — Comparing trend signals | [Project guide](06_TREND_MODELS/06_readme.md) |

Each project owns its `NN_main.ipynb` (if it has one), `NN_readme.md`, `OUTPUT/`, and supporting `NOTES/`, using the project folder's number. Read the project guide before running or changing the analysis. See [CLAUDE.md](CLAUDE.md) for research, logging, and agent rules.

## Shared setup

Use one Python environment for all notebooks. Install the [analysis dependencies](requirements.txt) into it and select its Python kernel in VS Code or Jupyter. If prompted, install `ipykernel` in that same environment. Launch kernels from the repository root or the notebook's project folder. No project needs another notebook to run first.

Local market data stays in `data/` (Git-ignored); reusable code stays in [helpers/](helpers/). Recover missing data using the owning project's instructions and review provenance before replacing snapshots. Store research papers and citations in [SOURCE/](SOURCE/README.md), not in `data/`.

From the repository root, run `python -m unittest discover -s tests` to check Python helpers and notebook logic.
