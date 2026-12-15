
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from PIL import Image
from rembg import remove, new_session
import io
import qrcode

app = FastAPI(title="R Technology API")

# Background remover model
session = None

@app.get("/")
def home():
    return {
        "message": "R Technology Python API is Running!"
    }

@app.post("/compress-image")
async def compress_image(file: UploadFile = File(...)):
    try:
        image = Image.open(file.file).convert("RGB")
        output = io.BytesIO()
        image.save(output, format="JPEG", quality=60)
        output.seek(0)

        return StreamingResponse(
            output,
            media_type="image/jpeg"
        )
    except Exception:
        raise HTTPException(400, "Invalid image file")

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

@app.post("/remove-bg")
async def remove_background(file: UploadFile = File(...)):
    global session

    try:
        image_data = await file.read()

        if len(image_data) > 10 * 1024 * 1024:
            raise HTTPException(413, "Image must be under 10 MB")

        if session is None:
            session = new_session("u2netp")

        result = remove(image_data, session=session)

        return StreamingResponse(
            io.BytesIO(result),
            media_type="image/png",
            headers={
                "Content-Disposition":
                'attachment; filename="rtechnology.png"'
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))
        
