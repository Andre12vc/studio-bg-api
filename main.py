import gc
import io
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import Response
from PIL import Image
from rembg import remove, new_session

app = FastAPI(title="Studio BG API")
session = None

def get_session():
    global session
    if session is None:
        session = new_session("u2netp")
    return session

@app.get("/")
def health_check():
    return {"status": "ok", "model": "u2netp"}

@app.post("/remove-bg")
async def remove_bg(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        input_image = Image.open(io.BytesIO(contents)).convert("RGBA")

        # Limitar resolución máxima para proteger los 512 MB de RAM
        max_size = 1280
        if max(input_image.size) > max_size:
            input_image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)

        output_image = remove(input_image, session=get_session())

        buf = io.BytesIO()
        output_image.save(buf, format="PNG")
        result_bytes = buf.getvalue()

        del contents, input_image, output_image, buf
        gc.collect()

        return Response(content=result_bytes, media_type="image/png")
    except Exception as e:
        gc.collect()
        raise HTTPException(status_code=500, detail=str(e))