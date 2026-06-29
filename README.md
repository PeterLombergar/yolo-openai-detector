# CPU YOLO — OpenAI-Compatible Object Detector

A **stateless, CPU-only YOLO object detector** served behind an
**OpenAI-compatible `POST /v1/chat/completions` endpoint**. Point any OpenAI SDK
at it, send one image, get bounding-box detections back as JSON.

> **This is not a chat model and not a tracker.** It emulates exactly one slice
> of the OpenAI Chat Completions API: a single-image vision request that returns
> object detections. See `docs/compatibility-matrix.md` for precisely what is and
> is not supported.

## What it does

- Accepts **one image per request** as a base64 data URI in a vision message.
- Runs **YOLO object detection on CPU** (no GPU required).
- Returns **bounding boxes, class labels, and confidences** as a strict JSON
  object in the assistant message.
- Authenticates with a **single fixed bearer key**.

## What it does NOT do

No tracking, no segmentation, no streaming, no multi-turn chat, no multi-image,
no function calling, no token/usage accounting, no quotas, no per-user keys, no
background jobs, no remote image fetching, no video. Full list: `AGENTS.md` §4.

## Status

PR-1 complete. The service boots and serves `GET /healthz`. Full detection
capability lands through the remaining PR sequence in `docs/work-orders/`.

### Run (development)

```bash
# Create and activate a virtual environment (first time only)
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install fastapi "uvicorn[standard]" pytest httpx
pip install -e .

# Start the server
uvicorn cpu_yolo_openai.api.app:app --host 0.0.0.0 --port 8000

# Verify
curl http://localhost:8000/healthz
# → {"status":"ok"}
```

### Test

```bash
pytest
```

## Intended usage (target shape, once PR-1…PR-7 land)

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="<FIXED_KEY>")

resp = client.chat.completions.create(
    model="yolov8n",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "detect"},
            {"type": "image_url",
             "image_url": {"url": "data:image/jpeg;base64,<BASE64_BYTES>"}},
        ],
    }],
)

# resp.choices[0].message.content is a JSON string of detections.
# Schema: docs/detection-schema.md
```

The text part of the message is ignored; only the attached image is processed.

## Configuration

Copy `.env.example` to `.env` and set values. The service reads configuration
from environment variables only.

| Variable | Meaning |
|---|---|
| `API_KEY` | The single fixed bearer token clients must present |
| `DEFAULT_MODEL` | Default YOLO weight when a request's `model` is the default alias |
| `MAX_IMAGE_BYTES` | Upper bound on decoded image payload size |

`.env` is gitignored. Never commit the key.

## Repository layout

```
.
├── AGENTS.md                 # Project constitution (authoritative law)
├── CLAUDE.md                 # Aligned entry point for Claude Code
├── README.md
├── requirements.txt          # Declared stack (chosen during discovery)
├── pyproject.toml
├── .env.example
├── .gitignore
├── docs/
│   ├── architecture.md       # Architecture note
│   ├── compatibility-matrix.md
│   ├── detection-schema.md
│   ├── non-goals.md
│   └── work-orders/
│       └── PR-1-skeleton.md  # First bounded work order
├── src/cpu_yolo_openai/
│   ├── api/                  # FastAPI routes (PR-1, PR-6)
│   ├── auth/                 # Fixed-key bearer validation (PR-2)
│   ├── schemas/              # Pydantic request/response models (PR-3)
│   ├── imaging/              # base64 data URI decode (PR-4)
│   └── detector/            # Detector interface + Ultralytics impl (PR-5)
├── tests/                    # pytest suite
├── models/                   # YOLO weights (gitignored; not committed)
└── assets/fixtures/          # Test fixture images
```

## License note

The chosen v1 inference backend (Ultralytics) is **AGPL-3.0**, whose network-use
clause may apply to a network-served deployment. For internal single-box use this
is generally fine; for any exposure beyond your own team, verify the licensing
obligation (or plan the ONNX Runtime backend swap, which the architecture keeps
to a single bounded PR). This project provides no legal advice.

## Development

See `AGENTS.md` for the working rules. In short: disposable execution VM, one
task per PR, tests with every change, never commit secrets, follow the work-order
sequence.
