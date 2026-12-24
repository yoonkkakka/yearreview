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
  function say(text, color = "") {
    let box = document.querySelector(".toast");
    if (!box) {
      box = document.body.appendChild(document.createElement("div"));
      box.className = "toast";
      box.setAttribute("role", "status");
    }
    box.textContent = text;
    box.style.borderColor = color;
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
  // 한/영 상태와 상관없이 누른 자리로 알아본다. 예: "gksghk"는 두벌식 자판의 "한화".
  const teams = [
    ["한화 이글스", "#f37321", ["gksghk", "hanwha"], [
      "독수리가 높이 납니다. 9회말에도 채널을 돌리지 마세요.",
      "행복 수비가 따라옵니다. 오늘의 버그도 침착하게 잡으세요.",
      "보살 팬의 인내심이 드디어 보상받는 기운입니다."]],
    ["LG 트윈스", "#c30452", ["dpfwl", "lg"], [
      "신바람이 붑니다. 막힌 일이 시원하게 뚫립니다.",
      "쌍둥이처럼 행운이 두 개씩 옵니다.",
      "유광점퍼를 꺼낼 때입니다. 좋은 소식이 가깝습니다."]],
    ["두산 베어스", "#5b6ee1", ["entks", "doosan"], [
      "미라클의 기운! 끝난 줄 알았던 일이 뒤집힙니다.",
      "곰처럼 꾸준하면 뚝심의 한 방이 나옵니다.",
      "화수분처럼 아이디어가 계속 솟아납니다."]],
    ["키움 히어로즈", "#d0507a", ["zldna", "kiwoom"], [
      "영웅은 예상 밖에서 나옵니다. 오늘은 당신 차례입니다.",
      "작은 투자로 큰 성장을 봅니다. 새 기술을 배우기 좋은 날입니다.",
      "젊은 패기가 통합니다. 일단 휘두르세요."]],
    ["SSG 랜더스", "#ce0e2d", ["tmr", "ssg"], [
      "홈런의 기운! 한 번에 쓱 해결됩니다.",
      "착륙 성공. 미뤄 둔 배포가 무사히 끝납니다.",
      "쓱 보고 지나친 곳에 답이 있습니다."]],
    ["KT 위즈", "#d8343f", ["zpdlxl", "kt"], [
      "마법 같은 역전이 기다립니다.",
      "천천히 시동이 걸립니다. 후반에 강한 하루입니다.",
      "마법사의 주문: 저장하고 다시 실행해 보세요."]],
    ["삼성 라이온즈", "#1d6fd1", ["tkatjd", "samsung"], [
      "사자의 포효! 자신 있게 의견을 말해도 좋습니다.",
      "왕조의 기운이 감돕니다. 연승하듯 일이 풀립니다.",
      "푸른 피가 끓습니다. 큰 거 한 방을 노려 보세요."]],
    ["롯데 자이언츠", "#7a9cff", ["fhtep", "lotte"], [
      "올해는 다릅니다. 이번에는 진짜입니다.",
      "사직의 함성처럼 응원해 주는 사람이 나타납니다.",
      "마! 걱정 말고 밀어붙이세요."]],
    ["KIA 타이거즈", "#ea0029", ["rldk", "kia"], [
      "호랑이 기운이 솟아납니다.",
      "타선이 폭발하듯 할 일이 술술 지워집니다.",
      "V를 그릴 날입니다. 마무리까지 완벽합니다."]],
    ["NC 다이노스", "#3f8fbf", ["dpstl", "nc"], [
      "공룡의 걸음! 느려 보여도 한 발이 큽니다.",
      "데이터가 당신 편입니다. 로그를 믿으세요.",
      "멸종한 줄 알았던 의욕이 부활합니다."]]];
  let typed = "";
  const keys = [];
  addEventListener("keydown", e => {
    if (e.target.closest?.("input, textarea")) { typed = ""; return; }
    if (e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
    if (/^Key[A-Z]$/.test(e.code)) {
      typed = (typed + e.code[3].toLowerCase()).slice(-12);
      const team = teams.find(t => t[2].some(word => typed.endsWith(word)));
      if (team) {
        typed = "";
        const [name, color, , lines] = team;
        say(`⚾ ${name} 운세: ${lines[Math.floor(Math.random() * lines.length)]}`, color);
        rain(["⚾"]);
        return;
      }
    } else if (!e.code.startsWith("Shift") && e.code !== "Lang1") {
      typed = "";
    }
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
