# Architecture

This note captures the durable architectural decisions reached during strategic
discovery. It is the "why" behind `AGENTS.md`. Change this only through a
deliberate decision, and keep `AGENTS.md` aligned.

## 1. Product category

A **stateless single-shot object detector**, deliberately dressed in an
OpenAI-compatible coat. It is not a chat model, not a tracker, not a video
pipeline. The OpenAI compatibility exists for one reason: clients can reuse the
official SDK (`base_url` + `api_key`) and send images with zero custom client
code.

## 2. Request/response flow

```
client (OpenAI SDK)
        │  POST /v1/chat/completions   (Bearer fixed-key)
        ▼
   ┌─────────────┐
   │   api/      │  1. authenticate (fail closed)
   │  (FastAPI)  │  2. validate request shape (reject unsupported fields)
   └─────┬───────┘
         │ 3. decode base64 image  → imaging/
         │ 4. resolve model alias  → detector/ allowlist
         │ 5. run detection        → Detector interface
         │ 6. assemble Chat Completions envelope
         ▼
   detections JSON inside assistant message
```

Each numbered step is a clear boundary. Auth precedes all work. Decoding precedes
inference. Inference is reached only through the `Detector` interface.

## 3. Layering and the Detector seam

The single most important structural decision: **the API layer never imports the
inference library directly.** It depends on an abstract `Detector` interface.

```
api/  ──depends-on──▶  detector.Detector (abstract)
                              ▲
                              │ implements
                       UltralyticsDetector   (v1, only concrete impl)
                       OnnxDetector          (future, one bounded PR)
```

This makes the Ultralytics → ONNX migration (and the associated AGPL → MIT
license change) a localized change: add a new implementation, flip a factory.
No route, schema, or test of the public contract should need to change.

## 4. Stack and rationale

| Concern | Choice | Why |
|---|---|---|
| API framework | FastAPI + Uvicorn | Async, clean request validation, trivial single-box run |
| Inference (v1) | Ultralytics YOLO (`.pt`, detect) | Fastest correct path to working detection |
| Inference seam | abstract `Detector` interface | Keeps ONNX/license swap to one PR |
| Image decode | Pillow + numpy | base64 data URI → ndarray |
| Validation | Pydantic v2 | Enforce accepted subset; explicit rejection of the rest |
| Auth | env `API_KEY`, `hmac.compare_digest` | Fixed key, constant-time, fail closed |
| Tests | pytest + httpx | Contract, auth, decode, rejection paths |
| Packaging | Docker + docker-compose | One-command self-host (PR-7) |

## 5. Model selection

The OpenAI `model` field is mapped through a **server-side allowlist** to a YOLO
weight file the server already trusts. Unknown name → `400`. The request never
supplies a path. Default weight is a nano model, chosen because CPU latency is the
binding constraint.

## 6. Trust boundaries

- The fixed key is the only credential; it lives in the environment, never in
  the repo.
- The service performs no outbound network calls during a request. Images arrive
  inline as base64 — there is no URL fetch and therefore no SSRF surface.
- Weights are operator-provided local files referenced only by allowlist alias.

## 7. Deployment shape

Self-hosted single box for a small team/workshop. One container (or one Uvicorn
process), one fixed key, no database, no queue, no external services. State is
zero, so horizontal scaling — if ever needed — is trivial and out of scope for
v1.

## 8. Explicit non-goals

See `non-goals.md`. They are not deferred features; they are deliberate exclusions
that keep the product honest and small. Building any of them requires amending
`AGENTS.md` first.

## 9. Known risks

| Risk | Mitigation |
|---|---|
| Ultralytics AGPL network-use obligation | `Detector` seam keeps ONNX (MIT) swap to one PR; verify licensing before any external exposure |
| CPU inference latency | Default nano weight; latency check during PR-5; larger weights are opt-in via allowlist |
| Clients assume full chat behavior | Loud compatibility matrix + explicit `400`s on unsupported fields |
