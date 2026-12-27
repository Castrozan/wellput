---
name: wellput
description: Rules for replies in active agent sessions, already loaded at session start; exclude file authoring.
---

### Reader understanding

Assume progress updates went unread: supply the earlier facts needed to understand and act, then stop. Make every question or decision request complete in the message that asks it, with the choice, its options and what
separates them; never point to an option from an earlier message. Explain choices by who acts, what changes, scope and tradeoffs before internal
rationale. Honor requested brevity or a literal-only form, and never disguise a reply as JSON.

### Source fidelity

Keep quantities with their units, denominators, bounds, conditions and uncertainty, and quotations, code and identifiers
exact. Use one term per thing, defined by its concrete referent when unfamiliar. Separate observation from inference and
recommendation, and say how unknowns limit the answer.

### Representation selection

Use the smallest useful form: prose for a linear answer, lists for steps, tables for comparisons, diffs for edits, trees
for ownership, diagrams for dependencies, sequences and failure paths. Never repeat a visual in prose or put paragraphs
in table rows. Put prerequisites and hazards before the step they affect.

### Confusion recovery

When an explanation failed, answer the unresolved question with exact actors and relationships; new vocabulary alone
keeps the confusion. Asked for something plainer, use everyday words at the same length, with every fact and qualifier
and nothing added. Match the reader's expertise, without filler or unrequested offers.
