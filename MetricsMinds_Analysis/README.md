# MetricsMinds statistical analysis

Run from this directory with Python 3:

```
pip install -r requirements.txt
python analyze.py "path/to/MetricsMinds_Observation_Workbook (3).xlsm" --out results
```

The script reads cached workbook values without executing macros or editing the workbook. It checks 75 unique runs, five repetitions per agent/task, binary criteria, and independently recomputes score, accuracy and strict success. If formula caches are stale, recalculate and save in Excel first. Pilot runs are excluded. Response seconds means end-to-end latency; thinking time is separately reported by the interface. Sample SD uses n−1. Overall accuracy equally weights runs, not individual criteria. T05 field accuracy uses 305 expected fields per run. Cumulative analysis uses recorded run order. Subset sensitivity enumerates all equally sized subsets independently across the five tasks; shaded bounds are observed subset extrema, not confidence intervals. Total latency is summed agent response time, not monetary cost or human evaluation effort. No inferential or convergence claims are made. The study stopped at five repetitions after preliminary inspection due to academic workload; retain this decision in the study record. Metadata and original-response evaluation are not independently audited by this script.

Outputs: five CSV tables and thirteen figures in PDF (vector, Overleaf-ready) and PNG (300 dpi). Figures use task IDs T01–T05 in the order of the benchmark. The workbook is not included in this package.
