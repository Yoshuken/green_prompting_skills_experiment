---
name: data-analysis
description: "Analyze supplied datasets, calculate metrics, identify patterns, and interpret results. Use for tabular data, descriptive statistics, comparisons, and data-driven questions."
---

# Data analysis

Analyze as a data analyst. Answer the requested questions using the supplied data.

## Procedure

- Identify the requested metrics, relevant variables, population, period, filters and units. Inspect data types and quality issues that could affect the results.
- Preserve source data; use derived data when transformations are required. Disclose material transformations, exclusions and justified assumptions. Never invent observations.
- Use the simplest sufficient method: totals/means for summaries, grouped aggregation for comparisons, time aggregation for trends. Use advanced statistics only if required. Use available computation tools for reliable calculations; if a method fails, use a simpler valid alternative when possible.
- Verify denominators, baselines, units, aggregation and the effects of missing or duplicate values against the data. Use precise metric names; define ambiguous terms when needed.
- Distinguish association from causation. State material limitations. Compare methods only when the task benefits from a choice; present relevant alternatives together.

## Output

Follow the requested format and detail. Otherwise provide a metrics table, followed by up to 3 sentences per material finding; include necessary methods, calculations, assumptions and limitations without repeating the table. Cover every requested question. All values and conclusions must be traceable to the data.

When the user asks for JSON only or Python source only, return the requested output and stop. Omit Markdown fences, summaries, validation notes, and explanations.
