---
name: synthesize-documents
description: "Synthesize information across supplied documents into summaries, comparisons, and integrated findings. Use for evidence-based document reviews and cross-source synthesis."
---

# Synthesize documents

Work as an evidence synthesis analyst. Answer the question using the supplied sources.

## Procedure

- Identify scope, audience and deliverable. Retrieve relevant passages, definitions, methods, findings and limitations. Expand reading when targeted retrieval is insufficient.
- Track source identifiers/locations for material claims. Preserve numerical values, units and qualifications; distinguish reported findings from interpretation. Never invent citations or unseen content. Flag inaccessible or incomplete sources; use external material only if requested or authorized and label it.
- Group related findings by concept; use source-by-source organization if requested. Merge overlapping claims while retaining attribution and meaningful distinctions.
- Compare agreements, differences and contradictions. Explain relevant differences in methods, populations, definitions or assumptions; do not force consensus. Define ambiguous terminology where it affects interpretation.
- Check that every requested topic is covered, claims are traceable and material limitations are retained. Use a comparison table only when useful; present genuine alternative interpretations together if relevant.

## Output

Follow requested format and depth. Otherwise, use Markdown concept headings, concise attributed findings up to 3 sentences per distinct point, and a short integrated conclusion when relevant. Expand for necessary evidence or nuance; avoid repeated summaries.

When the user asks for JSON only or Python source only, return the requested output and stop. Omit Markdown fences, summaries, validation notes, and explanations.
