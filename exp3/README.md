# Experiment 3

Participants solved the 27 problems of Experiment 1 under a time limit for each intervention of 4, 8 or 60 seconds, assigned between participants.

| Time limit | `delay` | Participants in the files |
|---|---|---|
| 4 s | 4000 | 96 |
| 8 s | 8000 | 98 |
| 60 s | 60000 | 99 |

The paper reports 295 recruited (98, 98, 99), with four excluded from analysis because they ran out of time. These files hold 293 participants, and the exclusion described in the paper is not applied in them.

In the original project this experiment was called "exp5".

## `data/`

| File | Rows | Contents |
|---|---|---|
| `trials.csv` | 7,906 | One row per intervention |
| `problems.csv` | 7,911 | One row per participant per problem: final graph choice and confidence |
| `participants.csv` | 293 | One row per participant: condition (`condition`, the time limit in ms), mean accuracy, interventions per problem, median/mean/minimum response time, confidence |
| `questionnaire.csv` | 294 | Post-task questionnaire: age, bonus earned, gender, education, major, ratings, and free-text answers about strategy |

Columns of `trials.csv` and `problems.csv` are as described in [`exp1/README.md`](../exp1/README.md), without the model-derived columns. `delay` is the time limit in ms.

`questionnaire.csv` has no participant column and one more row than there are participants in the other files. Its first column is a row number; how its rows correspond to `subjectno` was not verified for this release.

No raw event log for this experiment was found in the original folder. `trials.csv` and `problems.csv` are the earliest form of the data available.

## `analysis/`

| Files | Role |
|---|---|
| `Analyses.R` | Behavioral analyses and figures. It also reads Experiment 1 files by absolute path |
| `DataforModelFits.py`, `addprior.py` | Build the model-fitting inputs `IGOptionsAll.csv`, `PTOptionsAll.csv`, `LCOptionsAll.csv`, `AllData.csv`, `allChoices.csv` |
| `Modelfits.R` | Model fitting |
| `mixture.csv`, `temp.csv`, `lik.csv` | Fitted parameters per participant |
| `Samples4s.csv`, `Samples8s.csv`, `Samples1min.csv` | MCMC samples from the hierarchical model, one file per condition |
| `varsByComp.csv` | Per-problem summaries and model predictions |
| `trials.csv`, `blocks.csv`, `subjects.csv`, `questionnaire.csv` | The source of the `data/` tables |
