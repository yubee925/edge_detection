"""Sobel 엣지 검출 웹 서비스.

GET  /        업로드 페이지
POST /upload  이미지(multipart 필드 'file')를 받아 엣지 검출 결과 PNG를 첨부파일로 반환
"""
import io
import os

from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.exceptions import RequestEntityTooLarge

from edge_detection import sobel_edge_detection

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "gif", "webp", "tiff"}
MAX_UPLOAD_MB = 20

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024
app.json.ensure_ascii = False  # 한글 오류 메시지를 그대로 출력


def _extension(filename: str) -> str:
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""


def _error(message: str, status: int):
    return jsonify(error=message), status


@app.get("/")
def index():
    return render_template(
        "index.html",
        allowed=", ".join(sorted(ALLOWED_EXTENSIONS)),
        max_mb=MAX_UPLOAD_MB,
    )


@app.post("/upload")
def upload():
    file = request.files.get("file")
    if file is None or not file.filename:
        return _error("업로드할 이미지 파일을 선택해 주세요.", 400)

    # 경로 구분자를 제거하고 원본 이름(한글 포함)은 유지
    filename = os.path.basename(file.filename.replace("\\", "/"))
    ext = _extension(filename)
    if ext not in ALLOWED_EXTENSIONS:
        return _error(
            f"지원하지 않는 파일 형식입니다. 허용 확장자: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
            400,
        )

    data = file.read()
    if not data:
        return _error("빈 파일입니다. 다른 이미지를 선택해 주세요.", 400)

    try:
        png_bytes = sobel_edge_detection(data)
    except ValueError:
        return _error("이미지를 읽을 수 없습니다. 올바른 이미지 파일인지 확인해 주세요.", 400)

    stem = filename.rsplit(".", 1)[0] or "image"
    return send_file(
        io.BytesIO(png_bytes),
        mimetype="image/png",
        as_attachment=True,
        download_name=f"{stem}_edges.png",
    )


@app.errorhandler(RequestEntityTooLarge)
def too_large(_e):
    return _error(f"파일이 너무 큽니다. 최대 {MAX_UPLOAD_MB}MB까지 업로드할 수 있습니다.", 413)


if __name__ == "__main__":
    # 로컬 개발용. 배포(Render)에서는 gunicorn app:app 으로 실행합니다.
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)
