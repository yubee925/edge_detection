# Sobel 엣지 검출 웹 서비스

이미지를 업로드하면 Sobel 엣지 검출 결과(PNG)를 미리 보고 다운로드할 수 있는 간단한 Flask 웹 서비스입니다.

## 설치

```bash
python -m pip install -r requirements.txt
```

## 실행

```bash
python app.py
```

브라우저에서 http://127.0.0.1:5000 에 접속한 뒤 이미지를 선택하고 **엣지 검출** 버튼을 누르세요.

- 지원 형식: png, jpg, jpeg, bmp, gif, webp, tiff
- 최대 파일 크기: 20MB

> **macOS 참고:** macOS의 AirPlay 수신 모드가 5000번 포트를 사용하므로 접속 시 403 오류가 나거나 서버가 뜨지 않을 수 있습니다. 이 경우 `PORT=5001 python app.py` 로 다른 포트를 쓰거나, 시스템 설정 → 일반 → AirDrop 및 Handoff → 'AirPlay 수신 모드'를 끄세요.

## 배포

Render(render.com) 배포 방법은 [DEPLOY.md](DEPLOY.md)를 참고하세요. (배포 시 `gunicorn app:app --bind 0.0.0.0:$PORT`)

## API

`POST /upload` — multipart 필드 `file`에 이미지를 담아 보내면 `<원본이름>_edges.png`를 첨부파일로 반환합니다.

```bash
curl -F "file=@photo.jpg" -OJ http://127.0.0.1:5000/upload
```

오류 시 JSON(`{"error": "..."}`)과 함께 400(파일 없음/잘못된 형식/손상된 이미지) 또는 413(용량 초과)을 반환합니다.

## 파일 구성

- `app.py` — Flask 웹 서버
- `edge_detection.py` — Sobel 엣지 검출 모듈 (`sobel_edge_detection(bytes) -> PNG bytes`)
- `templates/index.html` — 업로드 페이지
- `render.yaml`, `.python-version` — Render 배포 설정
