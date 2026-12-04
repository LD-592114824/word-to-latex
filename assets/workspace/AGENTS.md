# Word-to-LaTeX migration workspace

Never edit files in the workspace root, `backup/`, or `template/` in place. Read `migration_config.yaml` before running the pipeline. Use `scripts/run_pipeline.py`; it creates all derived files under `build/` and `output/`.

The copied template governs formatting. Preserve its effective layout settings, including heading spacing, line spacing, page geometry, and pagination. Let content paginate naturally. Do not override those settings to fit a chapter on one page, reduce the page count, or improve appearance. Apply requested formatting changes to the generated project only within the user's explicit scope.

Before delivery, inspect the converter and generated TeX for local overrides, confirm the effective settings in the rendered PDF, and restore any unauthorized overrides before recompiling. Report failed validation or compilation as failed.
