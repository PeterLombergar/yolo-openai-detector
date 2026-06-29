# Work Orders

Bounded, PR-sized tasks for the execution agent. Execute in order; one PR each;
report per `AGENTS.md` §9.

| PR | Title | File |
|----|-------|------|
| PR-1 | Project skeleton + constitution wiring | `PR-1-skeleton.md` |
| PR-2 | Auth layer (fixed bearer key, fail closed) | _to be written after PR-1 lands_ |
| PR-3 | Request validation (accepted subset + rejections) | _to be written_ |
| PR-4 | Image decode (base64 data URI → ndarray) | _to be written_ |
| PR-5 | Detector interface + Ultralytics backend + allowlist | _to be written_ |
| PR-6 | Response assembly (Chat Completions envelope) | _to be written_ |
| PR-7 | Docker packaging + run docs | _to be written_ |

Later work orders are written by the strategic layer once the prior PR is
reviewed and merged, so each reflects the real verified state of the repo.
