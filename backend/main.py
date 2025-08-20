from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
import os
import moviepy.editor as mp
from ai_services import video_ai

app = FastAPI()

UPLOAD_DIR = "videos"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Serve uploaded videos and generated SRT files so frontend can access them
app.mount("/videos", StaticFiles(directory=UPLOAD_DIR), name="videos")

@app.post("/upload/")
async def upload_video(file: UploadFile = File(...)):
    file_location = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_location, "wb") as f:
        f.write(await file.read())
    return {"filename": file.filename, "path": file_location}

@app.post("/trim/")
async def trim_video(
    filename: str = Form(...),
    start: float = Form(...),
    end: float = Form(...)
):
    input_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(input_path):
        raise HTTPException(status_code=404, detail="File not found")
    output_path = os.path.join(UPLOAD_DIR, f"trim_{filename}")
    clip = mp.VideoFileClip(input_path).subclip(start, end)
    clip.write_videofile(output_path, codec="libx264")
    return {"output_file": output_path}

@app.post("/transcribe/")
async def transcribe_video_endpoint(filename: str = Form(...)):
    input_path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(input_path):
        raise HTTPException(status_code=404, detail="File not found")

    srt_path = os.path.join(UPLOAD_DIR, f"{os.path.splitext(filename)[0]}.srt")
    result = video_ai.transcribe_video(input_path, srt_path=srt_path)
    # Return transcription text and a URL to download the generated SRT
    return {"text": result.get("text", ""), "srt_url": f"/videos/{os.path.basename(srt_path)}"}