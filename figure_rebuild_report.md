# Figure rebuild report — period main model, R8 numbering (v1.2)

Rebuild of the manuscript figure set after two changes: the main model moved
from a linear year term to the period specification (linear year term + coded
period categories {2015, 2016, 2017+}), and the main-text figure order was
renumbered when the coding-breakdown section moved to 4.1.

Environment: Python 3.12.16, numpy 2.5.4, pandas 3.0.1, scipy 1.18.1,
matplotlib 3.11.2, Pillow 12.3.0, pyarrow 26.0.0, FreeType 2.14.3 — the pins in
`requirements.txt` / `requirements-figures.txt`. All renders used
`BIRDSTRIKE_YEAR_SPEC=period`.

**Round 3.** The second delivery (`period_outputs/`, 61 MB) supplied the audit,
reference-comparison and bootstrap results the first distribution lacked.
Fourteen of nineteen figures now render from period results, up from nine;
Fig. 4 became complete and Figs. 6, S5, S6 and S7 were added. Five remain
blocked on inputs that are still absent.

**Round 4.** `repo_period.tar.gz` v2 replaced two data files whose
`relative_sim_*` columns had been filled with the absolute max-statistic
family. Fig. 5 was re-exported with footer 0.9891–1.7052.

**Round 5.** `repo_period.tar.gz` v4 corrected those two files again: the
round-4 values had been computed from the superseded source. The relative
family's actual generator is the `documentation_partition` component's
`relative_airport_simultaneous.csv`. **Fig. 5 re-exported once more**, footer
now **1.0017–1.6837**. Fig. 3 was re-run and is byte-identical to the shipped
asset. **Fig. 7 then failed its own assertion** and could not be re-exported.
Section 6 is rewritten and carries two explicit retractions.

**Round 6 (this version).** The author resolved Fig. 7: JFK keeps the B + C
assignment, and the divergence between the two reference families is stated
explicitly rather than smoothed over, because that divergence is itself an
instance of the paper's thesis that the choice of reference changes the
conclusion. **Fig. 7 re-exported**; it is the last figure to leave
`needs author decision`, so `figure_correspondence.csv` now reads 14
regenerated and 5 carried forward, with none pending. No other figure was
touched — verified by hashing every asset before and after. Section 6 gains a
resolution subsection; sections 4 and 5 are updated.

### Three findings the author asked to keep on the record

1. **JFK is no longer flagged under the period fit.** Its conditional 99.8%
   count range moves 27–64 → 28–66, so the observed 65 now falls inside. Under
   the linear fit JFK was the only flagged target airport. Any §4.3 wording to
   the effect that JFK is the one flagged target must be rechecked. Details in
   section 5, Fig. 4.
1b. **JFK's relative comparison was already Holm-significant under the linear
   fit** (p = 0.0337; period 0.0297). The period change is that the
   simultaneous interval moves from containing 1 to excluding 1, which makes
   the p-value and the interval agree for the first time. Write this as
   improved internal consistency, never as a significance flip. Section 6.
2. **Figs. S5 and S6 rest on four tables reconstructed here, not delivered**,
   and the script re-derives those same quantities with the same formulas before
   asserting agreement — for those four tables the check is self-confirming and
   proves nothing. Section 3.
3. **Fig. S2 is one file short.** It needs `national_calibration_deciles.csv`
   (20 rows, 2 families × 10 deciles); the bundled `diagnostic_calibration.csv`
   is a 6-row summary and cannot substitute. Section 5.

---

## 1. What the two deliveries did and did not contain

The first distribution refreshed only 11 study-level tables; everything else
was still the v1.1 linear fit. The second delivery closed most of that gap.

| Need | Round 2 | Round 3 |
|---|---|---|
| Target 99.8% count ranges (Fig. 4B) | absent | `out_audit/target_funnel_limit_audit.csv` |
| Five-reference paired profiles (Fig. 6) | absent | `out_refcmp/paired_profiles.csv`, `paired_set_comparisons.csv` |
| Funnel limit audit + width sensitivity + overlap (Fig. S7) | absent | `out_audit/` (4 files) |
| Development bootstrap (Fig. S5) | absent | `out_intervals/` (3 files) |
| Event-level cohort and predictions | absent | `analysis_events.parquet`, 47 spatial/temporal prediction parquets + `simple_predictions.parquet` |
| National calibration deciles (Fig. S2) | absent | **still absent** |
| Partial-pooling ranks (Fig. S4) | absent | **still absent** |
| Near-report and private coding tables (Fig. S9) | absent | **still absent** |
| Basemap and airport geography (Fig. S1) | absent | **still absent** |

Consistency checks on the new delivery: `analysis_events.parquet` matches the
stated SHA-256; `out_audit/national_funnel_summary.csv` is byte-identical to the
`national_summary.csv` already in the repo; the new per-airport profiles agree
with the repo's to 4.4 × 10⁻¹⁶; `funnel_dispersion_factors.csv` gives
φ = 1.670401 for glmm_EBL, the period value. `spatial_5_hgb_EL` is absent as
documented (calibrator non-convergence), so 47 prediction parquets, not 48.

`target_funnel_limit_audit.csv` has exactly the column layout of
`target_control_ranges.csv`, so Fig. 4B needed a rename, not a derivation.

---

## 2. Figure renumbering to the R8 order

| R8 | content | previous number | script stem now |
|---|---|---|---|
| 1 | study design | 1 | `fig01_study_design` |
| 2 | reporting signals | 2 | `fig02_reporting_signals` |
| **3** | **damage extent** | 5 (v1.0) / 6 (v1.1) | `fig03_damage_extent` |
| **4** | **national profiles** | 2 (v1.0) / 3 (v1.1) | `fig04_national_profiles` |
| **5** | **airport comparisons** | 3 (v1.0) / 4 (v1.1) | `fig05_airport_comparisons` |
| **6** | **paired profiles & overlap** | 4 (v1.0) / 5 (v1.1) | `fig06_paired_profiles_and_overlap` |
| 7 | review protocol | 6 (v1.0) / 7 (v1.1) | `fig07_review_protocol` |

Supplementary figures keep S1–S11. The scripts had still been emitting v1.0
stems (`figS04` for S3, `figS05` for S4, …), which is why the v1.1 assets had to
be renamed by hand after every run; those are corrected too, so a run now writes
the shipped filename directly.

`renumber_figures_r8.py` does this. The main-figure map is a permutation with
cycles — 3→5 and 5→3 live in the same file — so a sequential pass in any
order, descending included, would overwrite a stem before it had been read.
Every file is therefore rewritten in **one simultaneous pass**: a single
alternation matches all old stems at once and each match is mapped from the
original text, so no intermediate state exists in which two figures share a
name. The printed map is ordered highest source number first.

Two v1.0 panels that were retired in v1.1 held numbers that now belong to other
figures, so they are renamed out of the numbering rather than shifted:
`figS03_report_volume_calibration` and `figS09_coding_diagnostics` become
`retired_v1_0_*`.

Three file groups are deliberately **not** renumbered: `manifest_sha256.csv`,
`verification/` and the per-component `figure_mapping.json`. Each pairs a
v1.0/v1.1 stem with the SHA-256 of the file produced at that time; rewriting the
names would make `verify_manifest.py` fail and would falsify the record. The
authoritative map for the current release is the root
`figure_correspondence.csv`.

After renumbering, the stems emitted across all plotting scripts are
`fig01`–`fig07` and `figS01`–`figS11`: contiguous, no gap, no duplicate.

---

## 3. Four reconstructed tables — read this before trusting Fig. S6

`draw_local_uncertainty.py` loads eight inputs and draws S5 and S6 in one run,
verifying all eight before drawing either. Four were not delivered:

| Table | Status |
|---|---|
| `primary_joint_intervals.csv` | row subset of the delivered `local_absolute_intervals.csv` (scope `joint_iid_year`) |
| `local_annual_predictions.csv` | per airport-year: reports, damage, 100·mean(p_calibrated), 100·mean(damage_binary) |
| `leave_one_year_out.csv` | per airport and omitted year over retained rows: n, damage, 100·(E−O)/n, O/E |
| `leave_one_year_out_summary.csv` | per airport: min/max of `bias_pp` and `oe` |

The last three are deterministic functions of the delivered
`temporal_0_glmm_EBL_predictions.parquet`, computed with the formulas the script
itself documents; `build_period_supplement_inputs.py` writes them. The values
have no free parameters, and the eleven annual slices repartition the 5,936
target reports with 309 damage outcomes exactly.

**The caveat:** the script re-derives these same quantities and asserts
agreement to 1e-10. For these four tables that check now compares a value
against itself, so it proves nothing. The reported maxima
(`maximum_deletion_error` 4.4e-16, `maximum_annual_error` 1.8e-15) are
round-off, not evidence. The independent cross-check the delivered files would
have provided is absent — Fig. S6 in particular rests entirely on the
reconstruction. Everything the delivered files do cover (the 160 interval rows,
320 endpoints, and all five bootstrap scopes) is still checked genuinely:
`maximum_saved_quantile_error` 3.6e-15 against the delivered
`local_bootstrap_values.parquet`.

Supplying the four tables from the original run would restore the check.

---

## 4. Assertion parameterisation

Scripts that pinned results to v1.1 constants now resolve them through
`year_spec.py`, selected by `BIRDSTRIKE_YEAR_SPEC` (default `linear`):

* **`linear`** returns the literal v1.1 constant, none of them edited, so a v1.1
  checkout still verifies byte-for-byte.
* **`period`** reads the value out of a bundled period result file at call time;
  no period constant is typed in anywhere.
* A key whose period file is absent raises `ExpectationUnavailable` naming it.

All 24 keys now resolve under both specifications — the three bootstrap keys
that raised in round 2 are satisfied by the delivered `bootstrap_summary.json`
(attempts 500, successful 498, failures **[275, 291]**; the linear branch still
returns [224, 336]).

New in round 6: an expectation may be **a value or a zero-argument callable**,
resolved as `chosen() if callable(chosen) else chosen`. That lets a key read
from a result file on *either* branch, not only on `period` — which is what the
two Fig. 7 interval checks need, since their linear values also have to come
from files rather than being typed in. The two new keys are
`review.absolute_interval_contains_one` and
`review.relative_interval_contains_one`; both are callables on both branches.

New this round: `year_spec.input_path(component_dir)` returns a resolver that
prefers `<component>/inputs_period/` under `period` and falls back to `inputs/`
per file, so a component only needs a period copy of the tables that moved.

### Edits by file and post-edit line number

| File | Line | Change |
|---|---|---|
| `components/national_profile_figures/plot_national_profiles.py` | 14 | `import year_spec` |
| | 28 | `IN=year_spec.input_path(HERE)`; the three reads and the visual-guide write now route through it |
| | 31–34 | resolve `NALL`, `NHI`, `NFLAG`, `NPOS`, `NZER` |
| | 35–36 | `len(n)==1375`, `len(hi)==144`, `len(flag)==6` → the resolved names |
| | 72, 91, 99–100 | footer and panel texts → f-strings on the resolved counts |
| | 80 | `len(pos)==773 and len(zer)==602` → `NPOS`/`NZER` |
| | 105 | print renumbered: "Exported Figure 4 and Figure S3 …" |
| `components/airport_review_figures/plot_airport_comparisons.py` | 15 | `import year_spec` |
| | 79 | footer JFK relative simultaneous → `targets.jfk_relative_simultaneous_text` |
| | 90 | `sum(obs)==309`, `np.isclose(sum(exp),275.6398606949824)` → `targets.pooled_observed` / `targets.pooled_expected` |
| `components/airport_review_figures/plot_review_workflow.py` | 12, 19–20 | `import year_spec`; `MQ` from `extent.jfk_undetermined_observed`; assertion and rendered text use it |
| | 21–32 | the two blanket interval assertions become per-family tests against `review.absolute_interval_contains_one` / `review.relative_interval_contains_one`, and `DIVERGE=(ABS1!=REL1)` |
| | 39 | `DB`/`DF` layout growth, conditioned on `DIVERGE` |
| | 65–66, 70 | branch-C criterion text selected by `DIVERGE` and bound into the branch list; the A and B rows are untouched |
| | 80–90 | footer: four statement lines when the families diverge, the single v1.1 line when they do not |
| `components/reference_comparison/plot_reference_comparison.py` | 14 | `import year_spec` |
| | 23–24 | resolve `NPAIR`, `RHO`, `NDIFF` |
| | 25, 27, 28 | `len(d)==144`, `spearman==0.9878`, `different_top==4` → the resolved names |
| | 40 | panel-A annotation → f-string on `NPAIR`, `RHO` |
| | 58 | print renumbered: "Figure 6 exported …" |
| `components/graphical_abstract/plot_graphical_abstract.py` | 9, 22, 68, 75 | `import year_spec`; `counts==[6,2]` and `==1375` → resolved; pooled-interval label and the two extent labels → f-strings |
| `components/supplement_figures/draw_local_uncertainty.py` | 10, 35 | `import year_spec`; `successful`/`attempts`/`failures` → `bootstrap.*` |
| `components/supplement_figures/draw_reference_overlap.py` | 11, 27, 31, 32 | `import year_spec`; airport counts and `46167`/`3096`/`602` → resolved |

`draw_reference_overlap.py` line 34 — `assert np.array_equal(flag, q.conditional_flag_998)`
— is deliberately untouched: it compares a recomputation against the stored
column of the *same* file, so it is self-consistent under either specification.
It passed on the period audit.

### Both branches verified

| Check | Result |
|---|---|
| `year_spec.py` under `linear` | all 24 keys return the v1.1 values |
| `year_spec.py` under `period` | all 24 resolve from delivered result files |
| Fig. 7's two interval keys under `linear` | absolute [0.9651, 2.1811] → contains 1; relative [0.9979, 1.6786] → contains 1 — the v1.1 pair |
| Fig. 7's two interval keys under `period` | absolute [0.9361, 2.1567] → contains 1; relative [1.0017, 1.6837] → **does not** |
| `plot_review_workflow.py` emission with `DIVERGE=False` | branch-C text, footer tuples and all four geometry constants compare equal to the pre-edit script — the linear render is unchanged |
| Graphical abstract, no env var, original `inputs.json` | flags **6**, pooled O/E **1.1210** [0.9112, 1.3122], label "0.91–1.31" — v1.1 reproduced exactly |
| Same script under `period` | flags **5**, pooled O/E **1.0941** [0.8821, 1.2864], label "0.88–1.29" |
| `plot_national_profiles.py` forced to `linear` against period inputs | fails at the flag-count assertion, as designed |
| `figS08` under `linear` vs `period` | byte-identical TIFF |

---

## 5. Figures

600 dpi LZW TIFF plus a PNG preview, in `figure_assets_v1.2/`. "Pixels changed"
compares against the v1.1 asset with the **same content** (not the same number),
at a per-channel threshold of 8/255.

### Regenerated under period — 14

| R8 | asset | vs v1.1 | Visible difference |
|---|---|---|---|
| 2 | `fig02_reporting_signals` | 1.01% | Geographic 1–2-report gap 10.31 → 10.32 pp, temporal 5.69 → **6.05** pp, with matching whiskers. C–D unchanged. |
| 3 | `fig03_damage_extent` | 0.63% | Expected bar 206.4/69.3 → **211.5/70.9**; pooled subtype O/E 1.22/0.82 → **1.19/0.80**; JFK M? 1.73 → 1.69 (simultaneous 0.920–2.541 → 0.898–2.490). |
| 4 | `fig04_national_profiles` | 1.77% | **Panel A five flag rings, not six. Panel B now period: JFK O/E 1.4508 → 1.4209 and its exact 99.8% range 27–64 → 28–66, so JFK's observed 65 now falls inside and the ring disappears** — under the linear fit JFK was the only flagged target. E rises at all eight airports; no other flag changes, and the 95% flag count stays 1. |
| 5 | `fig05_airport_comparisons` | 0.78% | Pooled diamond 1.1210 → 1.0941 with interval 0.9112–1.3122 → 0.8821–1.2864; all eight rows shift; footer 0.9979–1.6786 (R5) → **1.0017–1.6837**. Panel B's simultaneous bars come from the relative family (`relative_airport_simultaneous.csv`, critical 2.888416); panel A's from the absolute family (`max_stat_*`, critical 2.907823). Re-exported in rounds 4 and 5 — see section 6. |
| 6 | `fig06_paired_profiles_and_overlap` | 0.89% | **Now period.** Panel A annotation Spearman 0.9878 → **0.9875**, and top-decile disagreements 4 → **6** (six open squares). Panel B: every reference now carries 5 conditional flags (H-EBL had 6), so the H-EBL pair Jaccards fall — H-EBL/G-EBL 0.571 → **0.429**. |
| 7 | `fig07_review_protocol` | not comparable | **Re-exported in round 6 after the author decision; content and canvas both change.** The canvas grows 422.4 → 471.4 pt (3900×3520 → 3900×3928 px), so no pixel comparison is defined. Branch C's criterion now names the national-reference family; the footer replaces "both primary airport intervals include 1" with the two families stated separately and a line on what to do when they disagree. JFK is still 58 M? reports and still B + C. |
| S3 | `figS03_complete_national_profiles` | 1.22% | Panel A five rings; panel B conditional bar 6 → **5**. Widened bars (2/1/1) unchanged. |
| S5 | `figS05_local_uncertainty_sources` | 2.97% | **Now period.** All five interval procedures redrawn on the period bootstrap (498 of 500 fits; failures [275, 291]). |
| S6 | `figS06_annual_deletion_influence` | 4.04% | **Now period**, but from reconstructed inputs — see section 3. JFK deletion O/E range 1.3534–1.5109. |
| S7 | `figS07_reference_limit_overlap` | 1.48% | **Now period.** Panel A diagonal reads k = 5 for every reference (H-EBL was 6); H-EBL/G-EBL overlap 3/7 = **0.429**. Panels C–D unchanged at 1/1. |
| S8 | `figS08_coding_losses` | 0.00% | None; re-rendered to confirm the inputs are year-specification independent. |
| S10 | `figS10_national_landscape` | 0.00% | None. |
| S11 | `figS11_additional_landscape` | 0.00% | None. |
| GA | `graphical_abstract` | no v1.1 asset | Flags 6 → 5; pooled O/E 1.12 → 1.09, interval 0.91–1.31 → 0.88–1.29; subtype O/E 1.19/0.80; Pearson 1.78 → 1.77. |

All eight strict panel-alignment audits returned `PASS`, 0 fail and 0 warn; the
Fig. 7 geometry self-check passed.

### Still carried forward from v1.1 — 5

| R8 | Why |
|---|---|
| **1** `fig01_study_design` | Design counts (52,103 eligible reports, the train/calibration/test split) do not depend on the year specification, so no update is due. Its cohort parquet is still not bundled. |
| **S1** `figS01_airport_distribution` | Absent: `map_airports.csv`, `airport_summary.csv`, `ne_50m_admin_1_states_provinces.zip`, `multiscale_variation.csv`. |
| **S2** `figS02_calibration_and_composition` | Absent: `national_calibration_deciles.csv`. The script needs the 20-row (2 families × 10 deciles) table with `n`, `damage`, `observed`, `predicted`, `low`, `high`; the bundled `diagnostic_calibration.csv` holds only 6 summary rows (calibration-in-large, joint intercept, joint slope per family) and cannot substitute. The funnel inputs this figure also needs **were** delivered, so this one file unblocks it. |
| **S4** `figS04_conditional_airport_ranks` | Absent: `airport_partial_pooling.csv`, `partial_pooling_fit.json`. Drawn by the same script as S2, after it. |
| **S9** `figS09_annual_reporting` | Absent: `near_reports.parquet`, `coding_target_predictions_private.parquet`, `airport_year_audit.csv`, `airport_year_quality.csv`, `annual_coding_composition.csv`. `analysis_events.parquet` was delivered but is one of eight inputs. |

---

## 6. Provenance of the simultaneous interval columns — corrected twice

`airport_comparisons.csv` carries `absolute_sim_low/high` and
`relative_sim_low/high`. Both are **released component output**; neither is
recomputed here. The round-3 report got the absolute family right and the
relative family wrong twice over, so the full account is set out here.

| Family | Centre | Critical (period) | JFK period | Source file | Component |
|---|---|---|---|---|---|
| absolute | O/E 1.4209 | 2.907823 | 0.9361–2.1567 | `target_simultaneous_relative.csv`, `max_stat_low/high` | `profiling_models` / `profile_airports.py` |
| relative | ratio 1.2987 | 2.888416 | **1.0017–1.6837** | `relative_airport_simultaneous.csv`, `simultaneous_low/high` | `documentation_partition` |

Both use `centering = fitted_estimate`; the `bootstrap_mean` rows are the
sensitivity variant (relative critical 2.820539). Reconstructing
exp(log(estimate) ± critical × log_sd) from the relative source reproduces its
own limits to 4.4 × 10⁻¹⁶, and the file's `simultaneous_low/high` match
`airport_comparisons.csv` exactly.

**The naming trap, which is the actual v1.2 gap.** Two files hold
max-statistic limits for two different families under two different column
names — `max_stat_*` against `simultaneous_*` — and nothing in the release
records which file feeds which column of `airport_comparisons.csv`. That
absence is what let the absolute family be written into the relative columns in
an earlier data drop and survive a consistency check, because the duplicated
values were internally consistent. The fix is a projection script that binds
each source explicitly to its target columns, not a rename of one of them.

**Retraction.** The round-3 report concluded that the two families were the
same quantity; the v4 report then concluded that the relative family had no
generator. Both are withdrawn. The relative family is produced by
`documentation_partition`, and the round-3 footer (0.9361–2.1567) and the v4
footer (0.9891–1.7052) were both wrong — the first because the delivered file
carried the absolute family in the relative columns, the second because it was
computed from that same superseded file. The correct value is
**1.0017–1.6837**, and Fig. 5 now carries it.

### What the change does and does not mean

The R5 original, read from the untouched linear
`relative_airport_simultaneous.csv`, is 0.9979–1.6786 with Holm p 0.0337
(0.0329 under bootstrap-mean centring). The period values are 1.0017–1.6837
with Holm p 0.0297 (0.0273).

* **JFK's relative comparison was already Holm-significant under the linear
  fit** (0.0337 < 0.05). The period p of 0.0297 is slightly lower. There is no
  significance flip, and nothing in the manuscript should say the comparison
  becomes significant under the period model.
* What changes is that the **simultaneous interval moves from containing 1 to
  excluding 1**.
* The right reading is **improved internal consistency**: R5 had the awkward
  combination of Holm p < 0.05 with a simultaneous interval covering 1, and
  under the period fit the p-value and the interval point the same way for the
  first time. Write it as a consistency gain, not as a new result.

### Consequence for Fig. 7, and how round 6 resolved it

`plot_review_workflow.py` asserted that *both* JFK simultaneous intervals
contain 1. Under the period fit the relative one does not, so the script
stopped and Fig. 7 could not be re-exported. Two things in the figure
disagreed with the data: the footer, `JFK: B + C — 58 M? reports; both primary
airport intervals include 1`, and the C-branch criterion, "simultaneous
intervals include 1, or sensitivity checks change the interpretation", which is
what puts JFK in B + C in the first place. Both are editorial calls about the
workflow the figure proposes, so neither was decided here.

**The author's decision (round 6): JFK keeps B + C, and the divergence is
stated rather than resolved.** The reasoning is that the two families disagreeing
*is* an instance of the paper's own thesis — the choice of reference changes
the conclusion — so the figure should show it rather than present a single
verdict. Four things changed.

**1 — The assertion now tests each family separately, from files on both
branches.** Two `year_spec` keys were added,
`review.absolute_interval_contains_one` and
`review.relative_interval_contains_one`. Neither branch contains a typed-in
boolean: the `linear` branch reads
`components/evidence_replay/inputs/target_comparisons.csv` and
`components/documentation_evidence/inputs/relative_airport_simultaneous.csv`
(the untouched v1.1 tables), the `period` branch reads
`components/airport_review_figures/inputs_period/airport_comparisons.csv`, and
each key returns whether its own interval covers 1.

| Branch | Absolute (vs national reference) | Relative (vs eight-airport pool) |
|---|---|---|
| `linear` | [0.9651, 2.1811] → contains 1 | [0.9979, 1.6786] → contains 1 |
| `period` | [0.9361, 2.1567] → contains 1 | [1.0017, 1.6837] → **excludes 1** |

So the linear branch still expects the v1.1 pair and the v1.1 figure still
verifies; the period branch expects the split.

**2 — Branch C's criterion is narrowed to the absolute family.** It read
"simultaneous intervals include 1, or sensitivity checks change the
interpretation" and now reads "the simultaneous interval against the national
reference includes 1, or sensitivity checks change the interpretation". That is
the criterion JFK actually meets, and naming the reference is what keeps the
B + C assignment defensible now that the families differ. **Branch B's criterion
is unchanged**, as instructed — it turns on extent being unresolved, which the
58 M? reports still satisfy regardless of either interval.

**3 — The footer states the two families separately.** In place of one line
claiming both intervals include 1, there are now four:

> JFK: B + C — 58 M? reports; the two reference families disagree, so both are recorded.
> National reference: the simultaneous interval includes 1 and the conditional 99.8% count limits do not flag.
> Eight-airport pool: the simultaneous interval excludes 1.
> Where the two families disagree, record both rather than choosing one.

The third and fourth lines are split so that every line clears the **8.2 pt
floor** the figure's own geometry record declares. At 8.2 pt a single combined
line measures 485.5 pt against a 468 pt canvas and would overflow; split, the
widest footer line (`label-JFK-national`) is 365.0 pt wide with its right edge
at 416.5 pt, so 51.5 pt of margin remains. The right-most label on the canvas is
not in the footer at all — it is `label-C-condition`, edge 426.4 pt, margin
41.6 pt. The
fourth line is the divergence rule the author left to discretion; it introduces
no number.

**4 — The extra material appears only when the data diverge.** `DIVERGE` is
`ABS1 != REL1` — derived from the two file-read booleans, not from the
specification name. When it is false the branch cards keep their v1.1 height,
branch C keeps its v1.1 five-line criterion, and the footer collapses back to
the single v1.1 line. The emitted branch-C text, footer tuples and all four
geometry constants were compared against the pre-edit script with `DIVERGE`
forced false and are equal, so **the linear render is unchanged**.

The canvas grows 422.4 → 471.4 pt (branch cards +10 pt for the sixth criterion
line, footer +39 pt), giving a 3900×3928 px asset where v1.1 was 3900×3520. The
geometry self-check passes: 21 labels, none overlapping, each inside its box
with the 3 pt margin, and a bottom margin of 10.398 pt — identical to v1.1's,
since the growth was placed so the closing note keeps its original spacing. Fig. 7
is now `regenerated` in `figure_correspondence.csv`, which leaves no figure
pending an author decision.

One caveat on the record: `font_floor_pt` is **written into the geometry record
but never asserted** by the script. Keeping the new lines at 8.2 pt was a choice
to keep that record true — a 7.6 pt footer would have fitted on one line and
passed every check the script performs while making its own declared floor
false. A future version should assert the floor rather than merely record it.

## 7. Two caveats for the submission package

**Typeface.** Scripts whose font stack starts with `Arial` do not reproduce the
v1.1 assets byte-for-byte here even where content is unchanged: Fig. 7 differs
by 1.85% of pixels with no content change, spread over 1,180 of 3,520 rows — the
signature of text rasterisation. Removing Arial from the stack drops it to
0.40%, so the v1.1 assets were produced with a different Arial than the one
resolved on this machine. Figures whose stack starts with DejaVu Sans (S8, S10,
S11) reproduce byte-exactly, confirming matplotlib and FreeType match. Content
is correct throughout; byte-level reproduction needs the original font
environment.

**Alpha channel.** Most TIFFs are RGBA because matplotlib's TIFF writer keeps an
alpha channel; the two landscape figures are RGB because their script flattens
through Pillow first. All are 600 dpi with LZW (compression tag 5), as at
original submission, and the backgrounds are opaque white so flattening is
lossless. Elsevier's artwork check flags alpha channels, so converting before
upload is worth doing.

---

## 8. Table S22 and the supplementary-table renumbering

`supporting_tables_v1.2/table_S22_year_specification_sensitivity.csv`, built by
`build_table_s22.py`: six rows (three specifications × two evaluations), eleven
quantity columns. **24 of 66 quantity cells are populated; 42 read
`not retained`**, each with its reason in the matching `*_source` column.

* **period** — complete: Brier / log loss / AUC / national O/E from
  `national_performance.csv`; pooled target O/E 1.0941 [0.8821, 1.2864]; JFK O/E
  1.4209, simultaneous 0.9361–2.1567; 5 conditional 99.8% flags.
* **linear** — target-level quantities from the retained v1.1 projections:
  pooled 1.1210 [0.9112, 1.3122]; JFK 1.4508, simultaneous 0.9651–2.1811;
  6 flags. The v1.1 `national_performance.csv` was not retained, so Brier,
  log loss, AUC and national O/E are unavailable.
* **categorical** — not fitted in this release; no result file exists.
* **2015–2017 annual gaps** — `not retained` for all three. No bundled table
  reports a national damage calibration gap by incident year.

This is unchanged from round 2: the second delivery contains no
linear-specification performance table and no categorical fit.

`renumber_supplementary_tables.py` shifted the old S22–S30 to S23–S31
(descending, so no label was written onto an occupied slot) and inserted the new
S22. `record_index.json` holds 31 contiguous entries S1–S31; 34 files had prose
references rewritten. `SRC-S` identifiers are source-record locators, not table
numbers, and were left alone.

---

## 9. Final consistency checks

| Check | Result |
|---|---|
| Every asset in `figure_correspondence.csv` exists, SHA-256 matches disk | pass, TIFF and PNG, all 19 rows |
| Main-text figures | 1–7, contiguous, no duplicate, no gap |
| Supplementary figures | S1–S11, contiguous, no duplicate, no gap |
| Duplicate asset filenames | none |
| Stems emitted across all plotting scripts | `fig01`–`fig07`, `figS01`–`figS11` |
| Panel-alignment audits | 8 of 8 `PASS`, 0 fail, 0 warn |
| TIFF specification | all 600 dpi, LZW (tag 5) |
| All 19 figures accounted for exactly once | 14 regenerated + 5 carried forward |

---

## 10. Files produced or changed

**New this round**

| Path | Purpose |
|---|---|
| `build_period_supplement_inputs.py` | stages the delivered period outputs as component inputs and reconstructs the four tables of section 3 |
| `renumber_figures_r8.py` | R8 renumbering of stems and cross-references (`--dry-run`) |
| `components/national_profile_figures/inputs_period/target_control_ranges.csv` | Fig. 4B |
| `components/reference_comparison/inputs_period/` + `figure_inputs.period.json` | Fig. 6 |
| `components/supplement_figures/inputs_period/` (11 delivered + 4 reconstructed) | Figs. S5, S6, S7 |
| `components/supplement_figures/{local_uncertainty,reference_overlap}_inputs.period.json` | bindings |

**Carried over from round 2**: `year_spec.py` (extended with `input_path` and
three Fig. 6 keys), `build_period_figure_inputs.py`, `build_table_s22.py`,
`renumber_supplementary_tables.py`, the `inputs_period/` directories and period
configs for `airport_review_figures`, `graphical_abstract` and
`reporting_signals`.

**Modified**

| Path | Change |
|---|---|
| 6 plotting scripts | year-spec parameterisation (section 4) |
| 10 plotting scripts | R8 stem renumbering (section 2) |
| `figure_correspondence.csv` | rebuilt on R8 numbering: TIFF and PNG path + SHA-256, entry point, config, `year_spec`, `status`, `note` per figure |
| `components/airport_review_figures/inputs/airport_comparisons.csv`, `supporting_data/target_comparisons/target_relative_comparisons.csv` | replaced from `repo_period.tar.gz` v2 (round 4); only `relative_sim_low/high` and the two simultaneous columns differ, `absolute_sim_*` is unchanged |
| `components/airport_review_figures/inputs_period/airport_comparisons.csv` and the three period configs that bind it | refreshed hashes after the replacement |
| `verification_summary.json` | figure lists rebuilt from the correspondence table; `figure_numbering` records the R8 order and that the retained v1.1 records keep the old stems; new `simultaneous_interval_provenance` field (section 6); `figure_7_status` rewritten in round 6 from a blocking note to the resolution |
| `components/airport_review_figures/plot_review_workflow.py` | round 6: per-family interval checks, `DIVERGE`-conditioned layout, narrowed branch-C criterion, four-line footer (section 6) |
| `year_spec.py` | round 6: expectations may be callables on either branch; two `review.*` interval keys added, bringing the total to 24 |
| `supporting_data/table_reference_index/record_index.json` + 34 files | supplementary-table renumbering (round 2) |

The v1.1 `inputs/` directories, `figure_assets/`, `manifest_sha256.csv` and
`verification/` are untouched, so the linear release remains verifiable in
place.

---

## 11. To finish the figure set

1. `national_calibration_deciles.csv` → **Fig. S2** (its other inputs are present).
2. `airport_partial_pooling.csv` + `partial_pooling_fit.json` → **Fig. S4**.
3. `near_reports.parquet`, `coding_target_predictions_private.parquet` and the
   three airport-year tables → **Fig. S9**.
4. `map_airports.csv`, `airport_summary.csv`, the Natural Earth state
   boundaries and `multiscale_variation.csv` → **Fig. S1**.
5. The four `draw_local_uncertainty.py` tables from the original run, to restore
   the independent cross-check behind **Fig. S6** (section 3).
6. A projection script binding each simultaneous family explicitly to its
   target columns in `airport_comparisons.csv`: `max_stat_low/high` from
   `target_simultaneous_relative.csv` (absolute, critical 2.907823) →
   `absolute_sim_*`, and `simultaneous_low/high` from
   `relative_airport_simultaneous.csv` (relative, critical 2.888416) →
   `relative_sim_*`, both at `centering = fitted_estimate`. Both sources are
   released component output, so nothing needs recomputing — what is missing is
   the recorded binding. Its absence is what let the absolute family be written
   into the relative columns and pass a consistency check, twice.
7. Linear and categorical year fits, retaining `national_performance.csv` and an
   annual national calibration table for each → the 42 `not retained` cells in
   **Table S22**.
8. An assertion on `font_floor_pt` in `plot_review_workflow.py`. The floor is
   written into the geometry record but never checked, so a figure can declare
   8.2 pt and ship smaller text without failing anything (section 6).

Item 7 of the previous list — the author decision on **Fig. 7** — was supplied
in round 6 and is done; the figure is re-exported and nothing in the set is
pending a decision.

## Main figures redrawn for the submission (2026-12-20)

Figures 1–7 were redrawn from the archived result tables by `main_figure_code/make_main_figures.py`
and replace the earlier main-figure assets in `figure_assets_v1.2/`. Run with only its 28 bundled
inputs, the script reproduces the seven 500 dpi PNGs pixel for pixel and writes the 600 dpi LZW TIFFs;
`figure_correspondence.csv` records the checksums. The supplementary figures and the graphical
abstract are unchanged by this update.
