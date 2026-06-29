# Non-Goals

These are **deliberate exclusions**, not a backlog. They keep the product small,
honest, and reviewable. None of them may be built without first amending
`AGENTS.md`. If a task seems to need one, stop and request an amendment.

## Capability non-goals

- **Object tracking** — no temporal state, no multi-frame association, no
  ByteTrack / BoT-SORT. Every request is independent.
- **Segmentation / masks** — detection boxes only; no `-seg` weights.
- **Pose / keypoints / OBB** — not supported.
- **Classification-only mode** — the product is detection.
- **Video input** — no video files, no frame extraction, no streams.
- **Multiple images per request** — exactly one image.

## API-surface non-goals

- **Streaming (SSE)** responses.
- **Multi-turn chat** or any conversational memory.
- **Real text generation** / LLM behavior. The text in a message is ignored.
- **Function calling / tools / tool_choice.**
- **Configurable output formats** beyond the fixed detection JSON.

## Platform / operations non-goals

- **GPU dependence** — must run CPU-only.
- **Background jobs / queues** — no Celery, Redis, schedulers.
- **Token / usage accounting, metering, billing.**
- **Per-key quotas or rate limits** (beyond what a reverse proxy might add
  operationally — not part of the app).
- **Per-user key issuance, user accounts, RBAC** — one fixed key only.
- **A database** — the service is stateless.

## Security non-goals (i.e. things we refuse to do)

- **Remote image fetching** — no `http(s)` image URLs; base64 data URI only.
- **Request-supplied model paths** — model selection is an allowlist alias only.
- **Committing secrets or weights** to the repository.

## Why these are excluded

Each exclusion removes an entire class of complexity, attack surface, or
correctness burden that the stated product does not need. The OpenAI-compatible
surface is a convenience for clients, not a commitment to implement the whole
OpenAI API. Pretending otherwise would create a misleading contract and a much
larger thing to verify.
