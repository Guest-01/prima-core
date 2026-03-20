import asyncio
import logging
import os
import shutil
import tempfile
import time
from pathlib import Path

from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    level=logging.INFO,
)
logger = logging.getLogger("prima-core")

app = FastAPI(title="prima-core", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_CONCURRENT = int(os.environ.get("MAX_CONCURRENT", os.cpu_count() or 2))
_semaphore = asyncio.Semaphore(MAX_CONCURRENT)


def _warmup():
    from homr.main import download_weights
    download_weights(use_gpu_inference=False)


def _run_homr(img_path: str) -> str:
    from homr.main import process_image, ProcessingConfig
    from homr.music_xml_generator import XmlGeneratorArguments

    config = ProcessingConfig(
        enable_debug=False,
        enable_cache=False,
        write_staff_positions=False,
        read_staff_positions=False,
        selected_staff=-1,
        use_gpu_inference=False,
    )
    xml_args = XmlGeneratorArguments()
    process_image(img_path, config, xml_args)
    return img_path.rsplit(".", 1)[0] + ".musicxml"


@app.on_event("startup")
async def startup():
    logger.info("모델 사전 로딩 시작")
    await asyncio.to_thread(_warmup)
    logger.info("모델 사전 로딩 완료 (MAX_CONCURRENT=%d)", MAX_CONCURRENT)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/v1/omr/process")
async def process_omr(file: UploadFile):
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"허용되지 않는 파일 형식입니다. 허용: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    logger.info("OMR 요청 수신: %s", file.filename)
    tmp_dir = tempfile.mkdtemp()
    try:
        img_path = Path(tmp_dir) / file.filename
        img_path.write_bytes(await file.read())

        start = time.time()
        async with _semaphore:
            musicxml_path = await asyncio.to_thread(
                _run_homr, str(img_path)
            )
        elapsed = time.time() - start
        logger.info("OMR 처리 완료: %s (%.2f초)", file.filename, elapsed)

        musicxml_content = Path(musicxml_path).read_text(encoding="utf-8")
        return Response(
            content=musicxml_content,
            media_type="application/vnd.recordare.musicxml+xml",
        )
    except Exception:
        logger.exception("OMR 처리 실패: %s", file.filename)
        raise
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
