from fastapi import FastAPI, HTTPException

from cpu_yolo_openai.api.dependencies import openai_http_exception_handler

app = FastAPI(title="cpu-yolo-openai")
app.add_exception_handler(HTTPException, openai_http_exception_handler)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
