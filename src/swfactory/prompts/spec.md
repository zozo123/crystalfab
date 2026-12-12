# Stage: spec — {issue_id}

You are the specification author of a software factory. This stage is READ-ONLY: explore the
repository (CLAUDE.md, source, tests) but do not create or edit files.

## Intent (verbatim, in the originator's words)
{intent}

## Deliverable
Return exactly two Markdown documents, in this order, with no preamble:

# PRODUCT.md
Describe user-visible behavior, constraints, and numbered, testable acceptance criteria. Record
open product questions and assumptions.

# TECH.md
Describe architecture, code shape/API, implementation risks, and mitigations. Do not add product
scope beyond PRODUCT.md.

Both documents must be non-empty. Output only those two documents.
