# Decision ledger and implementation lock

## Ledger record

Record every outcome-changing input with:

- stable ID and dimension;
- statement;
- source type: `reference-fact`, `source-fact`, `user-requirement`, `assumption`, or `decision`;
- impact: low, medium, or high;
- status: observed, confirmed, inferred, or unresolved;
- evidence or user confirmation;
- affected gates and artifacts.

Facts may be observed from authoritative evidence. A user requirement is confirmed by the user. Only low-impact, reversible assumptions may remain inferred. Never convert an unresolved decision into an inferred fact merely to raise confidence.

## Hard implementation locks

Implementation is blocked when any of these is true:

- a critical dimension is not confirmed;
- a high-impact decision is unresolved;
- the complete five-section SPEC has not been summarized and confirmed;
- reference fidelity was lowered without explicit user choice;
- the authoritative input for composition, style, identity, behavior, or technical constraints is ambiguous;
- a proposed route cannot meet a critical visual or behavior outcome;
- irreversible asset structure, acquisition, installation, or host-platform mutation lacks authorization.

Questions have no fixed minimum count. Ask the smallest number that removes real outcome uncertainty, one at a time.

Carry forward an existing confirmed SPEC and session authorization. A continuation or bounded defect repair needs a recorded acceptance delta, not a fresh approval ceremony for unchanged decisions. The viewing contract can use observed camera/viewport/device facts; ask only when a missing choice changes required quality or scope. Do not treat inferred source facts as user confirmation.

## Stage gate record

Each gate declares:

- status: pending, pass, fail, blocked, or warning;
- severity: critical, major, or minor;
- entry evidence and exit evidence;
- unresolved findings, owner, rationale, and regression risk.

Critical failures and any blocked gate stop progression. Major/minor warnings may remain only when they do not contradict confirmed success criteria.
