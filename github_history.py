"""GitHub 저장소 링크로 커밋 기록을 가져온다. 표준 라이브러리만 사용한다."""
import json
import os
import re
import urllib.error
import urllib.request

from fun import DECO, FUN_CSS, FUN_JS
from render import CSS

MAX_PAGES = 5  # 한 번에 100개씩, 최근 500개까지
LINK = re.compile(r"^(?:(?:https?://)?(?:www\.)?github\.com/|git@github\.com:)?"
                  r"([A-Za-z0-9-]+)/([A-Za-z0-9._-]+?)(?:\.git)?(?:[/?#].*)?$")


class GitHubError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def parse_link(link):
    match = LINK.match(link.strip())
    if not match or match.group(2) in (".", ".."):
        raise GitHubError(400, "https://github.com/사용자/저장소 형식의 링크를 넣어 주세요.")
    return match.group(1), match.group(2)


def get_page(owner, repo, page):
    request = urllib.request.Request(
        f"https://api.github.com/repos/{owner}/{repo}/commits?per_page=100&page={page}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "year-review"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:  # 비공개 저장소용. 다른 주소로 넘어갈 때는 보내지 않는다.
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except urllib.error.HTTPError as e:
        if e.code == 409:  # 커밋이 없는 빈 저장소
            return []
        if e.code == 404:
            raise GitHubError(404, "저장소를 찾을 수 없습니다. 비공개라면 GITHUB_TOKEN이 필요합니다.")
        if e.code in (403, 429):
            raise GitHubError(429, "GitHub 요청 한도를 넘었거나 접근이 거절됐습니다. 잠시 후 다시 해 주세요.")
        raise GitHubError(502, f"GitHub 오류 (HTTP {e.code})")
    except (OSError, ValueError) as e:
        raise GitHubError(502, f"GitHub에 연결하지 못했습니다: {e}")


def history(link):
    owner, repo = parse_link(link)
    commits, more = [], False
    for page in range(1, MAX_PAGES + 1):
        items = get_page(owner, repo, page)
        for item in items:
            info = item["commit"]
            author = info.get("author") or {}
            lines = (info.get("message") or "").splitlines()
            commits.append({"sha": item["sha"][:7],
                            "url": f"https://github.com/{owner}/{repo}/commit/{item['sha']}",
                            "message": lines[0] if lines else "",
                            "author": author.get("name", ""), "date": author.get("date", "")})
        if len(items) < 100:
            break
    else:
        more = True
    return {"repo": f"{owner}/{repo}", "commits": commits, "more": more}


PAGE = """<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>커밋 기록</title><style>""" + CSS + FUN_CSS + """
form{display:flex;gap:8px;margin-top:24px}
input{flex:1;min-width:0;padding:12px;border-radius:10px;border:2px solid var(--gold);font:inherit}
button{padding:12px 20px;border-radius:10px;border:2px solid var(--gold);background:var(--red);color:#fff;font:inherit;cursor:pointer}
a{color:var(--gold)}.box a{color:var(--red)}.box{margin:8px 0}
</style></head><body><div class="snow" aria-hidden="true"></div><main>
<header>""" + DECO + """<h1>내 프로젝트 커밋 기록</h1>
<p><a href="/report">올해 결산 보기</a></p></header>
<form><input name="repo" required placeholder="https://github.com/사용자/저장소" aria-label="GitHub 저장소 링크"><button>보기</button></form>
<p id="status" class="sub" role="status"></p><div id="list"></div>
</main><script>
const form = document.querySelector("form"), list = document.getElementById("list"),
      status = document.getElementById("status");
function add(parent, tag, text, cls) {
  const el = parent.appendChild(document.createElement(tag));
  if (text) el.textContent = text;
  if (cls) el.className = cls;
  return el;
}
async function show(link) {
  list.replaceChildren();
  status.textContent = "불러오는 중입니다...";
  try {
    const response = await fetch("/commits?url=" + encodeURIComponent(link));
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail);
    status.textContent = `${data.repo} · 커밋 ${data.commits.length}개` + (data.more ? " (최근 것만)" : "");
    let month = "";
    for (const c of data.commits) {
      const when = new Date(c.date);
      const label = `${when.getFullYear()}년 ${when.getMonth() + 1}월`;
      if (label !== month) add(list, "h2", month = label);
      const box = add(list, "div", "", "box");
      add(box, "strong", c.message);
      const info = add(box, "div", `${when.toLocaleString("ko-KR")} · ${c.author} · `, "sub");
      add(info, "a", c.sha).href = c.url;
    }
  } catch (error) {
    status.textContent = error.message;
  }
}
form.addEventListener("submit", e => {
  e.preventDefault();
  history.replaceState(null, "", "?repo=" + encodeURIComponent(form.repo.value));
  show(form.repo.value);
});
const saved = new URLSearchParams(location.search).get("repo");
if (saved) show(form.repo.value = saved);
</script>""" + FUN_JS + """</body></html>
"""
