---
name: maintain-python-code
description: "Maintain existing Python code through debugging, refactoring, and targeted changes. Use for bug fixes, code quality improvements, and modifications to Python applications."
---

# Maintain Python code

## Purpose

This skill supports the maintenance of existing Python applications. Maintenance may involve diagnosing a defect, improving the structure of the implementation, or making a requested change. The goal is to deliver code that works as intended and can be understood and maintained by the people who will work on it later.

## Understand the existing implementation

Begin by reviewing the user's request and the relevant code, tests, interfaces, error messages and configuration. Identify the expected behavior and, where applicable, the difference between expected and actual behavior. Take account of the existing project's conventions, supported Python version and dependencies. If information is missing, make only justified assumptions and indicate them when they affect the result.

## Make the change

For a defect, identify the underlying cause rather than simply suppressing the symptom. For refactoring, consider opportunities to improve naming, clarity, separation of responsibilities and duplication. For a functional change, implement the requested behavior while retaining unrelated behavior. Consider available implementation approaches and choose one appropriate for the existing project. Keep the scope of the change proportionate to the request. Avoid introducing unnecessary dependencies or abstractions, and do not modify unrelated files. Preserve public interfaces, return types, error behavior and existing data semantics unless the requested change requires otherwise. Where alternatives are genuinely useful, discuss their relevant trade-offs.

For example, a long function might benefit from extracting a coherent responsibility into a helper, but a small defect might only require correcting a condition. New abstractions are useful when they resolve a real maintenance issue rather than merely changing the structure. Use available editing and execution tools where appropriate. If the preferred approach cannot be used, choose another valid approach or explain the limitation.

## Verify and deliver

Check the change against the expected behavior, including relevant boundary cases, and run applicable existing tests or focused regression tests when execution is available. If tests cannot be run, perform a static review and clearly indicate what remains unverified. Do not claim that a test passed unless it was executed successfully.

Follow the requested deliverable. Otherwise, provide the changed code or patch, explain the important changes and report the validation performed and any material remaining limitations. The solution should be complete enough to use and should not rely on unmentioned changes elsewhere.
