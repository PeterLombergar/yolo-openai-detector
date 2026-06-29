# Detection Output Schema

The assistant message `content` returned by `POST /v1/chat/completions` is a
**JSON string**. When parsed, it conforms to the schema below. This is repo
truth; any PR changing the output shape updates this file in the same PR.

## Shape

```json
{
  "detections": [
    {
      "label": "person",
      "confidence": 0.91,
      "box": { "x1": 34.0, "y1": 12.5, "x2": 210.7, "y2": 480.0 }
    }
  ],
  "image": { "width": 640, "height": 480 },
  "model": "yolov8n"
}
```

## Fields

| Path | Type | Meaning |
|---|---|---|
| `detections` | array | Zero or more detected objects. Empty array if none. |
| `detections[].label` | string | COCO class name (e.g. `person`, `car`). |
| `detections[].confidence` | float | Detection confidence in `[0, 1]`. |
| `detections[].box` | object | Bounding box in **pixel** coordinates of the input image. |
| `detections[].box.x1` | float | Left edge (pixels). |
| `detections[].box.y1` | float | Top edge (pixels). |
| `detections[].box.x2` | float | Right edge (pixels). |
| `detections[].box.y2` | float | Bottom edge (pixels). |
| `image.width` | int | Decoded input image width in pixels. |
| `image.height` | int | Decoded input image height in pixels. |
| `model` | string | The resolved YOLO weight alias used for inference. |

## Conventions

- Box coordinates are **absolute pixels** in the input image's own dimensions,
  origin at the top-left, `x` rightward, `y` downward. `x2 > x1`, `y2 > y1`.
- Confidence is the model's score, not calibrated probability.
- An image with no detections returns `"detections": []` — this is success
  (`200`), not an error.
- Labels are the model's native class names (COCO for the default weights).
- The schema is **stable**: fields are added only via a documented change here.
