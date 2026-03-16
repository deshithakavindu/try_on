import gradio as gr
import requests
from PIL import Image
import io

API_URL = "http://localhost:8080/tryon/"

def try_on_shirt(body_image, shirt_image):
    if body_image is None or shirt_image is None:
        return None, "⚠️ Please upload both images."

    def pil_to_bytes(img):
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return buf

    body_buf  = pil_to_bytes(body_image)
    shirt_buf = pil_to_bytes(shirt_image)

    try:
        print("⏳ Sending to API... waiting for result (1-2 mins)...")
        response = requests.post(
            API_URL,
            files={
                "body":  ("body.png", body_buf,  "image/png"),
                "shirt": ("shirt.png", shirt_buf, "image/png"),
            },
            timeout=(10, 600),  # ✅ (connect timeout, read timeout) = 10s, 600s
        )
        response.raise_for_status()

    except requests.exceptions.ConnectionError:
        return None, "❌ Cannot reach API. Make sure main.py is running."
    except requests.exceptions.ReadTimeout:
        return None, "❌ Request timed out. Try again."
    except requests.exceptions.HTTPError as e:
        return None, f"❌ Server error {e.response.status_code}: {e}"
    except Exception as e:
        return None, f"❌ Unexpected error: {e}"

    result_img = Image.open(io.BytesIO(response.content))
    return result_img, "✅ Try-on complete!"


with gr.Blocks(title="Virtual Try-On", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 👕 Virtual Shirt Try-On")
    gr.Markdown("⚠️ **Processing takes 1-2 minutes** — please wait after clicking!")

    with gr.Row():
        body_input  = gr.Image(type="pil", label="📷 Person / Body Photo")
        shirt_input = gr.Image(type="pil", label="👕 Shirt Image")

    tryon_btn = gr.Button("Try It On 🎽", variant="primary", size="lg")

    with gr.Row():
        output_img = gr.Image(label="🖼️ Result")
        status_box = gr.Textbox(label="Status", interactive=False, lines=2)

    tryon_btn.click(
        fn=try_on_shirt,
        inputs=[body_input, shirt_input],
        outputs=[output_img, status_box],
    )

    gr.Markdown("> **Tips:** Use a PNG shirt with a transparent background for best results.")

if __name__ == "__main__":
    demo.launch()