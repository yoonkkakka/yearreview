"""GitHub Pages에 올릴 정적 페이지를 docs/ 에 만든다.

사용법: python pages.py "D:\\작업폴더" [--year 2026] [--repo 사용자/저장소]
만든 페이지는 누구나 볼 수 있으니 올리기 전에 내용을 확인한다.
"""
import argparse
import json
import os
from datetime import date
from html import escape
from pathlib import Path

from github_history import PAGE
from render import render
from scan import scan

HERE = Path(__file__).resolve().parent

# 서버의 /commits 대신 방문자의 브라우저가 GitHub에 직접 요청한다. 공개 저장소만 보인다.
STATIC_LOAD = r"""async function load(link) {
  const match = link.trim().match(/^(?:(?:https?:\/\/)?(?:www\.)?github\.com\/)?([A-Za-z0-9-]+)\/([A-Za-z0-9._-]+?)(?:\.git)?(?:[\/?#].*)?$/);
  if (!match || match[2] === "." || match[2] === "..") throw new Error("https://github.com/사용자/저장소 형식의 링크를 넣어 주세요.");
  const repo = `${match[1]}/${match[2]}`, commits = [];
  for (let page = 1; page <= 5; page++) {
    const response = await fetch(`https://api.github.com/repos/${repo}/commits?per_page=100&page=${page}`);
    if (response.status === 409) break;
    if (response.status === 404) throw new Error("공개 저장소를 찾을 수 없습니다.");
    if (!response.ok) throw new Error("GitHub 요청 한도를 넘었거나 오류가 났습니다. 잠시 후 다시 해 주세요.");
    const items = await response.json();
    for (const item of items) commits.push({sha: item.sha.slice(0, 7), url: item.html_url,
      message: item.commit.message.split("\n")[0], author: item.commit.author?.name ?? "",
      date: item.commit.author?.date ?? ""});
    if (items.length < 100) return {repo, commits, more: false};
  }
  return {repo, commits, more: commits.length === 500};
}
"""


def commits_page(repo):
    server_load = """    const response = await fetch("/commits?url=" + encodeURIComponent(link));
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail);
"""
    changes = [
        (server_load, "    const data = await load(link);\n"),
        ('<a href="/report">', '<a href="./">'),
        ("async function show(link) {", STATIC_LOAD + "async function show(link) {"),
        ('const saved = new URLSearchParams(location.search).get("repo");',
         'const saved = new URLSearchParams(location.search).get("repo") || '
         + json.dumps(repo).replace("<", "\\u003c") + ";"),
    ]
    page = PAGE
    for old, new in changes:
        if old not in page:
            raise SystemExit("github_history.py의 화면이 바뀌었습니다. pages.py도 맞춰 주세요.")
        page = page.replace(old, new)
    return page


def main():
    parser = argparse.ArgumentParser(description="GitHub Pages용 결산 만들기")
    parser.add_argument("folder")
    parser.add_argument("--year", type=int, default=date.today().year)
    parser.add_argument("--repo", default="", help="커밋 화면에 처음 보여줄 저장소")
    args = parser.parse_args()
    folder = os.path.abspath(args.folder)
    if not os.path.isdir(folder):
        raise SystemExit(f"폴더를 찾을 수 없습니다: {folder}")

    config = HERE / "config.json"
    exclude = (json.loads(config.read_text(encoding="utf-8-sig")).get("exclude", [])
               if config.exists() else [])
    projects, stats = scan(folder, args.year, exclude,
                           skip_paths=[str(HERE / "output"), str(HERE / "docs")])
    # 공개되는 페이지라 전체 경로 대신 폴더 이름만 쓴다.
    report = render(projects, stats, args.year, os.path.basename(folder))
    link = f'<p><a style="color:var(--gold)" href="commits.html">{escape("커밋 기록 보기")}</a></p>'
    report = report.replace("</header>", link + "</header>", 1)

    docs = HERE / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "index.html").write_text(report, encoding="utf-8", errors="replace")
    (docs / "commits.html").write_text(commits_page(args.repo), encoding="utf-8")
    (docs / ".nojekyll").write_text("", encoding="utf-8")
    for p in projects:
        print(f"  {p['name']}: {p['files']}개  {p['readme']}")
    print(f"완료: {docs}")


if __name__ == "__main__":
    main()
