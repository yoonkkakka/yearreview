"""페이지에 숨겨 둔 놀거리와 올해의 칭호. 외부 파일 없이 HTML 안에서 동작한다."""

DECO = ('<div class="deco">'
        '<button type="button" id="egg-tree" aria-label="트리">🎄</button>'
        '<button type="button" id="egg-santa" aria-label="산타">🎅</button>'
        '<button type="button" id="egg-gift" aria-label="선물">🎁</button></div>')

FUN_CSS = """
.deco button{all:unset;cursor:pointer;display:inline-block;transition:transform .2s}
.deco button:hover{transform:scale(1.25) rotate(-8deg)}
.deco button:focus-visible{outline:2px solid var(--gold);border-radius:8px}
.fall{position:fixed;top:-40px;z-index:9;pointer-events:none;animation:fall linear forwards}
@keyframes fall{to{transform:translateY(110vh) rotate(360deg)}}
.run{position:fixed;bottom:20px;right:-260px;z-index:9;font-size:48px;white-space:nowrap;pointer-events:none;animation:run 6s linear forwards}
@keyframes run{to{transform:translateX(calc(-100vw - 520px))}}
.toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);z-index:10;width:max-content;max-width:90vw;background:var(--card);color:var(--text);border:2px solid var(--gold);border-radius:14px;padding:12px 20px;box-shadow:0 8px 24px #0009}
body.party .box{animation:blink 1.2s infinite alternate}
@keyframes blink{0%{box-shadow:0 0 18px #ff5a5a}50%{box-shadow:0 0 18px #ffe066}100%{box-shadow:0 0 18px #5affa0}}
body.blizzard .snow{opacity:1;animation-duration:1.5s}
@media (prefers-reduced-motion:reduce){body.party .box{animation:none}}
"""

FUN_JS = """<script>
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let timer;
  function say(text) {
    let box = document.querySelector(".toast");
    if (!box) {
      box = document.body.appendChild(document.createElement("div"));
      box.className = "toast";
      box.setAttribute("role", "status");
    }
    box.textContent = text;
    clearTimeout(timer);
    timer = setTimeout(() => box.remove(), 3500);
  }
  function rain(icons) {
    if (still) return;
    for (let i = 0; i < 40; i++) {
      const el = document.body.appendChild(document.createElement("span"));
      el.className = "fall";
      el.textContent = icons[i % icons.length];
      el.style.left = Math.random() * 96 + "vw";
      el.style.fontSize = 18 + Math.random() * 22 + "px";
      el.style.animationDuration = 2 + Math.random() * 3 + "s";
      el.addEventListener("animationend", () => el.remove());
    }
  }
  const on = (id, fn) => document.getElementById(id)?.addEventListener("click", fn);
  let trees = 0, gift = -1;
  const fortunes = [
    "내년엔 버그가 첫 번째 시도에 잡힙니다.",
    "곧 README를 쓰고 싶어지는 날이 옵니다.",
    "행운의 커밋 메시지: '진짜 최종'",
    "산타 왈: 착한 개발자는 금요일에 배포하지 않아요.",
    "내년의 당신이 올해의 주석에 고마워합니다.",
    "선물은 '빌드 한 번에 성공' 쿠폰입니다."];
  on("egg-santa", () => { rain(["🎁", "🍬", "🍪", "⭐"]); say("호호호! 선물 받아라!"); });
  on("egg-gift", () => {
    let next;
    do next = Math.floor(Math.random() * fortunes.length); while (next === gift);
    say(fortunes[gift = next]);
  });
  on("egg-tree", () => {
    if (++trees < 5) return say(`트리를 흔드는 중... ${trees}/5`);
    trees = 0;
    say(document.body.classList.toggle("party") ? "✨ 점등식! ✨" : "전구를 껐습니다.");
  });
  const konami = "ArrowUp ArrowUp ArrowDown ArrowDown ArrowLeft ArrowRight ArrowLeft ArrowRight KeyB KeyA";
  const keys = [];
  addEventListener("keydown", e => {
    if (e.target.closest?.("input, textarea")) return;
    keys.push(e.code);
    if (keys.length > 10) keys.shift();
    if (keys.join(" ") === konami) {
      const el = document.body.appendChild(document.createElement("div"));
      el.className = "run";
      el.textContent = "🦌🦌🦌🛷🎅";
      el.addEventListener("animationend", () => el.remove());
      say("루돌프 썰매가 지나갑니다!");
    } else if (keys.slice(-4).join(" ") === "KeyS KeyN KeyO KeyW") {
      say(document.body.classList.toggle("blizzard") ? "❄️ 폭설 경보! ❄️" : "눈이 잦아들었습니다.");
    }
  });
})();
</script>"""


def titles(projects):
    """결산 수치로 붙이는 칭호. (이름, 이유) 목록."""
    if not projects:
        return []
    languages, months = {}, [0] * 12
    for p in projects:
        for name, count in p["languages"].items():
            languages[name] = languages.get(name, 0) + count
        months = [a + b for a, b in zip(months, p["months"])]
    found = []
    if languages:
        top = max(languages, key=languages.get)
        found.append((f"🧙 {top} 마법사", f"{top} 파일을 {languages[top]:,}개 만졌어요"))
    busiest = months.index(max(months))
    found.append((f"🔥 {busiest + 1}월의 폭주기관차", f"그달에만 파일 {months[busiest]:,}개"))
    new = sum(p["new"] for p in projects)
    if new:
        found.append(("🌱 시작의 요정", f"새로 시작한 프로젝트 {new:,}개"))
    if len(languages) >= 3:
        found.append(("🗣️ 언어 수집가", f"언어 {len(languages)}가지를 썼어요"))
    return found
