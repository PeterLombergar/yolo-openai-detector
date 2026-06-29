# CLAUDE.md

This project is governed by a single constitution. For Claude Code, this file is
the entry point, but the **authoritative operational law lives in `AGENTS.md`**.

**Read `AGENTS.md` in full before doing any work.** Its rules — mission, product
invariants, architecture boundaries, forbidden actions (non-goals), security,
testing, workflow, definition of done, and required report format — apply
verbatim to work done through Claude Code.

If anything in this file ever appears to conflict with `AGENTS.md`, treat it as a
bug, stop, and surface it. The two files are meant to express the same law.

## Quick reference (full text in AGENTS.md)

- **What this is:** stateless, CPU-only, single-shot YOLO detector behind an
  emulated `POST /v1/chat/completions`, fixed bearer key.
- **Detection only:** boxes + label + confidence. No tracking, no segmentation.
- **One image per request**, base64 data URI only, synchronous, fail closed.
- **Inference behind a `Detector` interface;** the API layer never imports
  Ultralytics directly.
- **`model` field → server-side allowlist;** unknown → 400. No request-supplied
  paths or remote URL fetches.
- **Never commit** the API key, weights, or any secret.
- **One task = one PR;** follow `docs/work-orders/`; end with the required report
  format from `AGENTS.md` §9.

See `AGENTS.md` §4 for the complete list of forbidden actions before writing any
code.
