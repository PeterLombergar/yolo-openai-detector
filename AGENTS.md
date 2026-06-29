# AGENTS.md — Project Constitution

> This file is the operational law for any AI execution agent working in this
> repository. It is not a README and not a suggestion. Read it fully before
> editing anything. `CLAUDE.md` is an aligned copy of this file for Claude Code;
> if the two ever disagree, treat that as a bug and stop.

---

## 1. Mission

Build and maintain a **stateless, single-shot, CPU-only YOLO object detector**
exposed behind an **OpenAI-compatible `POST /v1/chat/completions` surface**,
secured by a **single fixed bearer key**.

A client using the official OpenAI SDK must be able to:

1. Point `base_url` at this service and set `api_key` to the fixed key.
2. Send one image as a base64 data URI inside a vision message.
3. Receive object detections (bounding boxes, class labels, confidences) as a
   strict JSON object in the assistant message content.

That is the entire product. Anything beyond it is out of scope unless this
constitution is amended first.

---

## 2. Product Invariants (must always hold)

- The service is **stateless**. No request depends on any previous request.
- Exactly **one image per request**. No batching, no multi-image.
- **Detection only**: bounding boxes + class label + confidence. No masks, no
  segmentation, no tracking, no pose, no classification-only mode.
- **CPU-only**. The system must run correctly on a machine with no GPU. No code
  may hard-require CUDA.
- **Synchronous**. Request → inference → response. No queues, no background
  workers, no deferred jobs.
- **Fail closed**. Any unknown, ambiguous, or unsupported input is rejected with
  an explicit HTTP error, never served with a silent best-effort guess.

---

## 3. Architecture (required shape)

- The **API layer** (FastAPI) handles HTTP, auth, validation, and response
  assembly. It MUST NOT import Ultralytics or any inference library directly.
- All inference goes through a single abstract **`Detector` interface**. v1 ships
  exactly one concrete implementation: an Ultralytics-backed detector. Swapping
  to an ONNX Runtime backend later MUST be possible as one bounded PR that adds a
  new `Detector` implementation and changes a factory — nothing else.
- **Auth runs first**, before image decoding or inference. Reject bad keys before
  doing any work.
- The **`model` field** from the request maps to a **server-side allowlist** of
  YOLO weights. Unknown model name → `400`. No request value is ever used as a
  filesystem path.
- Image decoding accepts **only base64 data URIs**. The server MUST NOT fetch
  remote URLs (no SSRF surface).

Required module boundaries under `src/cpu_yolo_openai/`:

| Module | Responsibility | May import |
|---|---|---|
| `api/` | FastAPI routes, response envelope | `auth`, `schemas`, `imaging`, `detector` (interface only) |
| `auth/` | Fixed-key bearer validation | stdlib only |
| `schemas/` | Pydantic request/response models | pydantic |
| `imaging/` | base64 data URI → ndarray decode | pillow, numpy |
| `detector/` | `Detector` interface + Ultralytics impl + allowlist/factory | ultralytics, numpy |

The `api/` layer depends on the `Detector` **interface**, never the concrete
Ultralytics class.

---

## 4. Forbidden Actions (non-goals — do not build these)

The execution agent MUST NOT implement any of the following, even if it seems
helpful, and MUST NOT silently add dependencies for them:

- Object tracking or any temporal/multi-frame state.
- Instance or semantic segmentation; pose estimation; OBB.
- Streaming responses (SSE), multi-turn chat, or any real text generation.
- Multiple images per request.
- Function calling / tool use / JSON-mode negotiation beyond the fixed output.
- Token counting, usage metering, billing, or quotas.
- Per-user key issuance, user accounts, or any auth beyond the single fixed key.
- Background jobs, task queues, Redis, Celery, schedulers.
- Remote image fetching (no `http(s)` image_url; base64 data URI only).
- Accepting any request-supplied filesystem path for model loading.
- Video input of any kind.
- Committing the API key, weights, or any secret to the repository.

If a task appears to require any of the above, **stop and ask for a constitution
amendment** rather than improvising.

---

## 5. Security Rules

- The fixed API key is read **only** from the `API_KEY` environment variable.
  Never hardcode it, never log it, never commit it. `.env` is gitignored.
- Compare keys with a constant-time comparison (`hmac.compare_digest`).
- Reject before work: auth check precedes decode and inference.
- No request field is ever interpolated into a file path, shell command, or URL.
- Decoded images have a size/dimension sanity bound; oversized payloads are
  rejected with `413`/`400` rather than decoded blindly.
- The service does not make outbound network calls during a request.

---

## 6. Testing Rules

- Tests use `pytest` + `httpx`. Every PR adds tests for the behavior it adds.
- Tests must be **meaningful**, not coverage theater. Each invariant in §2 and
  each rejection in the compatibility matrix (`docs/compatibility-matrix.md`)
  needs an explicit test.
- Skipped tests must be reported explicitly in the PR report with the reason.
  A skipped test is an unknown, not a pass.
- A known fixture image with known objects must produce expected class labels in
  an end-to-end test (`assets/fixtures/`).
- CI must run the full suite on CPU. No test may require a GPU.

---

## 7. Workflow Rules

- The remote repository is project truth. Work happens on branches; changes land
  via pull requests. The agent does not commit directly to `main`.
- One task = one PR-sized branch = one coherent diff. Do not bundle unrelated
  changes. Do not touch files outside the task scope.
- Follow the PR sequence in `docs/work-orders/`. Do not skip ahead.
- Dependencies needed for a task may be installed **inside the execution VM** and
  declared in `requirements.txt` / `pyproject.toml`. Do not ask the human to
  chase dependencies that belong in the disposable runtime.
- Documentation changes with behavior. If a PR changes the API contract, it
  updates `docs/compatibility-matrix.md` and/or `docs/detection-schema.md` in the
  same PR.

---

## 8. Definition of Done (per PR)

A PR is done when all of the following are true:

- [ ] The task's acceptance criteria (from its work order) are met.
- [ ] No forbidden action (§4) was introduced.
- [ ] All architecture boundaries (§3) are preserved.
- [ ] Tests added; full suite passes on CPU; skips reported with reasons.
- [ ] Docs updated if behavior or contract changed.
- [ ] No secret, key, or weight committed.
- [ ] The diff is scoped to the task; no unrelated files touched.

---

## 9. Required Final Report Format (every PR)

The execution agent must end each task with a report in this exact structure so
the strategic layer can review it as evidence, not prose:

```markdown
## Task
<one line: what this PR was asked to do>

## Changes
<bullet list of files changed and why>

## Tests
- Added: <list>
- Passing: <count / suite result>
- Skipped: <list + reason, or "none">

## Acceptance criteria
<each criterion from the work order, marked met / not met, with evidence>

## Constitution check
- Forbidden actions introduced: none / <list>
- Architecture boundaries preserved: yes / <explain>
- Secrets committed: no

## Risks / least confident about
<honest list>

## Out of scope encountered
<anything that looked like it needed a forbidden action or amendment>
```

---

## 10. Amending This Constitution

This file changes only through an explicit human decision via the strategic
layer. The execution agent may **propose** an amendment in its report's
"Out of scope encountered" section, but must not act on it until the amendment
is merged here.
