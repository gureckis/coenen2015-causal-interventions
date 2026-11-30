# Experiment 2

122 Mechanical Turk participants each solved 40 problems. The first 20 were four-node training problems that differed by condition, and the last 20 were transfer problems common to both conditions.

| Condition | Participants | Folder in `data/` | Folder in `analysis/` |
|---|---|---|---|
| PTS- (training problems on which PTS performs poorly) | 62 | `pts_minus/` | `Data1/` |
| PTS= (training problems on which PTS performs as well as IG) | 60 | `pts_equal/` | `Data2/` |

The two conditions were run as separate batches. Subject numbers start at 0 in each, so the participant codes are `exp2minus_s000…` and `exp2equal_s000…`.

In the original project this experiment was called "exp 4".

## `data/pts_minus/` and `data/pts_equal/`

| File | Contents |
|---|---|
| `trials.csv` | One row per intervention (3,437 and 3,396 rows) |
| `problems.csv` | One row per participant per problem, 40 each: final graph choice and confidence |
| `participants.csv` | One row per participant: mean accuracy, interventions per problem, confidence |
| `questionnaire.csv` | Post-task questionnaire: age, gender, education, major, ratings, and free-text answers about strategy |
| `raw_events.csv` | The event log as recorded by the task, all phases (no header) |

Columns of `trials.csv` and `problems.csv` are as described in [`exp1/README.md`](../exp1/README.md), without the model-derived columns, and with these differences:

- `blockno` runs from 3 to 42. In session order, a participant's first 20 problems are the training set and the last 20 the transfer set.
- `cond` holds a timestamp (ms since 1970) in these files, not a condition label. In `participants.csv` the `condition` column is likewise a timestamp.
- `psiturknum` is the event's sequence number in the psiTurk log.
- `position` is 0–3.

`questionnaire.csv` has no participant column. Its first column is a row number; whether row order follows `subjectno` was not verified for this release. Some rows are empty. In `pts_equal/` the file has extra trailing columns containing a small summary table that was added by hand.

`raw_events.csv` has no header. Columns: subject number, participant code, event number, timestamp, participant code again, a condition label, phase, then phase-specific fields.

## `analysis/`

| Files | Role |
|---|---|
| `DataforExp4.py`, `likelihoods.js` | Generation of the stimulus likelihood file used by the task |
| `Data1/GetandPrepareDataOLD.py`, `Data2/GetandPrepareData.py` | Read the event log from the lab database and write `test.csv`, `trials.csv`, `blocks.csv`, `subjects.csv` and the questionnaire file. They cannot be run (the database is not public; credentials were removed) |
| `Data*/dataForFitting*.py` | Build the model-fitting inputs `IGOptionsAll.csv`, `PTOptionsAll.csv`, `allChoices.csv`, `subjectNo.csv`, `numlinks.csv` |
| `Data*/analyses.R` | Behavioral analyses and model fitting for each condition |
| `Data*/mixture.csv`, `temp.csv`, `Data1/lik.csv` | Fitted parameters per participant |
| `Data2/samples.csv` | MCMC samples from the hierarchical model (22 MB) |
| `Data*/allfrequencies.csv`, `varsByComp.csv` | Per-problem choice counts and model predictions |
| `Data*/simulateBothModelsBothExp.py`, `drawGraphs.py` | Model simulations and drawing of the graph stimuli |
| `DataBoth/PlotSamples.R` | Plots posterior samples for both conditions together with Experiment 1 |

`Data1/` has no `samples.csv`; it was not in the original folder. `Data1/test.csv` ends in the middle of a line, as it did in the original.
