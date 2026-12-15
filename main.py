
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.background import BackgroundTask
from PIL import Image
from rembg import remove, new_session
from pdf2docx import Converter
import io
import qrcode
import tempfile
import os

app = FastAPI(title="R Technology API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Background remover model
session = None


@app.get("/")
def home():
    return {
        "message": "R Technology Python API is Running!"
    }


# IMAGE COMPRESSOR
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


# QR CODE GENERATOR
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


# BACKGROUND REMOVER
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


# PDF TO EDITABLE WORD
@app.post("/pdf-to-word")
async def pdf_to_word(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Please upload a PDF file")

    temp_dir = tempfile.mkdtemp(prefix="rtechnology_")
    pdf_path = os.path.join(temp_dir, "input.pdf")
    docx_path = os.path.join(temp_dir, "converted.docx")

    try:
        content = await file.read()

        if not content:
            raise HTTPException(400, "Empty PDF file")

        if len(content) > 25 * 1024 * 1024:
            raise HTTPException(413, "PDF must be under 25 MB")

        with open(pdf_path, "wb") as f:
            f.write(content)

        converter = Converter(pdf_path)

        try:
            converter.convert(docx_path)
        finally:
            converter.close()

        if not os.path.exists(docx_path):
            raise RuntimeError("DOCX generation failed")

        filename = os.path.splitext(file.filename)[0] + "-editable.docx"

        return FileResponse(
            docx_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename=filename,
            background=BackgroundTask(
                lambda: __import__("shutil").rmtree(temp_dir, ignore_errors=True)
            )
        )

    except HTTPException:
        raise
    except Exception as e:
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise HTTPException(500, "PDF conversion failed: " + str(e))
        
