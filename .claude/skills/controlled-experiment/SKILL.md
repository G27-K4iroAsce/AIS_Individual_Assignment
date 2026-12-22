---
name: controlled-experiment
description: Plan, code and run the experiments for the AI and Society assignment so that one factor varies, nothing leaks, and anyone can reproduce the numbers. Use whenever the user wants to design the methodology, set up the Python project, load datasets, write or change experiment code, choose metrics or statistics, or run and analyse results for this project.
---

# Controlled experiment

Experiments are worth 7 points, and the reflections worth another 7 depend on being able to say what caused a result. Both come down to changing one thing at a time.

Read `docs/proposal.md`, including the instructor's comments, before planning.

## 1. Plan before coding

Write `docs/experiment-plan.md` and agree it with the user:

- The question and the hypothesis, plus the result that would contradict it
- The one factor that varies, and its levels
- Everything held fixed: splits, seeds, models, preprocessing, masks
- Datasets, with rows, target, sensitive attribute and the size of the smallest group
- One primary metric, then the secondary ones
- The reference condition (nothing done), and a control where no effect should appear
- The number of runs and the estimated time

Choosing the primary metric now prevents picking whichever one looks best later.

## 2. Pilot first

Run one dataset, one model and two seeds from raw data to a finished figure before building anything wider. It exposes bad data, slow fits and bugs while there is still time to change the plan. Show the user the pilot figure before launching the full run.

## 3. Avoid the errors that invalidate results

- **Split before anything else.** Imputers, scalers, encoders and resamplers are fitted on training data only. Put them in a `Pipeline` (the imbalanced-learn one when resampling) so this happens by construction.
- **Pair the conditions.** Every condition sees the same splits, masks and seeds. Differences are then computed within a pair, which removes most of the noise.
- **State what happens to the sensitive attribute:** used as a feature, dropped, or kept only for evaluation.
- **Watch small groups.** Fairness gaps on a few dozen people are mostly noise. Report group sizes and bootstrap intervals.
- **Keep real and injected effects in separate analyses.**
- **Avoid circular tests.** If you injected it, detecting it is not a finding. The finding is what it does to something else.
- **Do not tune on the test set,** including the decision threshold.

## 4. Use statistics that fit

Seeds and folds on one dataset are not independent samples, so testing across them as if they were overstates certainty. Average within each dataset, then compare across datasets. With few datasets, show every dataset's effect with an interval rather than leaning on a p-value. Give effect sizes, and correct for multiple comparisons when there are many.

A null result is a result. Report it, and say how large an effect the study could have detected.

## 5. Make it reproducible

```
src/            code, with one entry point that runs everything
data/           raw data, or a download script with checksums
results/        one tidy CSV, one row per run
figures/        generated from results/ only
README.md       setup, the single command to run, expected duration
pyproject.toml  dependencies, locked with uv
```

- Use a project environment (`uv init`, `uv add`, `uv run`), never the global Python. Fairness, imputation and complexity libraries often lag behind new NumPy versions, so let uv resolve them and commit the lock file.
- Each row of results records dataset, condition, level, model, seed, group sizes and metrics. Save rows as they finish, so a crash costs little.
- Fix every seed and pass it explicitly.
- Generate figures and tables with code. Read the `dataviz` skill before making charts.
- Add each dataset, library and piece of borrowed code to `docs/sources.md` when it enters the project.

Before the full run, and again once results are in, use the `experiment-auditor` agent. It reads the code without having written it, which is when leaks get noticed.
