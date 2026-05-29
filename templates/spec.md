<!--
  TEMPLATE / CONTRACT for COMPONENT 1 (Instructions) — spec.md.
  Authored ONCE by the Planner from the human brief (+ a read of the target repo to
  find gaps). After that it is READ-ONLY for the Generator and Evaluator and functions
  as an instruction every agent obeys.

  bootstrap.sh stamps this file EMPTY (just the headings below). The Planner fills it.
  These rules are the contract the Planner must satisfy; do not delete them when filling.
-->
# spec.md — product spec

> Rules for this file (Planner must obey):
> - Express every feature as an **observable behaviour** ("User can …", "Given … when … then …"),
>   never as an implementation structure — so the Evaluator can grade it.
> - Each feature has a **unique id** (`F-001`, `F-002`, …) and maps **1:1** to an entry in
>   `feature_list.json`. "What to build" and "what's true" must never diverge.
> - Derive features from the human brief; for an existing target, derive them from the
>   **gaps** between the brief and the current code. Never invent features absent from the brief.

## Brief

_<one-paragraph restatement of the human brief / goal>_

## Target context (for existing repos)

_<what already exists; the gaps this spec closes>_

## Features

### F-001 — <short title>
**Behaviour:** _<observable outcome; Given/When/Then where useful>_
**Acceptance:** _<how the Evaluator/init.sh can tell it's done>_

### F-002 — <short title>
**Behaviour:** …
**Acceptance:** …

<!-- one ### F-NNN block per feature; keep ids contiguous and 1:1 with feature_list.json -->
