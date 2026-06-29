from fastapi import FastAPI

app = FastAPI(title="cpu-yolo-openai")


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
