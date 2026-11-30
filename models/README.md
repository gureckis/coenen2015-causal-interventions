# models

Python code shared by the analysis scripts of all three experiments, written by Anna Coenen (Python 2). In the original project this folder was called `AllExpCode`, and the analysis scripts add it to the Python path by an absolute path.

| File | Contents |
|---|---|
| `bayesnet.py` | A general discrete Bayes-net class (conditional probability tables, exact inference, sampling) |
| `infogain.py` | Builds the causal graphs used as stimuli (`build_graph`; the structure of every named graph, such as `CC`, `CE`, `Chain`, `OneLink12`, is defined here), computes the probability of each outcome under each graph, the expected information gain of an intervention, and the positive test strategy score (`PTS`) |
| `dataHandling.py` | Reads the event log from the lab database, splits it by phase, and adds model-derived columns. The database is not public and the credentials were removed, so the part that reads the database cannot be run |

## `ternary_plot/`

A small D3 page that draws the ternary plots used in the paper: for each of the 27 three-node problems, the observed proportions of first interventions on N1, N2 and N3 together with samples of model predictions. Open `index.html` in a browser (it loads its data from `data/`, so serve the folder with a local web server, for example `python3 -m http.server`).

`data/` holds the Experiment 1 choice counts and predictions (`FrequenciesAndPrediction.csv`), fitted parameters, and model samples as JavaScript files. Files with `Noah` in the name are alternative versions of the samples kept from the original folder; their difference from the others was not checked.
