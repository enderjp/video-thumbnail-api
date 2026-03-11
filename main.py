from __future__ import annotations

import os
import tempfile
from pathlib import Path

import cv2
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

app = FastAPI(title="Video Thumbnail API", version="1.0.0")


@app.get("/")
def healthcheck() -> dict[str, str]:
    return {"status": "ok", "message": "API lista. Usa POST /thumbnail"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/thumbnail")
async def create_thumbnail(
    video: UploadFile = File(...),
    second: float = 1.0,
) -> FileResponse:
    if second < 0:
        raise HTTPException(status_code=400, detail="'second' debe ser >= 0")

    suffix = Path(video.filename or "video.mp4").suffix or ".mp4"
    temp_video_fd, temp_video_path = tempfile.mkstemp(suffix=suffix)
    os.close(temp_video_fd)

    temp_thumb_fd, temp_thumb_path = tempfile.mkstemp(suffix=".jpg")
    os.close(temp_thumb_fd)

    try:
        content = await video.read()
        if not content:
            raise HTTPException(status_code=400, detail="El archivo de video esta vacio")

        with open(temp_video_path, "wb") as f:
            f.write(content)

        capture = cv2.VideoCapture(temp_video_path)
        if not capture.isOpened():
            raise HTTPException(status_code=400, detail="No se pudo abrir el video")

        fps = capture.get(cv2.CAP_PROP_FPS)
        if fps <= 0:
            fps = 30

        frame_index = int(second * fps)
        capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)

        success, frame = capture.read()
        capture.release()

        if not success or frame is None:
            raise HTTPException(
                status_code=400,
                detail="No se pudo extraer un frame en ese segundo",
            )

        write_success = cv2.imwrite(temp_thumb_path, frame)
        if not write_success:
            raise HTTPException(status_code=500, detail="No se pudo guardar el thumbnail")

        # Elimina archivos temporales cuando termine de enviarse la respuesta.
        task = BackgroundTask(_cleanup_files, [temp_video_path, temp_thumb_path])
        return FileResponse(
            path=temp_thumb_path,
            media_type="image/jpeg",
            filename="thumbnail.jpg",
            background=task,
        )

    except HTTPException:
        _cleanup_files([temp_video_path, temp_thumb_path])
        raise
    except Exception as exc:
        _cleanup_files([temp_video_path, temp_thumb_path])
        raise HTTPException(status_code=500, detail=f"Error interno: {exc}") from exc


def _cleanup_files(paths: list[str]) -> None:
    for path in paths:
        try:
            if os.path.exists(path):
                os.remove(path)
        except OSError:
            pass
