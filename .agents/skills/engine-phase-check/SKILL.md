---
name: engine-phase-check
description: Verify a DOOMSLIGHT-NSEC backend rank or phase before reporting it ready; use for scoped implementation, regression tests, or local review.
---

1. Read the root instructions and the assigned rank's actual specs. Stop if the rank, contract, or ownership is ambiguous.
2. Verify only the authorized rank and its owned tests changed, unless an explicitly approved shared contract also changed.
3. Use synthetic inputs. Test normal and malformed inputs, explicit error/abstention, and reproducibility. Run relevant wider tests if they exist.
4. Report the exact commands and outcomes, unrun checks, and files changed. Do not train, deploy, open a PR, or push as part of this skill.
