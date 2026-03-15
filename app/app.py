import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import StreamingResponse
import io

app = FastAPI()

@app.post("/tryon/")
async def try_on(body: UploadFile = File(...), shirt: UploadFile = File(...)):
    # Read body image
    body_bytes = await body.read()
    body_np = np.frombuffer(body_bytes, np.uint8)
    body_img = cv2.imdecode(body_np, cv2.IMREAD_COLOR)

    # Read shirt image
    shirt_bytes = await shirt.read()
    shirt_np = np.frombuffer(shirt_bytes, np.uint8)
    shirt_img = cv2.imdecode(shirt_np, cv2.IMREAD_UNCHANGED)

    # Determine where to place shirt
    x_offset, y_offset = 50, 50  # top-left corner
    shirt_h, shirt_w = shirt_img.shape[:2]

    # Make sure overlay area is inside body image
    body_h, body_w = body_img.shape[:2]
    if y_offset + shirt_h > body_h:
        shirt_h = body_h - y_offset
        shirt_img = cv2.resize(shirt_img, (shirt_w, shirt_h))
    if x_offset + shirt_w > body_w:
        shirt_w = body_w - x_offset
        shirt_img = cv2.resize(shirt_img, (shirt_w, shirt_h))

    # Overlay shirt
    body_img[y_offset:y_offset+shirt_h, x_offset:x_offset+shirt_w] = shirt_img

    # Convert to bytes and return
    _, buffer = cv2.imencode(".jpg", body_img)
    return StreamingResponse(io.BytesIO(buffer.tobytes()), media_type="image/jpeg")