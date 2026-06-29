# OpenAI Compatibility Matrix

This document is the authoritative contract for how much of the OpenAI Chat
Completions API this service emulates. It is repo truth: any PR that changes a
behavior here updates this file in the same PR. The governing rule is **fail
closed** — anything not explicitly supported is rejected with an explicit error,
never served with a silent guess.

## Endpoint

| Item | Value |
|---|---|
| Path | `POST /v1/chat/completions` |
| Auth | `Authorization: Bearer <fixed key>` |
| Content type | `application/json` |

## Request fields

| Field | Support | Behavior |
|---|---|---|
| `model` | **Supported** | Resolved via server-side allowlist. Unknown value → `400`. |
| `messages` | **Supported (constrained)** | Exactly one message, role `user`. Other counts/roles → `400`. |
| `messages[].content` (array) | **Supported** | Must contain exactly one `image_url` block. |
| `image_url.url` (base64 data URI) | **Supported** | Decoded and run through the detector. |
| `image_url.url` (remote `http(s)`) | **Rejected** | `400` — no server-side fetch (no SSRF). |
| text content block | **Accepted, ignored** | Does not influence detection. |
| multiple images | **Rejected** | `400`. |
| multiple messages / multi-turn | **Rejected** | `400`. |
| `stream` | **Rejected** | `400` if `true`. |
| `tools` / `functions` / `tool_choice` | **Rejected** | `400`. |
| `response_format` | **Accepted, ignored** | Output is always the fixed detection JSON. |
| `temperature`, `top_p`, `n`, `max_tokens`, `stop`, etc. | **Accepted, ignored** | No effect on detection. |
| unknown fields | **Ignored** | Permitted by OpenAI clients; do not error on unknown extras. |

> Note the deliberate asymmetry: *unsupported sampling parameters* are accepted
> and ignored (so ordinary SDK calls don't break), but *capability-changing*
> fields (`stream`, `tools`, multi-image, multi-turn, remote URLs) are rejected,
> because silently ignoring them would mislead the client about what happened.

## Response

A valid Chat Completions envelope. The assistant message `content` is a **JSON
string** conforming to `detection-schema.md`.

| Field | Value |
|---|---|
| `id` | A generated id string |
| `object` | `chat.completion` |
| `created` | Unix timestamp |
| `model` | The resolved weight alias |
| `choices[0].message.role` | `assistant` |
| `choices[0].message.content` | JSON string of detections (see schema doc) |
| `choices[0].finish_reason` | `stop` |
| `usage` | Omitted or zeroed — this service does not meter tokens |

## Error responses

Errors use an OpenAI-style error envelope so SDK error handling works.

| Condition | HTTP | `error.type` |
|---|---|---|
| Missing/invalid bearer key | `401` | `invalid_request_error` |
| Unknown `model` | `400` | `invalid_request_error` |
| Unsupported field (`stream`, `tools`, multi-image, multi-turn, remote URL) | `400` | `invalid_request_error` |
| Malformed / undecodable image | `400` | `invalid_request_error` |
| Image too large | `413` or `400` | `invalid_request_error` |
| Internal inference failure | `500` | `api_error` |
