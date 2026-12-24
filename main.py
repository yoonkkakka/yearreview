"""올해 결산 생성기.  사용법: python main.py "D:\\작업폴더" [--year 2026]"""
import argparse
import json
import os
import sys
import webbrowser
from datetime import date
from pathlib import Path

from render import render
from scan import scan
from upload import DEFAULT_SERVER, UploadError, build_body, upload

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description="작업 폴더로 올해 결산 만들기")
    parser.add_argument("folder", nargs="?", default=os.environ.get("YEAR_REVIEW_TARGET"))
    parser.add_argument("--year", type=int, default=date.today().year
                        if date.today().month > 1 else date.today().year - 1)
    parser.add_argument("--out", help="결과 파일 경로")
    parser.add_argument("--no-open", action="store_true", help="브라우저를 열지 않음")
    parser.add_argument("--upload", action="store_true", help="결과를 FastAPI 서버에 저장")
    args = parser.parse_args()

    folder = args.folder or input("스캔할 폴더 경로: ")
    folder = os.path.expanduser(folder.strip().strip('"'))
    if not os.path.isdir(folder):
        sys.exit(f"폴더를 찾을 수 없습니다: {folder}")

    exclude, send, server = [], args.upload, DEFAULT_SERVER
    config = HERE / "config.json"
    if config.exists():
        try:
            settings = json.loads(config.read_text(encoding="utf-8-sig"))
            exclude = settings.get("exclude", [])
            send = send or settings.get("upload") is True
            server = settings.get("server") or server
        except (ValueError, AttributeError):
            sys.exit('config.json 형식이 잘못되었습니다. 경로의 \\ 는 / 로 적어 주세요.')

    print("폴더를 훑는 중입니다...")
    projects, stats = scan(folder, args.year, exclude, skip_paths=[str(HERE), str(HERE / "output"), str(HERE / "docs")])
    for p in projects:
        print(f"  {p['name']}: {p['files']}개")

    out = Path(args.out) if args.out else HERE / "output" / f"{args.year}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(projects, stats, args.year, os.path.abspath(folder)),
                   encoding="utf-8", errors="replace")
    print(f"\n완료: {out}")
    if not args.no_open:
        webbrowser.open(out.resolve().as_uri())
    if send:
        try:
            upload(server, build_body(projects, stats, args.year, os.path.abspath(folder)))
        except UploadError as e:
            sys.exit(f"HTML은 만들었지만 서버에 저장하지 못했습니다. {e}")
        print("서버에 저장했습니다.")


if __name__ == "__main__":
    main()
