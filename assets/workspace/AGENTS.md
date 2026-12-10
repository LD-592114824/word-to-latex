# Word-to-LaTeX migration workspace

Never edit files in the workspace root, `backup/`, or `template/` in place. Read `migration_config.yaml` before running the pipeline. Use `scripts/run_pipeline.py`; it creates all derived files under `build/` and `output/`.

At the start, confirm the requested course-paper or thesis format, the applicable degree or academic/professional track, and any undergraduate numbering, review or approved confidential-form requirements. Verify applicable supervisor roles against the source. The `prepare` stage creates a clean project for manuscript-specific migration. Fill cover fields, abstracts, and applicable paper components in `output/project/`, and check the degree header from the first abstract page onward.

The copied template governs formatting. Preserve its effective layout settings, including heading spacing, line spacing, page geometry, and pagination. Let content paginate naturally. Do not override those settings to fit a chapter on one page, reduce the page count, or improve appearance. Apply requested formatting changes to the generated project only within the user's explicit scope.

Before delivery, inspect the converter and generated TeX for local overrides, confirm the effective settings in the rendered PDF, and restore any unauthorized overrides before recompiling. Report failed validation or compilation as failed.
