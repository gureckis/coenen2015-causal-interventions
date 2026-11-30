# Experiment 1

105 Mechanical Turk participants each solved 27 problems. Every problem showed two candidate three-node causal graphs; the participant intervened on components until ready to choose between them. The 27 problems were chosen so that information gain (IG) and the positive test strategy (PTS) make different predictions.

In the original project this experiment was called "exp 3" and its files carry the suffix `5` (the version of the task that was run).

## `data/`

| File | Rows | Contents |
|---|---|---|
| `trials.csv` | 4,410 | One row per intervention on the 27 analyzed problems |
| `problems.csv` | 2,835 | One row per participant per problem: the final graph choice and confidence |
| `participants.csv` | 105 | One row per participant: summary measures computed by the original analysis |
| `demographics.csv` | 105 | Age, degree and gender from the post-task questionnaire |
| `training_trials.csv` | 2,261 | Interventions made during the instruction phase (no header) |
| `raw_events.csv` | 15,056 | The event log as recorded by the task, all phases (no header) |

`participant` is the de-identified code and `subjectno` the matching number (0–104). `demographics.csv` has no participant column; its first column is a row number, and whether row order follows `subjectno` was not verified for this release.

### `trials.csv`

| Column | Meaning |
|---|---|
| `cond` | Counterbalancing condition, 0–2 |
| `hyp1`, `hyp2` | The two candidate graphs shown |
| `graph` | The graph that actually generated the chip's behavior |
| `comparisontype` | The problem, as "A vs. B" with the two graph names in alphabetical order; 27 values |
| `blockno` | Position of the problem in the session, 3–29. Blocks 1 and 2 were four-node problems given before the 27 analyzed ones; they appear in `analysis/trials5.csv` only |
| `trialno` | Intervention number within the problem, starting at 1 |
| `intnode` | The component the participant switched on |
| `intervention` | The state it was set to (always on, `#339999`) |
| `newn1`–`newn4` | State of each component after the intervention (`#339999` on, `#993333` off, `none` if absent) |
| `rt` | Response time for the intervention, ms |
| `correct` | 1 if the participant's final choice on this problem was the true graph |
| `position` | Screen position (0–2, left to right) of the chosen component |

The remaining columns (`infogain`, `expinfogain`, `maxinfogain`, `newprior`, `optimalintnode`, `IGllh`, `PTllh`, `LCllh`, `ECllh`, `tempParam…`, and others) were added by the original analysis code: the information gain of each intervention, posterior beliefs of an ideal learner, and per-trial likelihoods under the candidate models. Their definitions are in `models/dataHandling.py`, `models/infogain.py` and `analysis/analysis.py`. `rtbefnew` and `index` are carried over from the original files without documentation.

### `problems.csv`

| Column | Meaning |
|---|---|
| `hyp1`, `hyp2`, `graph`, `blockno`, `cond` | As above |
| `hypselected` | The graph the participant chose |
| `correct` | Whether the choice was the true graph |
| `confidence` | Confidence rating, 0–100 |
| `posn1`–`posn5` | Which component occupied each of the five screen positions (`noNode` if empty) |
| `tfromstart` | Time since the start of the session, ms |
| `endprior`, `certainty`, `avgexpinfogain`, … | Added by the original analysis: an ideal learner's belief at the end of the problem and averages over the problem's interventions |

### Event log and training file

Both have no header. The first columns are: subject number, participant code, a condition label (`atempReset`), and the phase (`start`, `training`, `task`, `blockend`, `postquestionnaire…`). The remaining fields depend on the phase; for `task` and `blockend` rows they are the columns of `trials.csv` and `problems.csv` up to `rtbefnew` and `tfromstart`. The log has two short entries from sessions that are not among the 105 participants. The post-task questionnaire, including free-text answers about strategy, is in the `postquestionnaire` rows.

## `analysis/`

Anna Coenen's working folder, de-identified. The scripts expect to be run from this folder; several set an absolute working directory on the author's computer at the top.

| Files | Role |
|---|---|
| `datastring5.csv`, `trials5.csv`, `blocks5.csv`, `training5.csv`, `postquest5.csv` | The event log and its split by phase, as written by `models/dataHandling.py` |
| `trialdata5.csv`, `blockdata5.csv`, `subjectsdata5.csv` | The same data with model-derived columns added by `analysis.py`; the source of the `data/` tables |
| `PaperAnalyses.R` | The behavioral analyses and figures of the paper |
| `analysis.py`, `DataForR.py`, `DataforExp3.py`, `structures&infogain3.py` | Data preparation, model predictions per problem, and generation of the stimulus likelihood file used by the task |
| `IGOptionsAll.csv`, `PTOptionsAll.csv`, `LCOptionsAll.csv`, `PGOptionsAll.csv`, `allChoices.csv`, `subjectNo.csv` | Inputs to model fitting: for each first intervention, the value of each component under each strategy, the choice made, and the subject number |
| `BigModel.R`, `KruschkeExp.R`, `Modelfits.R`, `sampleModel.py`, `MLmodelFits.py`, `simulateModels.py` | Model fitting: maximum-likelihood fits and the hierarchical Bayesian mixture model (JAGS), and model simulations |
| `mixture.csv`, `temp.csv`, `TauFits.csv`, `CombinedModelParams*.csv`, `BigModelAllParams.csv` | Fitted parameters per participant (mixture weight θ, temperature τ) |
| `thetaSamples.csv`, `tauSamples.csv`, `tauIG.csv`, `SamplesAllComps.csv` | MCMC samples |
| `FrequenciesAndPrediction.csv`, `allfrequencies.csv`, `varsByComp*.csv`, `compstats.csv`, `problemFitStats.csv`, `MedianRTbyProblem.csv` | Per-problem summaries: choice counts for N1–N3, model predictions, fit statistics |
| `plots.R`, `plotsGGplot.R`, `tryingmodels.R`, `tryingmodels.py`, `priorExample.py` | Plotting and exploratory scripts |

Other small files in the folder are intermediate outputs of these scripts. Their role was not checked individually.
