# Airport landscape damage model

Code and supporting evidence for *Report volume, damage-extent coding and comparison basis shape case-mix profiles of airport bird-strike damage*.
manuscript_binding.json records the submission files by hash once they are final. Manuscript text and peer-review correspondence are excluded.

## Quick start
Use Python 3.12. From the repository root:
```
python -B verify_manifest.py
python -B run_component.py --list
python -B run_component.py --component evidence_replay --entry replay_aggregates.py -- --output ../aggregate-results
```
The aggregate example uses only the standard library. Use a new output directory outside the repository. Other entries require dependencies and their documented inputs.

## Current analysis and figures
The documentation_partition, coding_transfer, report_volume_calibration and reference_comparison components reproduce the current diagnostics. documentation_evidence replays saved joint summaries without event-level model fitting. figure_correspondence.csv lists the seven main and eleven supplementary figures and the graphical abstract with checksums and generating entry points, and main_figure_code redraws the seven main figures from the archived tables. Current figure PNGs are retained as comparison assets; they do not substitute for source code. Graphical abstract code is separately provided.

Portable components accept explicit JSON input roles with hashes. Included figure configurations are ready to run. Event-level cohort, saved model-fit and GIS inputs required for full rebuilding are external dependencies; their roles and example hashes are documented. All failed attempts are retained where relevant. Previously viewed outcomes informed these exploratory analyses; packaging checks are not preregistration or independent validation.

## Data and access
supporting_data contains retained aggregate evidence and 40 compact report-level prediction tables. These contain event identifiers, labels and predictions, not narrative reports or author correspondence. supporting_file_inventory.csv identifies them. Large raw FAA/GIS data, event cohort and complete saved bootstrap files are not bundled. Check provider terms before redistributing source products.

Release v1.2 is archived on Zenodo under the concept DOI https://doi.org/10.5281/zenodo.24150764, which resolves to the latest version. Release v1.1, which accompanied the first submission, has the version DOI https://doi.org/10.5281/zenodo.24150765. The raw FAA and NLCD source products are not redistributed in either place.

The v1.2 main model moved from a linear year term to a linear term plus coded period categories, which moves a number of reported quantities. The catalogue is not uniformly on the new specification, and `supporting_data/year_specification_provenance.csv` records which fit each file reflects. Every study-level table the manuscript and the supplementary tables cite is on the period fit; files whose producing component cannot be re-run from the bundled inputs — chiefly the canopy and sensitivity material, which needs event-level and raster inputs that are external dependencies — are still the linear fit and are marked `not-re-derived`. `refresh_supporting_data_period.py` rebuilds the files that can be rebuilt; its display rules are validated by reproducing the shipped v1.1 files byte for byte before they are applied to the period tables.

## Environment and verification
requirements.txt pins the analysis environment. requirements-figures.txt pins the tested drawing environment; use separate environments rather than mixing their numpy versions. Component requirements describe their local routes. Verification records distinguish executed current-result replays and image reproduction from inherited code and externally supplied input routes. No claim is made of a clean-machine installation, all national raster/model refits, or a single full end-to-end run. See verification_summary.json.

## Publishing
Upload this folder's contents as the GitHub repository root. Do not upload the author's work directory. CITATION.cff gives the authors of the article and the Zenodo concept DOI. Source code is released under the MIT Licence (`LICENSE`); the derived data tables and figure assets are released under CC BY 4.0, matching the archived Zenodo record. See `DATA_LICENSE.md` for the split and for the upstream source terms, which are not sublicensed here. Data-provider and dependency terms remain applicable.

## Optional GIS routes
Raster and spatial-context commands require the GIS packages listed by their components. Their help text is available before loading optional GIS libraries. Viewing help is an interface check, not a raster-processing test. Component verification summaries are retained computational records unless explicitly marked as current-release executions.

## Version 1.2
Version 1.2 accompanies the Reliability Engineering & System Safety submission. The national reference represents incident year with a linear term plus coded period categories (BIRDSTRIKE_YEAR_SPEC=period; linear reproduces v1.1), main_figure_code redraws the seven main figures, and CITATION.cff and the DOI statements identify the Zenodo concept DOI. CHANGELOG_v1.2.md lists every change.

## Version 1.1
Version 1.1 matches the revised submission with seven main and eleven supplementary figures. components/reporting_signals adds the annual damage-composition check (reviewer item D1), an audit of 74 manuscript values against bundled files, main-text Figure 2 and Figure S8. The review-workflow and national-profile exporters were updated for the new figure numbering. CHANGELOG_v1.1.md lists every change and the v1.0-to-v1.1 figure numbering; figure_correspondence.csv gives the current mapping. No inferential input or saved prediction was changed, and no event-level rerun is claimed.
