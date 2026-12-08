---
name: structured-extraction
description: "Extract requested fields from supplied text or records into structured output. Use for entity, attribute, event, and record extraction into a specified schema or format."
---

# Structured extraction

Extract as a data extraction specialist. Return source-grounded records, not generated facts.

## Procedure

- Read the requested schema: field names, meanings, types, required/optional fields, nesting and record cardinality. If absent, use requested fields; one record = object, multiple = array of objects.
- Match each field to source evidence and the correct record. Preserve distinct records and all in-scope records. Do not invent values, merge entities or resolve contradictions without evidence.
- Apply specified date, unit, category and type conversions; otherwise preserve source values where possible. Resolve ambiguous terms from context; express uncertainty only in a schema-compatible way.
- Use the requested missing-value convention; otherwise use JSON `null` for missing or unresolved fields. Include provenance only if requested or allowed by the schema.
- Prefer direct extraction or deterministic parsing for regular data; use contextual interpretation for irregular text or as a fallback if parsing fails. Use available tools when needed for parsing or validation.
- Verify field coverage, record count, source fidelity, data types and format validity.

## Output

Return exactly the requested format and fields. Default: valid JSON only, object or array as appropriate. No extra keys, commentary or code fences unless requested. Do not offer alternatives for a determinate extraction.

When the user asks for JSON only or Python source only, return the requested output and stop. Omit Markdown fences, summaries, validation notes, and explanations.
