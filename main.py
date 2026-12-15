
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse
from PIL import Image
import io
import qrcode

app = FastAPI(title="R Technology API")

@app.get("/")
def home():
    return {
        "message": "R Technology Python API is Running!"
    }

@app.post("/compress-image")
async def compress_image(file: UploadFile = File(...)):
    image = Image.open(file.file).convert("RGB")
    output = io.BytesIO()
    image.save(output, format="JPEG", quality=60)
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="image/jpeg"
    )

@app.get("/qr-code")
def qr_code(text: str):
    img = qrcode.make(text)
    output = io.BytesIO()
    img.save(output, format="PNG")
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="image/png"
    )
  
