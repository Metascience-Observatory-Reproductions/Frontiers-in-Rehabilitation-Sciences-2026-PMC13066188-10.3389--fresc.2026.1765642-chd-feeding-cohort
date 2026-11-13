"""Consistency checks on the 301-infant workbook (Table2.xlsx) of PMC13066188 that need no generator.

Reads table2_rawdata.csv (the workbook, transcribed) and compares it with what the paper reports in
its Tables 1-6 and supplementary Tables S1-S2 (typed in below from the article XML and Datasheet1.pdf).
Needs numpy and scipy. Prints numbered sections; exits 0.

    python checks.py
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
with open(HERE / "table2_rawdata.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
D = {c: np.array([float(r[c]) for r in rows]) for c in rows[0]}
coh = D["Cohort"].astype(int)
pre, post = coh == 0, coh == 1
print(f"workbook: {len(rows)} rows, {len(D)} columns; pre {pre.sum()}, post {post.sum()}")


def mean_sd(c, m):
    return f"{D[c][m].mean():.2f} ± {D[c][m].std(ddof=1):.2f}"


def med_iqr(c, m):
    q = np.percentile(D[c][m], [25, 50, 75])
    return f"{q[1]:.2f} ({q[0]:.2f}-{q[2]:.2f})"


def n_pct(c, m, val=1):
    k = int((D[c][m] == val).sum())
    return f"{k} ({100 * k / m.sum():.2f})"


def p_t(c):
    return stats.ttest_ind(D[c][pre], D[c][post], equal_var=False).pvalue


def p_mw(c):
    return stats.mannwhitneyu(D[c][pre], D[c][post]).pvalue


def p_chi(c):
    ct = np.array([[(D[c][m] == v).sum() for m in (pre, post)] for v in (0, 1)])
    return stats.chi2_contingency(ct, correction=False)[1]


def fmt_p(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"


# ---------------------------------------------------------------------------------------------
print("\n1. The paper's tables against the workbook (pre | post). 'recipe' = the generator parameter")
print("   found by replay.py for that column (mean, sd, or probability of a 1).")
# (table, label, paper pre, paper post, paper p, kind, column, recipe note)
spec = [
    ("T1", "Sex, male n (%)", "84 (56.76)", "89 (58.17)", "0.812", "n", "Sex", "p = 0.57 both"),
    ("T1", "Age at surgery, days, median (IQR)", "72.50 (41.00-118.00)", "75.00 (43.00-120.00)", "0.594", "med", "Age_surgery_days", "mean 74, sd 20"),
    ("T1", "Body weight at surgery, kg, mean ± SD", "4.12 ± 0.82", "4.15 ± 0.85", "0.764", "ms", "Surgery_weight_kg", "mean 4.13, sd 0.85"),
    ("T1", "Birth weight, kg, mean ± SD", "3.05 ± 0.47", "3.07 ± 0.51", "0.708", "ms", "Birth_weight_kg", "mean 3.06, sd 0.5"),
    ("T1", "WAZ at admission, mean ± SD", "-1.12 ± 0.64", "-1.08 ± 0.59", "0.641", "ms", "WAZ_admission", "mean -1.1, sd 0.6"),
    ("T1", "Single-ventricle physiology, n (%)", "36 (24.32)", "36 (23.53)", "0.853", "n", "Single_ventricle", "p = 0.15 both"),
    ("T1", "STAT 4-5, n (%)", "33 (22.30)", "33 (21.57)", "0.719", "n", "STAT_high", "p = 0.40 pre, 0.35 post"),
    ("T1", "CPB duration, min, median (IQR)", "92.00 (74.00-124.00)", "94.00 (75.00-126.00)", "0.683", "med", "CPB_time_min", "mean 100, sd 25"),
    ("T1", "Peak lactate, mmol/L, mean ± SD", "4.18 ± 1.26", "4.11 ± 1.22", "0.672", "ms", "Lactate_peak", "mean 4.2, sd 0.6"),
    ("T1", "Vasoactive-inotropic score, median (IQR)", "12.00 (8.00-17.00)", "12.00 (8.00-18.00)", "0.859", "med", "VIS", "mean 10, sd 5"),
    ("T1", "Nitric oxide therapy, n (%)", "14 (9.46)", "17 (11.11)", "0.651", "n", "NO_use", "p = 0.10 both"),
    ("T1", "ECMO use, n (%)", "4 (2.70)", "5 (3.27)", "0.787", "n", "ECMO", "p = 0.03 both"),
    ("T1", "Mechanical ventilation, days, median (IQR)", "3.00 (2.00-5.00)", "3.00 (2.00-5.00)", "0.942", "med", "MV_days", "mean 4 pre, 3.5 post, sd 1"),
    ("T1", "Preoperative enteral feeding, n (%)", "121 (81.76)", "126 (82.35)", "0.903", "n", "Preop_EN", "p = 0.20 (of 1), both"),
    ("T2", "Abdominal girth measurements per day, mean ± SD", "1.32 ± 0.41", "1.88 ± 0.46", "<0.001", "ms", "Abdominal_girth_freq", "mean 1.2 pre, 1.6 post, sd 0.3"),
    ("T2", "Gastric residual evaluations per day, mean ± SD", "1.15 ± 0.38", "1.72 ± 0.44", "<0.001", "ms", "GRV_freq", "mean 1.0 pre, 1.4 post, sd 0.3"),
    ("T2", "Time to initiation of EN, hours, median (IQR)", "34.00 (26.00-45.00)", "27.00 (20.00-38.00)", "0.014", "med", "EN_start_hours", "mean 28 pre, 25 post, sd 10"),
    ("T3", "Feeding intolerance, n (%)", "63 (42.57)", "37 (24.18)", "0.001", "n", "FI", "p = 0.43 pre, 0.25 post"),
    ("T3", "EN cessation due to FI, n (%) [vs EN_stop_days > 0]", "36 (24.32)", "15 (9.80)", "0.003", "nz", "EN_stop_days", "= FI, 1-4 days each"),
    ("T5", "Time to full EN, days, median (IQR)", "9.00 (7.00-12.00)", "6.00 (5.00-9.00)", "0.008", "med", "Full_EN_day", "mean 9 pre, 6 post, sd 2"),
    ("T5", "Vomiting episodes, median (IQR)", "2.00 (1.00-4.00)", "1.00 (0.00-3.00)", "0.009", "med", "Vomiting_count", "Poisson 2.0 pre, 1.2 post"),
    ("T5", "Abdominal distension episodes, median (IQR)", "1.00 (0.00-2.00)", "0.00 (0.00-1.00)", "0.015", "med", "Distension_count", "Poisson 1.0 pre, 0.5 post"),
    ("T5", "Elevated gastric residuals, n (%)", "58 (39.19)", "34 (22.22)", "0.004", "n", "Elevated_GRV", "p = 0.39 pre, 0.22 post"),
    ("T6", "Invasive ventilation, days, median (IQR)", "5.00 (3.00-8.00)", "4.00 (2.00-6.00)", "0.072", "med", "MV_days", "(same column as MV above)"),
    ("T6", "ICU length of stay, days, median (IQR)", "13.00 (10.00-18.00)", "11.00 (8.00-15.00)", "0.031", "med", "ICU_LOS_days", "mean 12 pre, 10.5 post, sd 3"),
    ("T6", "ΔWAZ, mean ± SD", "-0.22 ± 0.38", "-0.04 ± 0.32", "0.004", "ms", "Delta_WAZ", "mean -0.22 pre, -0.04 post, sd 0.1"),
]
for tab, label, pp, pq, pp_val, kind, col, recipe in spec:
    if kind == "n":
        a, b, p = n_pct(col, pre), n_pct(col, post), p_chi(col)
    elif kind == "nz":
        a = f"{int((D[col][pre] > 0).sum())} ({100 * (D[col][pre] > 0).mean():.2f})"
        b = f"{int((D[col][post] > 0).sum())} ({100 * (D[col][post] > 0).mean():.2f})"
        p = p_chi("FI")
    elif kind == "ms":
        a, b, p = mean_sd(col, pre), mean_sd(col, post), p_t(col)
    else:
        a, b, p = med_iqr(col, pre), med_iqr(col, post), p_mw(col)
    print(f"  {tab} {label}")
    print(f"      paper    {pp}  |  {pq}   P {pp_val}")
    print(f"      workbook {a}  |  {b}   P {fmt_p(p)}   [{recipe}]")

# ---------------------------------------------------------------------------------------------
print("\n2. Width of the age distribution (Table 1 gives IQR 41.00-118.00 pre, 43.00-120.00 post)")
for name, m in (("pre", pre), ("post", post)):
    q = np.percentile(D["Age_surgery_days"][m], [25, 75])
    print(f"   workbook {name}: IQR {q[0]:.2f}-{q[1]:.2f}, width {q[1] - q[0]:.2f}; SD {D['Age_surgery_days'][m].std(ddof=1):.2f}")

# ---------------------------------------------------------------------------------------------
print("\n3. Table 4: logistic regression of FI on the paper's covariates, fitted to the workbook")
print("   (numpy IRLS; CPB per 30 min, lactate per 1 mmol/L, as in the Table 4 labels)")
names = ["Cohort (post vs pre)", "STAT_high", "Single_ventricle", "CPB per 30 min", "Lactate per 1 mmol/L", "Preop_EN", "ECMO"]
paper_or = {"Cohort (post vs pre)": "0.48 (0.29-0.79) P 0.004", "STAT_high": "1.82 (1.07-3.15) P 0.028",
            "Single_ventricle": "1.56 (0.93-2.72) P 0.094", "CPB per 30 min": "1.19 (0.98-1.42) P 0.078",
            "Lactate per 1 mmol/L": "1.21 (1.02-1.46) P 0.031", "Preop_EN": "0.79 (0.46-1.36) P 0.392",
            "ECMO": "2.03 (0.87-5.41) P 0.111"}
X = np.column_stack([np.ones(len(rows)), D["Cohort"], D["STAT_high"], D["Single_ventricle"],
                     D["CPB_time_min"] / 30, D["Lactate_peak"], D["Preop_EN"], D["ECMO"]])
y = D["FI"]
beta = np.zeros(X.shape[1])
for _ in range(50):
    pr = 1 / (1 + np.exp(-X @ beta))
    W = pr * (1 - pr)
    cov = np.linalg.inv(X.T @ (X * W[:, None]))
    step = cov @ (X.T @ (y - pr))
    beta += step
    if np.abs(step).max() < 1e-10:
        break
se = np.sqrt(np.diag(np.linalg.inv(X.T @ (X * W[:, None]))))
for i, nme in enumerate(names, start=1):
    p = 2 * stats.norm.sf(abs(beta[i] / se[i]))
    lo, hi = np.exp(beta[i] - 1.96 * se[i]), np.exp(beta[i] + 1.96 * se[i])
    print(f"   {nme:<22} paper {paper_or[nme]:<28} workbook {np.exp(beta[i]):.2f} ({lo:.2f}-{hi:.2f}) P {fmt_p(p)}")

# ---------------------------------------------------------------------------------------------
print("\n4. Relationships between columns inside each cohort (Spearman)")
pairs_expected = [("Birth_weight_kg", "Surgery_weight_kg"), ("Surgery_weight_kg", "WAZ_admission"),
                  ("MV_days", "ICU_LOS_days"), ("CPB_time_min", "Lactate_peak"), ("Lactate_peak", "VIS"),
                  ("ECMO", "VIS"), ("Vomiting_count", "FI"), ("Elevated_GRV", "GRV_freq"),
                  ("Full_EN_day", "ICU_LOS_days"), ("Age_surgery_days", "Surgery_weight_kg")]
for a, b in pairs_expected:
    rr = [stats.spearmanr(D[a][m], D[b][m]) for m in (pre, post)]
    print(f"   {a} vs {b}: rho pre {rr[0].statistic:+.2f} (P {fmt_p(rr[0].pvalue)}), post {rr[1].statistic:+.2f} (P {fmt_p(rr[1].pvalue)})")
cols = [c for c in D if c not in ("ID", "Cohort")]
n_pairs = n_sig = 0
for i, a in enumerate(cols):
    for b in cols[i + 1:]:
        if {a, b} == {"FI", "EN_stop_days"}:
            continue
        for m in (pre, post):
            r = stats.spearmanr(D[a][m], D[b][m])
            n_pairs += 1
            n_sig += r.pvalue < 0.01
print(f"   all {len(cols)} columns, every pair inside each cohort (FI vs EN_stop_days left out): "
      f"{n_sig} of {n_pairs} tests have P < 0.01 (about {n_pairs * 0.01:.0f} expected by chance if all were independent)")

# ---------------------------------------------------------------------------------------------
print("\n5. Structure of the count columns")
fi, ens = D["FI"], D["EN_stop_days"]
print(f"   EN_stop_days is 0 in all {int((fi == 0).sum())} rows with FI = 0 and 1-4 in all {int((fi == 1).sum())} rows with FI = 1: "
      f"{bool(((ens == 0) == (fi == 0)).all())}")
print("   EN_stop_days among FI = 1 rows, value counts 1..4: " + ", ".join(str(int((ens[fi == 1] == k).sum())) for k in (1, 2, 3, 4)))
print("   rows ID 1..301 in order: " + str(bool((D["ID"] == np.arange(1, 302)).all())) +
      "; Cohort = 0 for rows 1-148 and 1 for rows 149-301: " + str(bool((coh == np.r_[np.zeros(148), np.ones(153)]).all())))

# ---------------------------------------------------------------------------------------------
print("\n6. Values piled up at a round lower or upper bound (count at the column's minimum / maximum)")
for c in ("Age_surgery_days", "Birth_weight_kg", "Surgery_weight_kg", "CPB_time_min", "VIS", "EN_start_hours",
          "Full_EN_day", "MV_days", "ICU_LOS_days", "Lactate_peak", "WAZ_admission", "Delta_WAZ"):
    v = D[c]
    print(f"   {c:<18} min {v.min():g} x{int((v == v.min()).sum())}, max {v.max():g} x{int((v == v.max()).sum())}")

# ---------------------------------------------------------------------------------------------
print("\n7. Supplementary Tables S1 and S2 (Datasheet1.pdf) against the workbook")
hi = (D["STAT_high"] == 1) | (D["Single_ventricle"] == 1)
print("   S1 high-risk (STAT 4-5 or single ventricle): paper n 62 | 65, FI 32 (51.61) | 22 (33.85)")
print(f"      workbook n {int((hi & pre).sum())} | {int((hi & post).sum())}, FI "
      f"{int((fi[hi & pre]).sum())} ({100 * fi[hi & pre].mean():.2f}) | {int((fi[hi & post]).sum())} ({100 * fi[hi & post].mean():.2f})")
early = D["EN_start_hours"] <= 24
print("   S2 FI rate, EN start <= 24 h: paper 39.29 | 21.43;  > 24 h: paper 44.64 | 27.81")
print(f"      workbook <= 24 h: {100 * fi[early & pre].mean():.2f} | {100 * fi[early & post].mean():.2f} "
      f"(n {int((early & pre).sum())} | {int((early & post).sum())});  > 24 h: "
      f"{100 * fi[~early & pre].mean():.2f} | {100 * fi[~early & post].mean():.2f} "
      f"(n {int((~early & pre).sum())} | {int((~early & post).sum())})")
rr_fi = fi[post].mean() / fi[pre].mean()
print(f"   Table 3 risk ratio for FI, post vs pre: paper 0.57; workbook {rr_fi:.2f} "
      f"({int(fi[post].sum())}/{int(post.sum())} vs {int(fi[pre].sum())}/{int(pre.sum())})")

# ---------------------------------------------------------------------------------------------
print("\n8. Column names used by the analysis script in Datasheet1.pdf (it loads 'CHD_EN_rawdata_301.xlsx')")
script_names = ["Age_surgery_days", "Birth_weight_kg", "Surgery_weight_kg", "WAZ_admission", "CPB_time_min",
                "Lactate_peak", "Sex", "STAT_high", "Single_ventricle", "NO_use", "ECMO", "Preop_EN", "FI", "Cohort",
                "Full_EN_day", "Vomiting_count", "Distension_count", "EN_stop_days", "Elevated_GRV", "MV_days",
                "ICU_LOS_days", "Delta_WAZ", "EN_start_hours"]
header = list(rows[0])
print(f"   {sum(n in header for n in script_names)} of {len(script_names)} names used by the script are headers of "
      f"table2_rawdata.csv; headers the script never uses: " + ", ".join(h for h in header if h not in script_names))
