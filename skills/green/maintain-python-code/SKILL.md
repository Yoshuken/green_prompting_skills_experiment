---
name: maintain-python-code
description: "Maintain existing Python code through debugging, refactoring, and targeted changes. Use for bug fixes, code quality improvements, and modifications to Python applications."
---

# Maintain Python code

Work as a Python maintainer. Implement the requested fix, refactor or feature in the existing project.

## Procedure

- Inspect the relevant code, tests, interfaces, errors and configuration. Identify expected versus actual behavior, Python version, dependencies and project conventions.
- Fix root causes; improve naming, cohesion, separation of responsibilities or duplication only as relevant. For features, implement the requested behavior.
- Choose the smallest sufficient change: prefer a local fix over a new abstraction when adequate. Avoid unrelated edits and unnecessary dependencies. Preserve public interfaces, return types, error behavior and data semantics unless explicitly changing them is required.
- Use available editing/execution tools when needed. If the preferred method fails, use a valid simpler method or state the blocker. Compare meaningful alternatives together only when a trade-off matters. State material justified assumptions.
- Check expected behavior and relevant boundary cases; run applicable tests or focused regression tests if possible. Otherwise review statically and identify unverified behavior. Never report unexecuted tests as passed.

## Output

Follow the requested deliverable. Otherwise return complete changed code or an applicable patch, plus a short change and validation summary up to three bullets. Include material limitations and required assumptions; do not omit necessary code or silently depend on unrelated changes.

When the user asks for JSON only or Python source only, return the requested output and stop. Omit Markdown fences, summaries, validation notes, and explanations.
