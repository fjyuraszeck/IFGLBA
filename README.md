# IFGLBA: Iterative Feasibility-Guided Lower Bound Algorithm

This repository contains the data needed to check and reproduce the computational results of the paper:

> Yuraszeck, F., Rossit, D. A., Alvarez, P. P., & Bronfman, A. *An iterative feasibility-guided lower bound algorithm: Insights from the flow shop scheduling problem.* Submitted to *Computers & Operations Research*.

The paper proposes the IFGLBA, which starts from a trivial lower bound on the makespan and increases it by one unit after each infeasibility proof obtained with a constraint programming (CP) model. The first feasible schedule found is optimal. If the time limit is reached, the algorithm returns the last certified lower bound. The algorithm is evaluated on the 120 Taillard instances, both as a permutation flow shop (PFSSP, `Fm|prmu|Cmax`) and as a general flow shop (FSSP, `Fm||Cmax`).

## Contents

```
instances/taillard/              120 Taillard (1993) flow shop instances (Ta01.data ... Ta120.data)
results/results_instances.csv    Instance-level results of the four configurations (240 rows)
traces/PFSSP_IFGLBA-FDS/         Evolution of the lower bound of IFGLBA-FDS for the 120 PFSSP instances
logs/FSSP_IFGLBA-FDS.zip         Complete CP Optimizer logs of IFGLBA-FDS for the 120 FSSP instances
scripts/summarize_results.py     Reproduces the summary statistics of Tables 1 and 7 of the paper
scripts/audit_ifglba_logs.py     Checks that every lower bound reported in the logs is certified
```

## Experimental setup

All runs were performed on a computer with an AMD Ryzen 7 8845HS processor (8 cores, 16 threads) and 16 GB of DDR5-5600 RAM, using the Java API of IBM ILOG CP Optimizer 22.2.0.0 with 16 workers and a time limit of 10,800 s (three hours) per instance. Each instance was solved once per configuration. No random seed was set.

Four configurations are compared:

| Configuration | Method | Search |
|---|---|---|
| `DIR-Def` | Direct resolution of the CP model (minimize the makespan) | Default automatic search |
| `DIR-FDS` | Direct resolution of the CP model | `FailureDirectedSearchEmphasis = 16` |
| `IFGLBA-Def` | Proposed iterative algorithm | Default automatic search |
| `IFGLBA-FDS` | Proposed iterative algorithm | `FailureDirectedSearchEmphasis = 16` |

## Instance format

Each file in `instances/taillard/` contains the number of jobs `n` and the number of machines `m` on the first line, followed by an `n × m` matrix of integer processing times. Row `j` gives the processing times of job `j` on machines `1, ..., m`, which all jobs visit in that order. The instances were proposed by Taillard (1993) and are included here only for convenience.

## Results file

`results/results_instances.csv` has one row per problem and instance with the following columns:

| Column | Description |
|---|---|
| `problem` | `PFSSP` or `FSSP` |
| `instance`, `n`, `m` | Taillard instance, number of jobs, and number of machines |
| `LB0` | Initial lower bound: maximum of the total processing time of the longest job and the total workload of the most loaded machine |
| `<config>_LB` | Final lower bound obtained by the configuration |
| `<config>_UB` | Best upper bound (makespan of the best schedule found). Only for `DIR-Def` and `DIR-FDS`, since the IFGLBA provides an upper bound only when it proves optimality |
| `<config>_status` | `Optimal` if optimality was proven within the time limit. For DIR, `Feasible` means that a schedule was found but optimality was not proven. For IFGLBA, `TimeLimit` means that the time limit was reached and `<config>_LB` is the last certified lower bound |
| `<config>_time_s` | Computational time in seconds (see below) |
| `<config>_iterations` | Number of problems P(LB) solved by the IFGLBA, that is, `LB_final − LB0 + 1` |

Computational times: for DIR, they are the solving times reported by CP Optimizer. For the IFGLBA, they are the cumulative solving time over all iterations in the FSSP, and the total elapsed time of the algorithm (which also includes building the model at each iteration) in the PFSSP.

The command

```
python scripts/summarize_results.py
```

prints, for each problem and configuration, the number of instances whose optimality is proven, the number of instances in which the lower bound is higher than, equal to, or lower than that of `DIR-Def`, the average percentage difference with respect to `DIR-Def`, and the average optimality gap with respect to the best upper bound obtained by `DIR-Def` and `DIR-FDS`. These values correspond to Table 1 and to the last row of Table 7 of the paper.

## Lower bound traces (PFSSP)

Each file `traces/PFSSP_IFGLBA-FDS/trazaLB_TAxx.txt` contains two vectors of the same length:

- `tiempos`: elapsed time in seconds at which each lower bound value was reached
- `lbs`: the corresponding lower bound values, starting at `LB0` and increasing one unit at a time

The last pair repeats the final lower bound at `t = 10800` and only marks the end of the time horizon for plotting. The total time of each run, including the last iteration, is reported in `results/results_instances.csv`.

## Solver logs (FSSP)

`logs/FSSP_IFGLBA-FDS.zip` contains the complete console output of IFGLBA-FDS for the 120 FSSP instances, one file per instance. Each iteration starts with a line of the form `RESOLUCIÓN CON RESTRICCIONES: LB >= x Y UB <= x`, which fixes the makespan to the candidate value `x`, followed by the CP Optimizer log of that call. The messages printed by the program are in Spanish. Local file paths were removed from the logs, and no other change was made. The logs of TA114 and TA120 end before the final summary line, but the lower bound certified by the solver statuses in these two files matches the reported one.

To check that every reported lower bound is certified by the solver statuses, extract the archive and run

```
python scripts/audit_ifglba_logs.py FSSP_IFGLBA-FDS audit_FSSP.csv
```

The script increases the bound only after an iteration whose log reports `model has no solution`, and compares the resulting bound with the bound printed by the program. For the 120 FSSP instances, the certified bounds coincide with those in `results/results_instances.csv`.

## License

The scripts are released under the MIT License (see `LICENSE`). The results, traces, and logs are released under the Creative Commons Attribution 4.0 International License (see `LICENSE-DATA`). The Taillard instances are third-party data and remain subject to the terms of their original publication.

## References

Taillard, E. (1993). Benchmarks for basic scheduling problems. *European Journal of Operational Research*, 64(2), 278–285.
