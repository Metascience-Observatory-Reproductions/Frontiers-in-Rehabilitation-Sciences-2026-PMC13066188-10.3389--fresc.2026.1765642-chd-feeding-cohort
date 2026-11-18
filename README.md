# Reproducing data in "Impact of a unit-wide feeding tolerance management protocol on enteral feeding outcomes in infants with congenital heart disease: a pre–post quality improvement cohort study" with a random number generator

**Summary**

- The supplementary workbook `Table2.xlsx` (301 infants, 27 columns) is reproduced exactly by one
  seeded program: all **7,525 cells in its 25 non-identifier columns**, at the printed precision.
  The generator is NumPy's legacy `np.random.seed(42)`.
- The recipe is normal draws with a mean and SD per column (and per cohort for the outcome
  columns), 0/1 columns from uniform draws against a threshold, Poisson counts, and one `randint`.
  Nine columns are held at a round lower or upper bound (55 cells).
- The paper presents the data as routine clinical care and says nothing about simulation. Its
  supplementary analysis script loads this workbook as "CHD_EN_rawdata_301.xlsx".
- The workbook does not match the paper's own tables: for example feeding intolerance is 71/148
  and 34/153 in the workbook against 63/148 and 37/153 in Table 3.

## Paper

Xiao Y., Wang Y., Gao J., Gong H., Chen W., Cao X. "Impact of a unit-wide feeding tolerance
management protocol on enteral feeding outcomes in infants with congenital heart disease: a
pre–post quality improvement cohort study." *Frontiers in Rehabilitation Sciences* 2026; 7,
article 1765642. [doi:10.3389/fresc.2026.1765642](https://doi.org/10.3389/fresc.2026.1765642) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13066188).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The article lists three supplementary files: `Datasheet1.pdf`, `Table1.docx` and `Table2.xlsx`.
`Table2.xlsx` is one sheet of 301 rows, one per infant: rows 1–148 are `Cohort` 0
(pre-implementation, 2022) and rows 149–301 are `Cohort` 1 (post-implementation, 2023, n = 153).
`table2_rawdata.csv` is the sheet, transcribed.

What the paper says about the data:

- Methods, Study design: "All data were derived from routine clinical care within the Cardiac
  Intensive Care Unit of Hebei Children's Hospital".
- Methods, Data sources: "Data were extracted from multiple components of the hospital's clinical
  documentation system".
- Data availability statement: "The original contributions presented in the study are included in
  the article/Supplementary Material, further inquiries can be directed to the corresponding
  author/s."
- `Datasheet1.pdf` is a Python analysis script. Its header says "This script reproduces the main
  analyses reported in the manuscript" and it sets `DATA_PATH = "CHD_EN_rawdata_301.xlsx"`. All 23
  column names the script uses are headers of `Table2.xlsx`.
- The paper mentions no simulation, synthetic data or random number generation.

## Finding

Every cell of the 25 columns is reproduced by this program (`replay.py`, NumPy only):

```python
np.random.seed(42)                       # rows 1-148 pre, rows 149-301 post; every call has 301 values
sex      = np.random.rand(301) < 0.57
age      = np.random.normal(74, 20, 301)        # then held at >= 20 days
birth_wt = np.random.normal(3.06, 0.5, 301)     # >= 2.0 kg
surg_wt  = np.random.normal(4.13, 0.85, 301)    # held to 2.5-6.0 kg
waz      = np.random.normal(-1.1, 0.6, 301)
stat     = np.random.rand(301) < pre 0.40 / post 0.35
single_v = np.random.rand(301) > 0.85
cpb, lactate, vis = normal(100, 25) >= 40, normal(4.2, 0.6), normal(10, 5) >= 0
no_use, ecmo, preop_en = rand > 0.90, rand > 0.97, rand > 0.80
en_start = normal(28, 10, 148) ++ normal(25, 10, 153)   # >= 6 h; likewise girth, GRV
fi       = np.random.rand(301) > pre 0.57 / post 0.75
vomiting = poisson(2.0, 148) ++ poisson(1.2, 153);  distension = poisson(1.0, 148) ++ poisson(0.5, 153)
elev_grv = np.random.rand(301) > pre 0.61 / post 0.78
en_stop  = np.random.randint(1, 5, 301) * fi
# then full_EN_day, MV_days, ICU_LOS, delta_WAZ: normal per cohort (means 9/6, 4/3.5, 12/10.5, -0.22/-0.04)
```

- **Distributions.** The 14 continuous columns are normal draws rounded to the printed decimals
  (1 or 2). The pre and post means differ only for the 8 outcome columns (EN start, girth and
  residual frequency, full-EN day, ventilation, ICU stay, ΔWAZ); the baseline columns use the same
  mean and SD in both cohorts.
- **Stream.** One stream, drawn in the order above (the order is not the column order). Each 0/1
  and count column takes one block of draws. Stream positions are under Technical notes.
- **No derived columns.** `EN_stop_days` is 0 wherever `FI` is 0 and otherwise a uniform draw from
  1–4. No other column is computed from another.
- **Bounds.** 55 cells equal a round bound while their draw lies beyond it (for example 8 birth
  weights printed as 2.00 from draws of 1.73–1.98 kg). `replay.py` lists each one.
- **Thresholds.** The published 0/1 values fix each threshold only to an interval, which
  `replay.py` prints; the round value inside it is used.

```
pip install -r requirements.txt
python replay.py        # last line:
7525 of 7525 cells in the 25 generated columns reproduced (55 of them held at a bound); ID 301 of 301 and Cohort 301 of 301 as constructed.
```

The `rngdetect` screen's own findings cover 4,159 of these cells in 21 blocks; the rest come
from extending the recipe to the remaining columns.

## Published vs generated values

Selected rows and columns, built from `compare.csv` (generated values rounded as printed; ID 3's
surgery weight is a draw of 6.13 held at 6.00). `compare.csv` has all 25 columns × 301 rows.

<table>
<tr><th rowspan="2">ID</th><th colspan="2">Age_surgery_days</th><th colspan="2">Birth_weight_kg</th><th colspan="2">Surgery_weight_kg</th><th colspan="2">WAZ_admission</th><th colspan="2">CPB_time_min</th><th colspan="2">Lactate_peak</th><th colspan="2">EN_start_hours</th><th colspan="2">ICU_LOS_days</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>121.78</td><td>121.78</td><td>2.86</td><td>2.86</td><td>3.53</td><td>3.53</td><td>-1.52</td><td>-1.52</td><td>106.6</td><td>106.6</td><td>5.39</td><td>5.39</td><td>32.7</td><td>32.7</td><td>12.3</td><td>12.3</td></tr>
<tr><td>2</td><td>110.87</td><td>110.87</td><td>2.76</td><td>2.76</td><td>3.53</td><td>3.53</td><td>-0.45</td><td>-0.45</td><td>144.2</td><td>144.2</td><td>4.53</td><td>4.53</td><td>30.2</td><td>30.2</td><td>12.2</td><td>12.2</td></tr>
<tr><td>3</td><td>101.27</td><td>101.27</td><td>3.44</td><td>3.44</td><td>6</td><td>6.00</td><td>-0.18</td><td>-0.18</td><td>91</td><td>91.0</td><td>5.78</td><td>5.78</td><td>37</td><td>37.0</td><td>9.1</td><td>9.1</td></tr>
<tr><td>148</td><td>68.36</td><td>68.36</td><td>2.88</td><td>2.88</td><td>3.51</td><td>3.51</td><td>-0.76</td><td>-0.76</td><td>112.1</td><td>112.1</td><td>3.15</td><td>3.15</td><td>38.1</td><td>38.1</td><td>12.2</td><td>12.2</td></tr>
<tr><td>149</td><td>79.91</td><td>79.91</td><td>2.95</td><td>2.95</td><td>4.3</td><td>4.30</td><td>-0.74</td><td>-0.74</td><td>90.7</td><td>90.7</td><td>4.12</td><td>4.12</td><td>23.4</td><td>23.4</td><td>10.5</td><td>10.5</td></tr>
<tr><td>301</td><td>71.03</td><td>71.03</td><td>2.87</td><td>2.87</td><td>4.27</td><td>4.27</td><td>-1.15</td><td>-1.15</td><td>61.5</td><td>61.5</td><td>4.06</td><td>4.06</td><td>41.5</td><td>41.5</td><td>10.9</td><td>10.9</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The workbook's counts differ from the tables'.** Pre | post, paper then workbook:
   feeding intolerance (Table 3) 63 | 37 against 71 | 34; elevated gastric residuals (Table 5)
   58 | 34 against 47 | 26; single ventricle (Table 1) 36 | 36 against 24 | 19; male sex 84 | 89
   against 90 | 80; ECMO 4 | 5 against 8 | 2; preoperative feeding 121 | 126 against 29 | 24.
2. **Spreads differ.** Table 1's age IQR is 41–118 days pre, the workbook's 64.70–92.93. Peak
   lactate SD is 1.26 | 1.22 in Table 1 and 0.63 | 0.59 in the workbook. ΔWAZ SD is 0.38 | 0.32 in
   Table 6 and 0.10 | 0.10 in the workbook.
3. **Some table entries sit at the recipe's parameters, not the workbook's values.** The ΔWAZ
   means in Table 6 (−0.22, −0.04) are the recipe's means. Table 5's time to full EN medians (9, 6)
   are its means; the workbook's medians are 9.05 and 5.90. Table 3's FI rates (42.57%, 24.18%) lie
   near the recipe's 0.43 and 0.25, against 47.97% and 22.22% in the workbook. Other rows
   (e.g. Table 2 girth 1.32 | 1.88 against recipe means 1.2 | 1.6) match neither.
4. **Table 4's regression is not reproduced from the workbook.** A logistic regression of FI on the
   paper's covariates gives a cohort aOR of 0.30 (0.18–0.50), not 0.48; single ventricle 0.39
   (P = 0.021), not 1.56; peak lactate 0.70 (P = 0.096), not 1.21 (P = 0.031).
5. **The columns are independent of each other.** Within each cohort, birth weight and surgery
   weight have Spearman rho 0.09 | 0.05, ventilation days and ICU stay −0.06 | −0.09, CPB time and
   lactate −0.05 | 0.05. Across all pairs of the 25 columns, 6 of 598 within-cohort tests have
   P < 0.01 (about 6 expected for independent columns).
6. **Supplementary Tables S1 and S2 do not follow from the workbook.** High-risk strata are
   n = 62 | 65 in S1 and 73 | 62 in the workbook; FI in the EN ≤ 24 h subgroup is 39.29% | 21.43% in
   S2 and 51.11% | 18.39% in the workbook.
7. **Values pile up at bounds.** For example 11 full-EN days equal exactly 3, 8 birth weights
   exactly 2.00 kg, 5 surgery weights 6.00 kg and 5 VIS values 0, with none beyond.

## Not explained

- **Where Tables 1–6 come from.** They do not match the workbook (observations 1–4), and the paper
  reports quantities with no column in it: aortic cross-clamp time, hospital stay, WAZ at discharge,
  malnutrition, NEC, mortality, STAT in three categories. No other patient-level file is given.
- **The bounds.** That 55 cells equal a round bound while their draw lies beyond it fits clipping
  (`np.clip` or `max`/`min`). The data cannot show the code, and any upper bound that no draw
  reached cannot be seen.
- **Thresholds** are known only to the intervals `replay.py` prints (for example Elevated_GRV
  pre 0.606–0.6225: 0.61 is used, 0.62 also reproduces).
- **Mixed forms.** Sex and STAT_high are 1 below the threshold, the other 0/1 columns above it.
  The numbers fit either form with different thresholds; the choice is only a description.

## Open checks

- Whether the authors hold source records that match Tables 1–6. The authors and journal have not
  been contacted.
- The Kaplan–Meier, log-rank, hazard-ratio and negative-binomial results (Tables 5–6, Supplementary
  Figure 2) were not recomputed: the workbook has no event or censoring column.
- No earlier version of the work (thesis, preprint, conference paper) was searched for.
- `Table1.docx` (images of the supplementary figures) was fetched but not analysed.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## Technical notes

- NumPy's legacy `normal()` is the polar method: it makes normals in pairs and keeps the second of
  a pair for the next call. After an odd-length call the next `normal()` call spends that spare
  value first, so the first value of `EN_start_hours` (pre) is the spare from the `VIS` call. A
  per-column replay that starts at the next pair therefore misses that cell; the single program
  does not (the screen's kit claims 147 of 148 there).
- Uniform and Poisson calls take whole 53-bit doubles, so they do not disturb the pairing.
  `randint(1, 5, 301)` takes 301 single 32-bit words, an odd number, which is why the last four
  columns appear in the screen as word-shifted streams (`numpy_legacy:normal:even:w1`).
- Screen positions (normal draws, `normal:odd` stream): `Age_surgery_days` 232–532,
  `Birth_weight_kg` 533–833, `Surgery_weight_kg` 834–1134, `WAZ_admission` 1135–1435,
  `CPB_time_min` 1920–2220, `Lactate_peak` 2221–2521, `VIS` 2522–2822. The gaps hold the `Sex`
  draws before them and the `STAT_high` and `Single_ventricle` uniforms in between.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table2.xlsx [Sheet1], column 'WAZ_admission' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(-1.1, 0.6, 1436)` | — | 1135–1435 | 301 of 301 |
| F1B2 | Table2.xlsx [Sheet1], column 'Lactate_peak' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(4.2, 0.6, 2522)` | — | 2221–2521 | 301 of 301 |
| F1B3 | Table2.xlsx [Sheet1], column 'Age_surgery_days' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(74, 20, 533)` | — | 232–532 | 300 of 300 |
| F1B4 | Table2.xlsx [Sheet1], column 'CPB_time_min' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(100, 25, 2221)` | — | 1920–2220 | 297 of 297 |
| F1B5 | Table2.xlsx [Sheet1], column 'VIS' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(10, 5, 2823)` | — | 2522–2822 | 296 of 296 |
| F1B6 | Table2.xlsx [Sheet1], column 'Birth_weight_kg' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(3.06, 0.5, 834)` | — | 533–833 | 293 of 293 |
| F1B7 | Table2.xlsx [Sheet1], column 'Surgery_weight_kg' | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(4.13, 0.85, 1135)` | — | 834–1134 | 291 of 291 |
| F1B8 | Table2.xlsx [Sheet1], column 'Abdominal_girth_freq' | `np.random.seed(42)`, then `np.random.normal(1.6, 0.3, 4169)` | — | 4016–4168 | 153 of 153 |
| F1B9 | Table2.xlsx [Sheet1], column 'GRV_freq' | `np.random.seed(42)`, then `np.random.normal(1.4, 0.3, 4470)` | — | 4317–4469 | 153 of 153 |
| F1B10 | Table2.xlsx [Sheet1], column 'Delta_WAZ' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(-0.04, 0.1, 7284)` | — | 7131–7283 | 153 of 153 |
| F1B11 | Table2.xlsx [Sheet1], column 'MV_days' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(3.5, 1, 6682)` | — | 6529–6681 | 152 of 152 |
| F1B12 | Table2.xlsx [Sheet1], column 'ICU_LOS_days' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(10.5, 3, 6983)` | — | 6830–6982 | 149 of 149 |
| F1B13 | Table2.xlsx [Sheet1], column 'Abdominal_girth_freq' | `np.random.seed(42)`, then `np.random.normal(1.2, 0.3, 4016)` | — | 3868–4015 | 148 of 148 |
| F1B14 | Table2.xlsx [Sheet1], column 'GRV_freq' | `np.random.seed(42)`, then `np.random.normal(1, 0.3, 4317)` | — | 4169–4316 | 148 of 148 |
| F1B15 | Table2.xlsx [Sheet1], column 'Full_EN_day' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(9, 2, 6228)` | — | 6080–6227 | 148 of 148 |
| F1B16 | Table2.xlsx [Sheet1], column 'Delta_WAZ' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(-0.22, 0.1, 7131)` | — | 6983–7130 | 148 of 148 |
| F1B17 | Table2.xlsx [Sheet1], column 'EN_start_hours' | `np.random.seed(42)`, then `np.random.normal(28, 10, 3715)` | — | 3568–3714 | 147 of 147 |
| F1B18 | Table2.xlsx [Sheet1], column 'EN_start_hours' | `np.random.seed(42)`, then `np.random.normal(25, 10, 3868)` | — | 3715–3867 | 147 of 147 |
| F1B19 | Table2.xlsx [Sheet1], column 'MV_days' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(4, 1, 6529)` | — | 6381–6528 | 146 of 146 |
| F1B20 | Table2.xlsx [Sheet1], column 'ICU_LOS_days' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(12, 3, 6830)` | — | 6682–6829 | 146 of 146 |
| F1B21 | Table2.xlsx [Sheet1], column 'Full_EN_day' | `np.random.seed(42)`, then `np.random.randint(0, 2**16)`, then `np.random.normal(6, 2, 6381)` | — | 6228–6380 | 142 of 142 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `table2_rawdata.csv` | the supplementary workbook `Table2.xlsx`, transcribed (301 rows, 27 columns) |
| `replay.py` | regenerates the 25 columns with NumPy and compares every cell; exits non-zero on any mismatch |
| `checks.py` | compares the workbook with the paper's tables, fits Table 4's regression, checks dependence between columns |
| `compare.csv` | published, generated (the generator's exact output, after any bound) and diff (published − generated) for each column, written by `replay.py` |
| `requirements.txt` | `numpy`, `scipy` |
| `sources/` | the article XML and PDF, `Table2.xlsx`, `Datasheet1.pdf`, `Table1.docx`; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "The author(s) declared that financial support was received for this work and/or its publication. This study was supported by the Medical Science Research Project of Hebei Province under the project entitled “Research on Nursing Strategies for Perioperative Enteral Nutrition Intolerance in Children with Congenital Heart Disease” (Grant No. 20240756)."
