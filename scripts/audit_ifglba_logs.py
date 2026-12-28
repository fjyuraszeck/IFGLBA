"""
Audit the console logs of IFGLBA and check that every reported lower bound is
certified by the sequence of solver statuses.

Usage:
    python scripts/audit_ifglba_logs.py <folder_with_logs> [output.csv]

Each .txt file in the folder must be the complete log of ONE instance (for
example, the files in logs/FSSP_IFGLBA-FDS.zip once extracted). The script
writes a CSV file with one row per instance containing:
  - problem (PFSSP/FSSP), whether FailureDirectedSearchEmphasis = 16 was used, LB0
  - number of iterations, number of infeasibility proofs, and number of
    iterations interrupted by the time limit
  - final status (Optimal / TimeLimit)
  - certified_LB = (last value proven infeasible) + 1, or the optimum if found
  - reported_LB  = last value of the "lbs" vector printed by the program
  - OK = whether reported_LB == certified_LB
  - solver_time  = cumulative solving time of the last iteration
The logs were produced by a Spanish-language console program, so the script
matches some Spanish messages (e.g., "RESOLUCION", "Tiempo acumulado").
"""
import csv
import os
import re
import sys


def num(s):
    # Decimal comma notation: "10147,607" -> 10147.607, "1.234,5" -> 1234.5
    return float(s.replace('.', '').replace(',', '.'))


def audit(path):
    t = open(path, encoding='utf-8', errors='ignore').read()
    blocks = re.split(r'\n(?=RESOLUCI)', t)
    header, blocks = blocks[0], blocks[1:]
    prob = re.search(r'ES PFSSP\?: (\w+)', t)
    fds = re.search(r'USA FDS = 16\?: (\w+)', t)
    lb0 = re.search(r'LB inicial es: (\d+)', t)
    lb0 = int(lb0.group(1)) if lb0 else None

    n_inf = n_lim = 0
    last_inf = None
    opt = None
    t_solver = 0.0
    for b in blocks:
        m = re.search(r'UB <= (\d+)', b) or re.search(r'LB <= (\d+)', b)
        val = int(m.group(1))
        tm = re.findall(r'Tiempo (?:acumulado|usado): ([\d\.,]+) segundos', b)
        if tm:
            t_solver = num(tm[-1])
        if 'model has no solution' in b:
            n_inf += 1
            last_inf = val
        elif re.search(r'Search completed, \d+ solution', b):
            opt = val
        elif 'terminated by limit' in b or 'stopped' in b:
            n_lim += 1

    if opt is not None:
        status, lb_cert = 'Optimal', opt
    else:
        status = 'TimeLimit'
        lb_cert = (last_inf + 1) if last_inf is not None else lb0

    lbs = re.findall(r'^lbs = \[(.*)\]', t, re.M)
    lb_rep = int(lbs[-1].split(',')[-1]) if lbs else None

    return {
        'file': os.path.basename(path),
        'problem': ('PFSSP' if prob and prob.group(1) == 'true' else 'FSSP') if prob else '?',
        'FDS16': fds.group(1) if fds else '?',
        'LB0': lb0,
        'iterations': len(blocks),
        'infeasibility_proofs': n_inf,
        'iterations_interrupted': n_lim,
        'status': status,
        'certified_LB': lb_cert,
        'reported_LB': lb_rep,
        'OK': lb_rep == lb_cert,
        'solver_time': round(t_solver, 3),
    }


def main():
    folder = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else 'audit_IFGLBA.csv'
    rows = []
    for f in sorted(os.listdir(folder)):
        if f.lower().endswith('.txt'):
            try:
                rows.append(audit(os.path.join(folder, f)))
            except Exception as e:
                print('Error in', f, ':', e)
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    bad = [r for r in rows if not r['OK'] or r['iterations_interrupted'] > 1]
    print(f'{len(rows)} logs audited -> {out}')
    print(f'Cases with reported LB different from the certified one or with more than one interrupted iteration: {len(bad)}')
    for r in bad:
        print('  ', r['file'], r['problem'], 'reported', r['reported_LB'],
              'certified', r['certified_LB'], 'interrupted', r['iterations_interrupted'])


if __name__ == '__main__':
    main()
