# Changes in v1.2

v1.2 moves the main national reference from a linear year term to a linear year term
plus coded period categories `{2015, 2016, 2017+}`, and brings the released package
into agreement with the revised manuscript. The event cohort, the saved geographic
predictions and the fitted model artefacts are unchanged; what changed is the year
specification under which the national reference is estimated, and everything
downstream of it.

The change follows the rule stated in the submitted methods: the count of airports
flagged against the national reference at the conditional 99.8% level moved from six
to five under the alternative specification, which is the condition under which the
alternative becomes the main model.

## Year specification

`BIRDSTRIKE_YEAR_SPEC` selects the specification and defaults to `linear`, so an
unmodified v1.1 checkout still renders and verifies exactly as it did at submission.

- `year_spec.py` (new) resolves each self-check expectation. Under `linear` every
  expectation is the literal constant that shipped with v1.1. Under `period` nothing is
  typed in by hand: each value is read at call time out of the bundled period result
  table. A quantity whose period table is absent raises `ExpectationUnavailable`,
  naming the missing file, rather than falling back to the v1.1 number.
- `components/report_volume_calibration/diagnose_volume.py` and
  `components/documentation_partition/analyze_partition.py`: the hard assertions that
  pinned results to v1.1 values are now parameterised by specification. The `linear`
  branch is byte-for-byte what it was.
- `components/*/inputs_period/` (new, 20 files) hold the period projections beside the
  untouched v1.1 `inputs/`, each with a hash-checked `*_inputs.period.json`.
  `build_period_figure_inputs.py` builds them; `--selftest` first rebuilds the shipped
  v1.1 inputs from the v1.1 study-level tables and requires an exact reproduction,
  which is what licenses applying the same projection rules to the period tables.

## Results that moved

- 47 of 48 reference configurations converge. The `spatial_5_hgb_EL` calibrator does
  not converge under the period specification; this is new and specification-specific.
  v1.1 reported 48 of 48.
- Joint uncertainty: 498 of 500 replicates succeed, failures at replicates
  `[275, 291]`; v1.1 reported failures at `[224, 336]`.
- Pooled target O/E 1.094 (95% 0.882–1.286) against 1.121 under `linear`.
- Airports outside the conditional 99.8% limits: five, against six under `linear`.
- National dispersion factor for the main reference 1.670401, against 1.675509.
- JFK is no longer flagged against the national reference (conditional 99.8% count
  limits 28–66, observed 65) while its interval against the eight-airport pool
  excludes one. Under `linear` the same airport was flagged against the national
  reference. The Holm-adjusted p-value for the pooled comparison was already below
  0.05 under `linear`; what the period fit changes is that the interval and the
  p-value now agree.
- Rank concordance between references is unchanged in substance: the minimum
  Spearman correlation across reference pairs is 0.97876.
- The M? annual composition and the low-volume airport counts are unchanged.

## Added

- `period_difference_check.py`: bootstrap interval for the pooled O/E difference
  between coding periods, resampled by airport cluster with predictions held fixed
  (seed 20261112, 2000 replicates). v1.1 had no generator for this quantity;
  `annual_calibration_check.py` only resamples within years.
- `refresh_supporting_data_period.py`: rebuilds the `supporting_data` catalogue files
  that have a period counterpart. Copies are rewritten from the period component
  output; each derived display rule is first required to reproduce the shipped v1.1
  file byte for byte before it is applied to the period table.
- `scan_linear_residue.py`: compares the period and linear source tables field by
  field and searches the submission documents for values that belong to the
  superseded fit. Exit 0 means no residue found.
- `build_table_s31.py` and Table S31, the year-specification sensitivity table. It sets the
  chosen specification beside a linear term alone and one indicator per incident year, under
  the same reference and evaluations. Every cell is computed from the calibrated predictions
  of each fit, whose checksums the script records; a combination that was not run is written
  as `not fitted` rather than left blank. Discrimination and loss barely separate the three;
  annual calibration and the flag count do.
- `renumber_figures_r8.py`, `renumber_supplementary_tables.py`. The supplementary tables are
  not renumbered: the new table is appended as S31, because the document's citation order was
  already not monotonic and renumbering nine tables days before submission buys nothing.
- `LICENSE` (MIT) and `DATA_LICENSE.md`. v1.1 carried no licence file at all while the
  archived Zenodo record was CC BY 4.0; the two now agree, and the upstream FAA and
  NLCD terms are stated as not sublicensed.
- `supporting_data/year_specification_provenance.csv`: the fit basis of every
  catalogue file.

## Corrected

- `supporting_data`: 33 files are now on the period fit. Nine were refreshed earlier in
  the revision; the remaining 24 were still the linear fit, including the Table S9
  dispersion factors, the `display_coverage.csv` flag count, and the
  `target_conditional_ranges.csv` count limits. Table S9 printed 1.675509 while the
  Fig. 4 caption printed 1.670, inside the same submission.
- `supporting_file_inventory.csv` was stale for all 33 of those files, including the
  nine refreshed before this release was prepared.
- Simultaneous intervals for the target comparisons: `max_stat_low`/`max_stat_high` in
  `target_simultaneous_relative.csv` are the **absolute** family, symmetric about O/E
  to 2.2e-16, despite the file name. The relative family comes from
  `relative_airport_simultaneous.csv` in the partition component. v1.1 reported the
  absolute family for both.
- `components/airport_review_figures/inputs/airport_comparisons.csv` and two files
  under `components/national_profile_figures/inputs/` had been overwritten with period
  values during the revision, which left the v1.1 branch reading data it was not
  written for. They are restored to v1.1 and their period versions moved to
  `inputs_period/`.
- `components/profiling_models/reference_input_hashes.json` records the period output
  hashes for the fourteen entries whose producing output changed.
- `verification_summary.json`: component count and figure numbering.

## Not changed / not claimed

- No event-level refit. The canopy and sensitivity components need event-level,
  raster and saved-fit inputs that are external dependencies and are not bundled;
  their catalogue files are still the linear fit and are marked `not-re-derived` in
  `supporting_data/year_specification_provenance.csv`.
- The figures were re-rendered on Linux. Content is correct and reproducible; the
  Arial-stack figures do not reproduce byte-for-byte against the Windows originals.
- No claim of a clean-machine installation or of a single full end-to-end run.

## Submission update (2026-12-20)

- `main_figure_code/` added: the driver, the drawing modules and the 28 bundled inputs that
  redraw the seven main figures of the Reliability Engineering & System Safety submission. Run
  with only these inputs, it reproduces the 500 dpi PNGs pixel for pixel and writes the 600 dpi
  LZW TIFFs.
- `figure_assets_v1.2/fig01`–`fig07` (PNG and TIFF) replaced by the redrawn figures;
  `figure_correspondence.csv` rows 1–7 point to them and to `main_figure_code`.
- Zenodo identifiers corrected: 10.5281/zenodo.24150764 is the concept DOI (all versions) and
  10.5281/zenodo.24150765 is the version DOI of v1.1. `CITATION.cff`, `README.md`, `README_zh.md`,
  `DATA_LICENSE.md` and `release_metadata.json` now say so.
- `CITATION.cff` authors aligned with the article and the Zenodo record: Yun Sheng,
  Yangrui Wang, Xuedong Fang, with the affiliations and ORCID iDs of the v1.1 record.
- `supporting_data/reporting_correspondence/tripod_ai_correspondence.csv`: items 18e and 18f
  describe the public archive.
- Article title updated in `README.md`, `README_zh.md` and `main_figure_code/README.md`.
