# Render 배포 가이드

이 문서는 이 프로젝트를 GitHub에 올리고 [Render](https://render.com)의 **Python Web Service**로 배포하는 방법을 설명합니다.

## 0. 배포 관련 파일

| 파일 | 역할 |
|---|---|
| `requirements.txt` | 의존성 (flask, numpy, pillow, gunicorn) |
| `.python-version` | Python 버전 고정 (`3.13`) — Render가 자동으로 읽음 |
| `render.yaml` | Render Blueprint 설정 |
| `.gitignore` | 캐시/가상환경 등 커밋 제외 목록 |

## 1. GitHub에 올리기

1. GitHub에서 새 저장소를 만듭니다 (예: `sobel-edge-detection`). README 등은 추가하지 않고 빈 저장소로 생성합니다.
2. 프로젝트 폴더에서 다음을 실행합니다 (경로에 공백이 있으니 따옴표 필수):

```bash
cd "/Users/yubyeong-ug/Desktop/edge detection"
git init
git add app.py edge_detection.py templates requirements.txt .python-version render.yaml .gitignore README.md DEPLOY.md
git commit -m "Sobel edge detection web service"
git branch -M main
git remote add origin https://github.com/<내-아이디>/sobel-edge-detection.git
git push -u origin main
```

> 테스트용 스크린샷(`스크린샷 ... .png`)은 배포에 필요 없으므로 위 명령에서는 제외했습니다. 전부 올리려면 `git add .` 을 사용하세요.

## 2-A. Blueprint(render.yaml)로 배포 (권장)

1. Render 대시보드 → **New +** → **Blueprint**
2. GitHub 계정을 연결하고 위 저장소를 선택
3. Render가 `render.yaml`을 읽어 `sobel-edge-detection` 서비스를 보여주면 **Apply** 클릭
4. 빌드가 끝나면 `https://sobel-edge-detection-xxxx.onrender.com` 형태의 주소로 접속

`render.yaml` 내용:

```yaml
services:
  - type: web
    name: sobel-edge-detection
    runtime: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn app:app --bind 0.0.0.0:$PORT --timeout 120 --workers 1
```

## 2-B. 수동으로 Web Service 생성

Render 대시보드 → **New +** → **Web Service** → 저장소 선택 후 아래처럼 입력합니다.

| 항목 | 값 |
|---|---|
| Name | `sobel-edge-detection` (자유) |
| Language / Runtime | `Python 3` |
| Branch | `main` |
| Root Directory | (비워둠) |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app --bind 0.0.0.0:$PORT --timeout 120 --workers 1` |
| Instance Type | `Free` |

**Create Web Service** 를 누르면 빌드와 배포가 시작됩니다. Python 버전은 `.python-version` 파일(3.13)을 따릅니다.

## 3. 무료 플랜 주의사항

- **슬립(spin-down) / 콜드 스타트**: 약 15분간 요청이 없으면 서비스가 잠들고, 다음 첫 요청 때 깨어나느라 수십 초~1분 정도 걸릴 수 있습니다.
- **메모리 약 512MB 제한**: 매우 큰 이미지(수천만 픽셀)는 numpy 연산 중 메모리가 부족해 워커가 종료될 수 있습니다. 그래서 워커는 1개(`--workers 1`)로 두었고, 업로드는 20MB로 제한됩니다. 문제가 되면 더 작은 이미지를 사용하거나 유료 인스턴스로 올리세요.
- **처리 시간**: CPU가 느려 큰 이미지는 시간이 걸리므로 gunicorn `--timeout 120`(초)으로 설정했습니다.
- **임시 파일시스템(ephemeral)**: 재배포/재시작 시 디스크 내용이 사라집니다. 이 앱은 업로드/결과를 전부 메모리에서 처리하고 디스크에 저장하지 않으므로 문제없습니다. 앞으로 기능을 추가할 때도 파일을 디스크에 저장하지 않도록 하세요.

## 4. 로그 확인

- 서비스 페이지 → **Logs** 탭: 빌드 로그와 실행 로그(gunicorn 출력, 에러 트레이스백)를 실시간으로 볼 수 있습니다.
- **Events** 탭: 배포 성공/실패, 재시작 이력.
- **Metrics** 탭: 메모리/CPU 사용량 (메모리 초과 여부 확인).

## 5. 문제 해결

| 증상 | 원인 / 해결 |
|---|---|
| 빌드 실패: `No matching distribution` | Python 버전 문제. `.python-version`이 커밋되었는지 확인. |
| `ModuleNotFoundError: edge_detection` | `edge_detection.py`가 커밋되지 않음. `git add edge_detection.py` 후 push. |
| `TemplateNotFound: index.html` | `templates/` 폴더가 커밋되지 않음. |
| `Failed to find attribute 'app' in 'app'` | Start Command가 `gunicorn app:app ...` 인지 확인. |
| 배포 후 "No open ports detected" | Start Command에 `--bind 0.0.0.0:$PORT` 가 빠졌는지 확인. |
| `WORKER TIMEOUT` 로그 | 이미지가 너무 커서 처리 시간 초과. 작은 이미지를 쓰거나 `--timeout` 증가. |
| 로그에 `Worker ... was sent SIGKILL! Perhaps out of memory?` / 502 | 메모리(512MB) 초과. 이미지 크기를 줄이거나 인스턴스 업그레이드. |
| 첫 접속이 매우 느림 | 무료 플랜 콜드 스타트. 정상 동작입니다. |
| 413 오류 | 업로드 파일이 20MB 초과. |

코드를 수정한 뒤 `git push` 하면 Render가 자동으로 다시 배포합니다 (Auto-Deploy 기본 활성).
