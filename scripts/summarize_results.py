"""Reproduce the summary statistics of the paper from results/results_instances.csv.

Usage:
    python scripts/summarize_results.py [results/results_instances.csv]

For each problem (PFSSP, FSSP) and configuration, it prints the number of
instances whose optimality is proven (#Opt), the number of instances in which
the lower bound is higher than, equal to, or lower than that of DIR-Def, and
the average percentage difference with respect to DIR-Def over all instances
and over the instances in which the lower bounds differ (Table 1 of the paper).
It also prints the average optimality gap with respect to UB*_DIR, the best
upper bound obtained by DIR-Def and DIR-FDS (last row of Table 7).
"""
import csv
import sys

CONFIGS = ["DIR-Def", "DIR-FDS", "IFGLBA-Def", "IFGLBA-FDS"]


def main(path):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    for prob in ("PFSSP", "FSSP"):
        data = [r for r in rows if r["problem"] == prob]
        print(f"\n{prob} ({len(data)} instances)")
        print(f"{'Configuration':<12} {'#Opt':>5} {'Higher':>7} {'Equal':>6} {'Lower':>6} "
              f"{'D_all':>7} {'D_neq':>7} {'(n)':>5} {'Gap':>6}")
        for c in CONFIGS:
            n_opt = sum(r[f"{c}_status"] == "Optimal" for r in data)
            deltas, gaps = [], []
            for r in data:
                lb = int(r[f"{c}_LB"])
                base = int(r["DIR-Def_LB"])
                ub = min(int(r["DIR-Def_UB"]), int(r["DIR-FDS_UB"]))
                deltas.append(100.0 * (lb - base) / base)
                gaps.append(100.0 * (ub - lb) / lb)
            hi = sum(x > 0 for x in deltas)
            lo = sum(x < 0 for x in deltas)
            eq = len(deltas) - hi - lo
            neq = [x for x in deltas if x != 0]
            d_all = sum(deltas) / len(deltas)
            d_neq = sum(neq) / len(neq) if neq else 0.0
            print(f"{c:<12} {n_opt:>5} {hi:>7} {eq:>6} {lo:>6} "
                  f"{d_all:>7.2f} {d_neq:>7.2f} {len(neq):>5} {sum(gaps) / len(gaps):>6.2f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/results_instances.csv")
