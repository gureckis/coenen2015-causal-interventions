# Data and code for Coenen, Rehder & Gureckis (2015)

This repository holds the data, experiment code, and analysis and modeling code for:

> Coenen, A., Rehder, B., & Gureckis, T. M. (2015). Strategies to intervene on causal systems are adaptively selected. *Cognitive Psychology, 79*, 102–133.
> [Paper page](https://www.gureckislab.org/papers/ref/coenen2015strategies)

In each experiment, participants on Amazon Mechanical Turk tested "computer chips" (small causal networks). On each problem they saw two candidate causal graphs, switched on one component at a time to see which other components came on, and then chose which of the two graphs described the chip. The paper asks whether their choice of which component to switch on follows information gain (IG), a positive test strategy (PTS), or a mixture of the two.

## Contents

| Folder | What it holds |
|---|---|
| [`exp1/`](exp1/) | Experiment 1: 105 participants, 27 three-node problems |
| [`exp2/`](exp2/) | Experiment 2: 122 participants in two training conditions (PTS- and PTS=), 40 problems |
| [`exp3/`](exp3/) | Experiment 3: 293 participants under a 4 s, 8 s or 60 s time limit, the 27 problems of Experiment 1 |
| [`models/`](models/) | Shared Python code: Bayes-net likelihoods, information gain, and data preparation; code for the ternary plots |
| [`task/`](task/) | The browser experiment code (psiTurk) for each experiment |
| [`verify/`](verify/) | A script that recomputes numbers reported in the paper from the data files |

Each experiment folder has the same two parts:

- `data/` holds the main tables with a header row and de-identified participant codes. Start here.
- `analysis/` holds Anna Coenen's original working folder for that experiment: her R and Python scripts and the intermediate files they read and write (model predictions, fitted parameters, MCMC samples). File names are unchanged so the scripts still refer to the right files.

## Quick check

With [uv](https://docs.astral.sh/uv/) installed, from the repository root:

```
uv run verify/verify.py
```

This prints reported and recomputed values side by side (saved in [`verify/expected_output.txt`](verify/expected_output.txt)) and draws the first-intervention choices for the 27 problems of Experiment 1:

![Experiment 1 first interventions](verify/exp1_first_intervention.png)

## Folder names in the original project

The original project numbered its experiments differently from the paper. The analysis scripts contain paths with the original names.

| Paper | Original folder | Here |
|---|---|---|
| Experiment 1 | `exp 3/Data` | `exp1/` |
| Experiment 2, PTS- condition | `exp 4/Data1` | `exp2/…/Data1`, `exp2/data/pts_minus` |
| Experiment 2, PTS= condition | `exp 4/Data2` | `exp2/…/Data2`, `exp2/data/pts_equal` |
| Experiment 3 | `exp5/Data` | `exp3/` |
| Shared code | `AllExpCode` | `models/` |

The original `exp 1`, `exp 2` and `exp6` folders were other studies and are not included.

## What was changed from the original files

- **Participant identifiers.** Every Mechanical Turk worker ID and assignment ID was replaced with a code such as `exp1_s004`. The number is the `subjectno` the original analysis already used, so codes agree across all files of one experiment. Codes are separate for each experiment (and each Experiment 2 condition); the same person in two experiments cannot be linked.
- **Credentials.** A database password in three data-preparation scripts was replaced with `USER:PASSWORD`. One worker ID hard-coded in an exclusion list was replaced with `REDACTED_ID`.
- **Left out.** Payment records, server logs, local test databases, server configuration files, Python pickles and compiled files, Dropbox conflicted copies, figure and PDF outputs, and talk slides.
- **`data/` tables.** These are copies of files in `analysis/` with the pandas index column dropped and the ID column renamed `participant`. Nothing else was changed.

The analysis scripts are provided as they were left in 2013–2015. They use absolute paths on the author's computer, Python 2, and R packages of that time, and they were not re-run for this release. The scripts that pulled data from the lab database cannot be run because the database is not public; the files they produced are included.

## Known differences from the paper

- Experiment 3: the paper reports 295 participants recruited (98, 98 and 99) and four excluded from analysis. The files contain 293 participants (96, 98 and 99), and the degrees of freedom of the paper's test of response time correspond to 293.
- See [`verify/`](verify/) for the values that were checked.

## Common coding

- Components are `N1` to `N4`. Colors record state: `#339999` is on and `#993333` is off; `none` means the problem has no such component.
- Graph names: `CC` common cause, `CE` common effect, `Chain`, and `OneLinkXY` for a single link. The exact structure of every named graph is defined in `build_graph` in `models/infogain.py` and in each task's `likelihoods.js`.
- Causal links work with probability 0.8, and there are no background causes.
- Times are in milliseconds.

## License

The data and the code written for this project are released under the [MIT License](LICENSE). Third-party libraries included with the task and plotting code (jQuery, jQuery UI, D3, Backbone, Underscore, Raphael, remark, psiTurk) keep their own licenses. If you use the data, please cite the paper above.

## Contact

Todd Gureckis (todd.gureckis@nyu.edu). The experiment and analysis code was written by Anna Coenen.
