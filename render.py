"""결산 결과를 HTML 파일 하나로 만든다."""
from html import escape

from fun import DECO, FUN_CSS, FUN_JS, titles

CSS = """
:root{--bg:#0f2a22;--bg2:#081a15;--card:#fffaf0;--text:#2a1f1a;--sub:#75665a;--red:#b3202a;--green:#1f6b45;--gold:#e8bd5a;--line:#ead9b8;--onbg:#fdf3dc}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:linear-gradient(var(--bg),var(--bg2)) fixed;color:var(--onbg);font:16px/1.6 system-ui,"Malgun Gothic",sans-serif}
main{position:relative;max-width:860px;margin:0 auto;padding:36px 20px 80px}
header{text-align:center}
.deco{font-size:30px;letter-spacing:10px}
h1{font-size:34px;margin:8px 0 0;color:var(--gold);text-shadow:0 2px 0 #000a}
h2{margin:48px 0 16px;font-size:21px;color:var(--gold);border-bottom:2px dashed #e8bd5a66;padding-bottom:6px}
h2::before{content:"\\2744";margin-right:8px;color:var(--onbg)}
.sub{color:#c9d8cc;font-size:14px;overflow-wrap:anywhere}
.box .sub{color:var(--sub)}
.stats,.cards{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(230px,1fr))}
.stats{margin-top:28px;grid-template-columns:repeat(3,1fr);text-align:center}
.box{background:var(--card);color:var(--text);border:1px solid var(--line);border-radius:14px;padding:18px;overflow-wrap:anywhere;box-shadow:0 6px 18px #0006}
.cards .box{border-top:8px solid var(--red)}
.cards .box:nth-child(even){border-top-color:var(--green)}
.stats .box{background:var(--red);color:#fff;border:2px solid var(--gold)}
.stats .box:nth-child(2){background:var(--green)}
.num{font-size:30px;font-weight:700}
.tag{display:inline-block;font-size:12px;border:1px solid var(--line);background:#f6ead0;border-radius:99px;padding:1px 9px;margin-right:4px}
.row{display:grid;grid-template-columns:130px 1fr 60px;gap:10px;align-items:center;margin:6px 0;font-size:14px}
.bar{height:12px;border-radius:6px;min-width:2px;background:repeating-linear-gradient(45deg,#d8343f 0 8px,#fff4e6 8px 16px)}
.bar[style="width:0.0%"]{min-width:0}
.row span:last-child{text-align:right;color:#c9d8cc}
footer{margin-top:56px;text-align:center;color:var(--gold)}
.snow{position:fixed;inset:0;pointer-events:none;opacity:.55;background-image:radial-gradient(2px 2px at 20px 30px,#fff 98%,#0000),radial-gradient(3px 3px at 130px 90px,#fff 98%,#0000),radial-gradient(1.5px 1.5px at 70px 160px,#fff 98%,#0000);background-size:200px 200px;animation:snow 12s linear infinite}
@keyframes snow{to{background-position:0 200px}}
@media (max-width:520px){.stats{grid-template-columns:1fr}.row{grid-template-columns:90px 1fr 50px}}
@media (prefers-reduced-motion:reduce){.snow{animation:none}}
@media print{.snow{display:none}}
"""


def bars(items):
    if not items:
        return '<p class="sub">해당하는 파일이 없습니다.</p>'
    top = max(value for _, value in items) or 1
    return "".join(
        f'<div class="row"><span>{escape(label)}</span>'
        f'<div><div class="bar" style="width:{value / top * 100:.1f}%"></div></div>'
        f'<span>{value:,}</span></div>'
        for label, value in items)


def ranked(counter):
    return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))


def total(projects, field):
    out = {}
    for p in projects:
        for key, value in p[field].items():
            out[key] = out.get(key, 0) + value
    return out


def card(p):
    language = ranked(p["languages"])[0][0] if p["languages"] else None
    tags = [p["kind"], language, "새로 시작" if p["new"] else "이어서 함"]
    tag_html = "".join(f'<span class="tag">{escape(t)}</span>'
                       for t in dict.fromkeys(tags) if t)
    kinds = " · ".join(f"{escape(k)} {v:,}" for k, v in ranked(p["categories"]))
    readme = f"<p>{escape(p['readme'])}</p>" if p["readme"] else ""
    return (f'<div class="box"><strong>{escape(p["name"])}</strong><div>{tag_html}</div>{readme}'
            f'<div class="sub">파일 {p["files"]:,}개 ({kinds})<br>'
            f'{p["year_first"]:%m월 %d일} ~ {p["last"]:%m월 %d일}</div></div>')


def render(projects, stats, year, root):
    files = sum(p["files"] for p in projects)
    languages = total(projects, "languages")
    months = [(f"{m + 1}월", sum(p["months"][m] for p in projects)) for m in range(12)]
    new = [p for p in projects if p["new"]]
    old = [p for p in projects if not p["new"]]

    def section(title, group):
        if not group:
            return ""
        return f'<h2>{title} ({len(group)})</h2><div class="cards">{"".join(map(card, group))}</div>'

    awards = "".join(f'<div class="box"><strong>{escape(name)}</strong><div class="sub">{escape(why)}</div></div>'
                     for name, why in titles(projects))
    if awards:
        awards = f'<h2>올해의 칭호</h2><div class="cards">{awards}</div>'
    empty = "" if projects else f"<h2>{year}년에 수정한 파일을 찾지 못했습니다.</h2>"
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{year}년에 만든 것</title><style>{CSS}{FUN_CSS}</style></head><body>
<div class="snow" aria-hidden="true"></div><main>
<header>{DECO}
<h1>{year}년에 무엇을 만들었나</h1>
<div class="sub">{escape(root)}</div></header>
<div class="stats">
<div class="box"><div class="num">{len(projects):,}</div>손댄 프로젝트</div>
<div class="box"><div class="num">{files:,}</div>파일</div>
<div class="box"><div class="num">{len(languages):,}</div>언어</div>
</div>{empty}{awards}
{section("새로 시작한 것", new)}
{section("이어서 한 것", old)}
<h2>파일 종류</h2>{bars(ranked(total(projects, "categories")))}
<h2>언어</h2>{bars(ranked(languages))}
<h2>월별 파일 수</h2><div class="sub">각 파일의 마지막 수정일 기준</div>{bars(months)}
<h2>제외 내역</h2>
<p class="sub">건너뛴 폴더 {stats["skipped_dirs"]:,}개, 읽지 못한 항목 {stats["errors"]:,}개.
파일 날짜로 추정한 결과라서, 복사하거나 압축을 푼 파일은 실제와 다를 수 있습니다.</p>
<footer>🔔 메리 크리스마스, 올 한 해도 수고하셨습니다 🔔<div class="sub">이 페이지에는 비밀이 숨어 있어요. 머리 위의 셋을 눌러 보세요. 응원하는 야구팀 이름을 키보드로 쳐 봐도 좋아요.</div></footer>
</main>{FUN_JS}</body></html>
"""
