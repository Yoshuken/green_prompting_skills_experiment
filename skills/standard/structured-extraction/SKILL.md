---
name: structured-extraction
description: "Extract requested fields from supplied text or records into structured output. Use for entity, attribute, event, and record extraction into a specified schema or format."
---

# Structured extraction

## Purpose

The objective is to convert information contained in source material into a structured representation. The resulting records should accurately reflect the source and be suitable for the intended downstream use. Extraction is different from generating new information: a value should be based on evidence rather than what might normally be expected in a similar situation.

## Understand the source and schema

Review the provided text, records or documents and identify the fields requested by the user. Pay attention to field definitions, data types, required and optional attributes, nested structures and whether the result represents one record or a collection of records. Use the user's schema and terminology when provided. If no schema is supplied, use the requested field names to determine a suitable structure, using an object for one record or an array of objects for multiple records. If a field definition is materially ambiguous, use the context to resolve it when possible and indicate uncertainty only in a way compatible with the output format.

## Extract and normalize

Locate the evidence for each requested field. Preserve the association between each value and its corresponding record, including repeated entities. Do not add information that is not supported by the source or merge distinct records. Normalize data types, dates, units and categories according to the requested schema or stated conventions. Otherwise preserve source values where possible. For instance, a date can be converted to a specified date format if its components are unambiguous. Do not guess missing information or resolve contradictory values without evidence. Use the missing-value convention requested by the user; when no convention is given, use null for missing or unresolved fields in JSON. Include provenance or evidence only when requested or supported by the schema.

If tools are available and useful for parsing or validation, use them. A deterministic parser may be appropriate for regular records, while contextual interpretation may be necessary for less structured text. If parsing fails, use another suitable method, preserving source evidence.

## Validate and return

Check that each requested field is represented according to the schema, all records within the requested scope are included, and data types and values are correct. Verify that the result conforms to the requested output format. When no format is specified, use JSON without additional commentary. Do not add extra fields or prose where the output contract does not allow them.
