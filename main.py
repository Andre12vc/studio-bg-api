from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import Response
from rembg import remove, new_session
from PIL import Image
import io
import gc

app = FastAPI(title="Studio BG API")
session = new_session("isnet-general-use")

@app.get("/")
def ping():
    return {"status": "ready", "engine": "isnet-general-use"}

@app.post("/remove-bg")
async def remove_bg(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Envía una imagen válida.")

    try:
        raw_bytes = await file.read()
        img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
        img.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
        result = remove(img, session=session)

        out_buffer = io.BytesIO()
        result.save(out_buffer, format="PNG", optimize=True)
        out_buffer.seek(0)
        
        del img, result
        gc.collect()
        
        return Response(content=out_buffer.getvalue(), media_type="image/png")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))