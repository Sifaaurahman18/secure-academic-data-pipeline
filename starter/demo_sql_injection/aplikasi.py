"""HTTP dan berkas tampilan untuk demo lokal P07."""

from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .basis_data import bandingkan, status_basis_data
from .konfigurasi import Pengaturan


STATIS = Path(__file__).resolve().parent / "statis"


class Pencarian(BaseModel):
    masukan: str = Field(min_length=1, max_length=1000)


def buat_aplikasi(pengaturan: Pengaturan) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]"])

    @app.middleware("http")
    async def batasi_asal(request: Request, call_next):
        origin = request.headers.get("origin")
        if request.method == "POST":
            if request.headers.get("sec-fetch-site") not in (None, "same-origin", "none"):
                return JSONResponse({"detail": "Permintaan harus berasal dari halaman demo lokal."}, status_code=403)
            if origin:
                parsed = urlsplit(origin)
                if parsed.scheme != "http" or parsed.netloc != request.headers.get("host"):
                    return JSONResponse({"detail": "Asal permintaan tidak sesuai dengan demo lokal."}, status_code=403)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "connect-src 'self'; img-src 'self'; frame-ancestors 'none'; "
            "form-action 'self'; base-uri 'none'"
        )
        return response

    @app.get("/")
    def halaman():
        return FileResponse(STATIS / "index.html")

    @app.get("/api/status")
    def status():
        return status_basis_data(pengaturan)

    @app.post("/api/bandingkan")
    def pencarian(isi: Pencarian):
        return bandingkan(pengaturan, isi.masukan)

    app.mount("/statis", StaticFiles(directory=STATIS), name="statis")
    return app
