# verify

`verify.py` recomputes a set of numbers reported in the paper from the tables in `exp*/data/` and draws one figure. It uses only those tables, not the original analysis scripts.

```
uv run verify/verify.py
```

| File | Contents |
|---|---|
| `verify.py` | The script. Its dependencies (pandas, matplotlib) are declared at the top, so `uv run` installs them. |
| `expected_output.txt` | The output of the script on the files in this repository. |
| `exp1_first_intervention.png` | For each of the 27 problems of Experiment 1, the proportion of participants who chose each component for their first intervention. |

What is checked: participant counts in all three experiments; accuracy and number of interventions in Experiment 1; accuracy on the first 20 and the 20 transfer problems in both conditions of Experiment 2; mean response time and response-time percentiles in the three conditions of Experiment 3.

Two small differences from the paper remain in the output. The mean response time in the 60 s condition is 4324 ms here and 4327 ms in the paper, and one percentile differs by 1 ms. The participant count for Experiment 3 is discussed in the top-level README.

The model fits and the hierarchical Bayesian analyses of the paper are not re-run here.
