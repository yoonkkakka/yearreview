# 올해 결산 생성기

작업 폴더를 훑어 올해 손댄 것을 HTML 한 페이지로 보여줍니다.

## 준비

Python 3.8 이상이 필요합니다. HTML만 만들 때는 추가 설치가 없습니다.
설치할 때 "Add python.exe to PATH"를 체크하세요.

## 실행 (Windows)

1. ZIP 압축을 풉니다.
2. 스캔할 폴더를 `run.bat` 위에 끌어다 놓습니다.
   또는 `run.bat`을 실행한 뒤 폴더 경로를 입력합니다.
3. 결과가 브라우저로 열리고 `output` 폴더에 저장됩니다.

명령어로 실행:

    python main.py "D:\Projects" --year 2026

## 제외할 폴더

`config.json`에 폴더 이름이나 전체 경로를 적습니다. 경로는 `/`를 씁니다.

    { "exclude": ["downloads", "D:/Projects/sample-assets"] }

## 결과를 서버에 저장 (선택)

FastAPI 서버를 켜 두고 결과를 저장합니다. Python 3.10 이상이 필요합니다.

    pip install -r requirements-server.txt
    python server.py

다른 창에서:

    python main.py "D:\Projects" --upload

`run.bat`으로 실행할 때도 저장하려면 `config.json`에 `"upload": true`를 추가합니다.

8000번 포트를 다른 프로그램이 쓰고 있으면 `python server.py 8765`처럼 켜고,
`config.json`에 `"server": "http://127.0.0.1:8765"`를 추가합니다.

저장 위치는 `output/reviews.db`이고, 같은 연도와 폴더는 덮어씁니다.
조회는 http://127.0.0.1:8000/docs 에서 할 수 있습니다. 서버는 내 컴퓨터에서만 접속됩니다.

## GitHub 커밋 기록 보기

서버를 켠 뒤 http://127.0.0.1:8765 에서 저장소 링크를 넣습니다. 최근 500개까지 보여줍니다.
비공개 저장소는 서버를 켜기 전에 환경 변수 `GITHUB_TOKEN`(읽기 권한)을 설정합니다.
이때는 저장소 이름이 GitHub로 전송됩니다.

## GitHub Pages

https://yoonkkakka.github.io/yearreview/

    python pages.py "D:\Projects" --repo yoonkkakka/yearreview

`docs` 폴더를 만든 뒤 커밋하고 푸시합니다. 공개되는 페이지이므로 프로젝트 이름과 README 첫 줄을 확인하세요.

## 알아둘 점

- 파일의 마지막 수정일로 판단합니다. 올해의 작업량이 아니라 올해 손댄 것입니다.
- 모든 종류의 파일을 셉니다. `node_modules`, Unity `Library` 같은 생성 폴더는 뺍니다.
- 원본 파일은 읽기만 합니다. 인터넷에 접속하는 것은 GitHub 커밋 기록을 볼 때뿐입니다.
