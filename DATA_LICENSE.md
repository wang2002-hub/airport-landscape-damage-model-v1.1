# Licensing of bundled material

This repository contains two kinds of material under two different licences.

## Source code — MIT

All Python source files, including the component scripts under `components/`
and the release-level utilities (`run_component.py`, `verify_manifest.py`,
`regenerate_manifests.py`), are released under the MIT Licence. See `LICENSE`.

## Derived data tables and figures — CC BY 4.0

The aggregate tables under `supporting_data/`, the component input tables under
`components/*/inputs/` and `main_figure_code/inputs/`, the prediction tables distributed
with the release, and the figure assets under `figure_assets/` and `figure_assets_v1.2/`
are released under the Creative Commons Attribution 4.0 International licence (CC BY 4.0),
<https://creativecommons.org/licenses/by/4.0/>. This matches the licence of the Zenodo
archive of this software (concept DOI 10.5281/zenodo.24150764).

Attribution should cite the archived record and the accompanying article.

## Upstream sources — not covered by the licences above

The derived tables are computed from third-party sources whose own terms
continue to apply and are not sublicensed here:

- **FAA National Wildlife Strike Database** (workbook downloaded 23 October
  2026). Reports are submitted voluntarily; the agency states that the data are
  not suitable for ranking or comparing airports. Redistribution of the raw
  workbook is not included in this release.
- **Annual National Land Cover Database (NLCD)**, U.S. Geological Survey.
- Any weather or operations products referenced in the methods.

Raw inputs, the event cohort and the saved model fits are **not** included in
this repository; only derived aggregates are. See `README.md` for the data scope
statement.
