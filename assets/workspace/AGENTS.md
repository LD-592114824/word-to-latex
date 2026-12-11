# Word-to-LaTeX migration workspace

Never edit files in the workspace root, `backup/`, or `template/` in place. Read `migration_config.yaml` before running the pipeline. Use `scripts/run_pipeline.py`; it creates all derived files under `build/` and `output/`.

At the start, confirm the requested course-paper or thesis format, degree and track, and any applicable undergraduate numbering or review requirements. For graduate theses, confirm draft versus archive, disclosure category, approved forms and supervisor roles. Confirm Master of Arts or Master of Science for an academic master's thesis. Set `document.submission: archive` only for formal graduate submission with the university outer cover and signed declaration. The `prepare` stage creates a clean project. Fill cover fields, abstracts and applicable components in `output/project/`.

The copied template governs formatting. Preserve its effective layout settings, including heading spacing, line spacing, page geometry, and pagination. Let content paginate naturally. Do not override those settings to fit a chapter on one page, reduce the page count, or improve appearance. Apply requested formatting changes to the generated project only within the user's explicit scope.

Before delivery, confirm the rendered graduate PDF applies the 2023 formatting rules, including count from the abstract, duplex right-page chapter starts, bibliography links and one appendix chapter with lettered sections. Check the cover and declaration against the manuscript's submission profile. Report failed validation or compilation as failed.
