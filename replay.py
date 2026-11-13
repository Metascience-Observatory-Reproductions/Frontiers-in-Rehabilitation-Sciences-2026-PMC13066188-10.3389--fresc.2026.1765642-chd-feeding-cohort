"""Regenerate the 301-infant dataset (Table2.xlsx) of PMC13066188 from np.random.seed(42).

Paper: Xiao Y. et al., "Impact of a unit-wide feeding tolerance management protocol on enteral
feeding outcomes in infants with congenital heart disease: a pre-post quality improvement cohort
study", Frontiers in Rehabilitation Sciences 2026, 7. https://doi.org/10.3389/fresc.2026.1765642

The supplementary workbook Table2.xlsx (transcribed in table2_rawdata.csv) has one row per infant:
rows 1-148 are Cohort 0 (pre-implementation), rows 149-301 are Cohort 1 (post-implementation).
One seeded program, drawing in the order below, regenerates all 25 other columns, 25 x 301 =
7,525 cells:

  - continuous columns: np.random.normal(mean, sd, n), rounded to the printed decimals and, for
    nine columns, held at a lower (or upper) bound;
  - 0/1 columns: one block of 301 uniform draws compared with a threshold per cohort;
  - count columns: np.random.poisson(lam, n) per cohort, and np.random.randint(1, 5, 301) * FI.

ID and Cohort take no draws (ID = 1..301; Cohort = 0 for the first 148 rows, 1 for the next 153).
The legacy NumPy generator keeps one spare normal value between calls, so the draw order below
matters; it is the order in which the stream positions of the screen's findings follow on.

Run:  python replay.py      (needs only numpy; exits non-zero if any cell fails to reproduce)
Writes compare.csv: published, generated (the generator's exact output, after the bound is
applied and before rounding) and diff = published - generated, for every column.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N_PRE, N_POST = 148, 153
N = N_PRE + N_POST

# ---- the published workbook -----------------------------------------------------------------
with open(HERE / "table2_rawdata.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == N
COLS = list(rows[0])
pub_text = {c: [r[c] for r in rows] for c in COLS}
pub = {c: np.array([float(x) for x in v]) for c, v in pub_text.items()}


def decimals_printed(col):
    return max((len(x.split(".")[1]) if "." in x else 0) for x in pub_text[col])


coh = np.r_[np.zeros(N_PRE, int), np.ones(N_POST, int)]
gen = {"ID": np.arange(1, N + 1), "Cohort": coh}
raw = {}        # exact draws before a bound is applied
clipped = {}    # column -> list of (row, draw, bound)
uniform = {}    # column -> (the 301 uniform draws, 'low' or 'high') for the threshold report
used_thr = {}


def per_cohort(pre, post):
    return np.r_[np.full(N_PRE, pre), np.full(N_POST, post)]


def normal(col, pre, post, lo=None, hi=None):
    """normal(mean, sd) with one call per cohort (148 then 153 draws), then optional bounds."""
    d = np.r_[np.random.normal(pre[0], pre[1], N_PRE), np.random.normal(post[0], post[1], N_POST)]
    raw[col] = d
    g = d.copy()
    if lo is not None:
        g = np.maximum(g, lo)
    if hi is not None:
        g = np.minimum(g, hi)
    clipped[col] = [(i + 1, float(d[i]), float(g[i])) for i in np.nonzero(g != d)[0]]
    gen[col] = g


def normal_all(col, mean, sd, lo=None, hi=None):
    """normal(mean, sd, 301): one call for both cohorts."""
    d = np.random.normal(mean, sd, N)
    raw[col] = d
    g = d.copy()
    if lo is not None:
        g = np.maximum(g, lo)
    if hi is not None:
        g = np.minimum(g, hi)
    clipped[col] = [(i + 1, float(d[i]), float(g[i])) for i in np.nonzero(g != d)[0]]
    gen[col] = g


def binary(col, p_pre, p_post=None, how="below"):
    """One block of 301 uniforms. how='below': 1 if u < p; 'above': 1 if u > p (= 1 - p of ones)."""
    u = np.random.rand(N)
    p = per_cohort(p_pre, p_pre if p_post is None else p_post)
    gen[col] = (u < p).astype(int) if how == "below" else (u > p).astype(int)
    uniform[col] = (u, how)
    used_thr[col] = (p_pre, p_pre if p_post is None else p_post)


np.random.seed(42)

# ---- the program, in draw order --------------------------------------------------------------
binary("Sex", 0.57)                                          # 1 if u < 0.57 (both cohorts)
normal_all("Age_surgery_days", 74, 20, lo=20)                # days
normal_all("Birth_weight_kg", 3.06, 0.5, lo=2.0)
normal_all("Surgery_weight_kg", 4.13, 0.85, lo=2.5, hi=6.0)
normal_all("WAZ_admission", -1.1, 0.6)
binary("STAT_high", 0.40, 0.35, "below")                     # pre 0.40, post 0.35
binary("Single_ventricle", 0.85, None, "above")              # 1 if u > 0.85
normal_all("CPB_time_min", 100, 25, lo=40)
normal_all("Lactate_peak", 4.2, 0.6)
normal_all("VIS", 10, 5, lo=0)
binary("NO_use", 0.90, None, "above")
binary("ECMO", 0.97, None, "above")
binary("Preop_EN", 0.80, None, "above")
normal("EN_start_hours", (28, 10), (25, 10), lo=6)           # pre mean 28, post mean 25
normal("Abdominal_girth_freq", (1.2, 0.3), (1.6, 0.3))
normal("GRV_freq", (1.0, 0.3), (1.4, 0.3))
binary("FI", 0.57, 0.75, "above")                            # 1 if u > 0.57 (pre) / 0.75 (post)
gen["Vomiting_count"] = np.r_[np.random.poisson(2.0, N_PRE), np.random.poisson(1.2, N_POST)]
gen["Distension_count"] = np.r_[np.random.poisson(1.0, N_PRE), np.random.poisson(0.5, N_POST)]
binary("Elevated_GRV", 0.61, 0.78, "above")
gen["EN_stop_days"] = np.random.randint(1, 5, N) * gen["FI"]   # 1-4 days, only where FI = 1
normal("Full_EN_day", (9, 2), (6, 2), lo=3)
normal("MV_days", (4, 1), (3.5, 1), lo=1)
normal("ICU_LOS_days", (12, 3), (10.5, 3), lo=5)
normal("Delta_WAZ", (-0.22, 0.1), (-0.04, 0.1))

DRAWN = [c for c in COLS if c not in ("ID", "Cohort")]
INTEGER = {"Sex", "STAT_high", "Single_ventricle", "NO_use", "ECMO", "Preop_EN", "FI",
           "Vomiting_count", "Distension_count", "Elevated_GRV", "EN_stop_days"}

# ---- compare ---------------------------------------------------------------------------------
out_rows = [{"ID": int(gen["ID"][i]), "Cohort": int(gen["Cohort"][i])} for i in range(N)]
ok_cols, bad = {}, []
for c in DRAWN:
    g = gen[c]
    if c in INTEGER:
        ok = pub[c] == g
        tol = 0.0
    else:
        dec = decimals_printed(c)
        tol = 0.5 * 10.0 ** (-dec) * (1 + 1e-9)
        ok = np.abs(pub[c] - g) <= tol
    ok_cols[c] = int(ok.sum())
    for i in np.nonzero(~ok)[0]:
        bad.append((c, i + 1, pub_text[c][i], g[i]))
    for i in range(N):
        d = pub[c][i] - g[i]
        if c in INTEGER:
            out_rows[i][f"{c}_published"] = pub_text[c][i]
            out_rows[i][f"{c}_generated"] = int(g[i])
            out_rows[i][f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
        else:
            out_rows[i][f"{c}_published"] = pub_text[c][i]
            out_rows[i][f"{c}_generated"] = repr(float(g[i]))
            out_rows[i][f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"

id_ok = int((pub["ID"] == gen["ID"]).sum())
coh_ok = int((pub["Cohort"] == gen["Cohort"]).sum())

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out_rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out_rows)

# ---- report ----------------------------------------------------------------------------------
print("column                    reproduced   decimals  cells held at a bound")
for c in DRAWN:
    dec = "int" if c in INTEGER else str(decimals_printed(c))
    nb = len(clipped.get(c, []))
    print(f"{c:<25} {ok_cols[c]:>3}/{N}   {dec:>8}  {nb if nb else ''}")
print(f"ID {id_ok}/{N} (1..301); Cohort {coh_ok}/{N} (148 zeros, then 153 ones)")

print("\ncells held at a bound (row = ID; draw = the generator's value before the bound):")
n_clip = 0
for c, lst in clipped.items():
    if lst:
        n_clip += len(lst)
        print(f"  {c}: " + ", ".join(f"{r} ({d:.3f} -> {b:g})" for r, d, b in lst))

print("\nthresholds for the 0/1 columns: the published values allow any threshold in the interval")
for c, (u, how) in uniform.items():
    y = pub[c]
    parts = []
    for g_, name in ((0, "pre"), (1, "post")):
        m = coh == g_
        ones, zeros = u[m][y[m] == 1], u[m][y[m] == 0]
        lo, hi = (ones.max(), zeros.min()) if how == "below" else (zeros.max(), ones.min())
        parts.append(f"{name} ({lo:.4f}, {hi:.4f}) used {used_thr[c][g_]:g}")
    print(f"  {c:<17} ones when u {'<' if how == 'below' else '>'} t:  " + "; ".join(parts))

n_ok = sum(ok_cols.values())
n_all = len(DRAWN) * N
if bad:
    print(f"\nnot reproduced: {len(bad)} cells, e.g. {bad[:5]}")
print(f"\n{n_ok} of {n_all} cells in the {len(DRAWN)} generated columns reproduced "
      f"({n_clip} of them held at a bound); ID {id_ok} of {N} and Cohort {coh_ok} of {N} as constructed.")
sys.exit(0 if (n_ok == n_all and id_ok == N and coh_ok == N) else 1)
