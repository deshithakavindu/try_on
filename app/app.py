import io
import os
import tempfile
from PIL import Image
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import StreamingResponse, JSONResponse
from gradio_client import Client, handle_file

app = FastAPI()

@app.post("/tryon/")
async def try_on(body: UploadFile = File(...), shirt: UploadFile = File(...)):
    body_bytes = await body.read()
    shirt_bytes = await shirt.read()

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as body_f:
        body_f.write(body_bytes)
        body_path = body_f.name

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as shirt_f:
        shirt_f.write(shirt_bytes)
        shirt_path = shirt_f.name

    try:
        print("⏳ Connecting to Hugging Face IDM-VTON...")
        client = Client("yisol/IDM-VTON")

        print("⏳ Sending images to model...")

        # ✅ Use positional args to avoid dict= conflict with Python built-in
        result = client.predict(
            {
                "background": handle_file(body_path),  # ✅ handle_file for body too
                "layers":     [],
                "composite":  None
            },
            handle_file(shirt_path),    # garm_img
            "upper body shirt",         # garment_des
            True,                       # is_checked
            True,                       # is_checked_crop
            20,                         # denoise_steps (lower = faster)
            42,                         # seed
            api_name="/tryon"
        )

        print(f"✅ Success! Output: {result[0]}")

        output_path = result[0]
        result_img  = Image.open(output_path)

        buf = io.BytesIO()
        result_img.save(buf, format="JPEG")
        buf.seek(0)
        return StreamingResponse(buf, media_type="image/jpeg")

    except Exception as e:
        print(f"❌ Error: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

    finally:
        try:
            os.unlink(body_path)
            os.unlink(shirt_path)
        except:
            pass