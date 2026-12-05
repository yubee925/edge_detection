# Sobel 엣지 검출 웹 서비스

이미지를 올리면 **Sobel 필터로 윤곽선(엣지)을 추출**해 바로 미리 보고 PNG로 내려받을 수 있는 Flask 웹 서비스입니다.

성균관대학교 주관 인문사회융합인재양성단(HUSS) 커뮤니티 프로그램 (2026.9)
— [집구해조](https://github.com/yubee925/jipguhaejo)를 만들기 전에, 웹 서비스를 처음부터 만들고 배포 준비까지 해본 프로젝트입니다.

![demo](image/demo.png)

## 주요 기능

- **Sobel 엣지 검출 직접 구현:** OpenCV 없이 numpy와 Pillow로 구현
  - 흑백 변환 → 가우시안 블러로 노이즈 완화 → 가로·세로 Sobel 필터 → 기울기 크기를 0~255로 정규화
  - 2차원 필터를 1차원 필터 두 번으로 나누어(분리형 커널) 계산량을 줄임
  - 투명 배경(PNG)은 흰 배경에 합성해 가짜 윤곽선이 생기지 않도록 처리
- **웹 화면:** 원본과 결과를 나란히 보여주고 결과 이미지를 다운로드
- **입력 검사:** 지원 형식(png, jpg, jpeg, bmp, gif, webp, tiff)과 최대 20MB 용량 확인, 손상된 이미지는 한글 오류 메시지로 안내
- **배포 설정:** Render 무료 플랜 배포 설정(`render.yaml`)과 배포 가이드([DEPLOY.md](DEPLOY.md)) 작성

## 기술 스택

Python · Flask · numpy · Pillow · gunicorn · HTML/JavaScript · Render

## 실행 방법

```bash
python -m pip install -r requirements.txt
python app.py
```

브라우저에서 http://127.0.0.1:5000 에 접속한 뒤 이미지를 선택하고 **엣지 검출** 버튼을 누르세요.

> **macOS 참고:** AirPlay 수신 모드가 5000번 포트를 쓰기 때문에 403 오류가 나면 `PORT=5001 python app.py`로 다른 포트를 쓰세요.

명령줄에서 바로 변환할 수도 있습니다.

```bash
python edge_detection.py input.jpg output.png
```

## API

`POST /upload` — multipart 필드 `file`에 이미지를 담아 보내면 `<원본이름>_edges.png`를 돌려줍니다.

```bash
curl -F "file=@photo.jpg" -OJ http://127.0.0.1:5000/upload
```

오류가 나면 JSON(`{"error": "..."}`)과 함께 400(파일 없음, 잘못된 형식, 손상된 이미지) 또는 413(용량 초과)을 반환합니다.

## 파일 구성

```
app.py                 Flask 웹 서버 (업로드 페이지, /upload API, 오류 처리)
edge_detection.py      Sobel 엣지 검출 모듈 (numpy 구현, 명령줄 실행 지원)
templates/index.html   업로드·결과 화면
render.yaml            Render 배포 설정
.python-version        Python 버전 (3.13)
DEPLOY.md              Render 배포 가이드
image/                 README 예시 화면
```
