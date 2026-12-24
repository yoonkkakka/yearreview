"""작업 폴더를 훑어 프로젝트별로 파일을 모은다. 파일은 읽기만 한다."""
import os
from datetime import datetime

ALWAYS_SKIP = {".git", "node_modules", "venv", ".venv", "__pycache__", "build", "dist",
               ".vs", ".idea", "$recycle.bin", "system volume information"}
UNITY_SKIP = {"library", "temp", "logs", "usersettings", "obj", "bin"}
DOTNET_SKIP = {"bin", "obj"}
JUNK_FILES = {"thumbs.db", "desktop.ini", ".ds_store"}

LANGUAGES = {
    ".py": "Python", ".ipynb": "Jupyter", ".js": "JavaScript", ".jsx": "JavaScript",
    ".mjs": "JavaScript", ".cjs": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript",
    ".cs": "C#", ".java": "Java", ".kt": "Kotlin", ".c": "C", ".h": "C/C++ 헤더",
    ".cpp": "C++", ".cc": "C++", ".hpp": "C++", ".rs": "Rust", ".go": "Go",
    ".swift": "Swift", ".dart": "Dart", ".php": "PHP", ".rb": "Ruby", ".lua": "Lua",
    ".r": "R", ".m": "Objective-C/MATLAB", ".gd": "GDScript", ".html": "HTML",
    ".htm": "HTML", ".css": "CSS", ".scss": "CSS", ".vue": "Vue", ".svelte": "Svelte",
    ".sql": "SQL", ".sh": "Shell", ".bat": "Batch", ".cmd": "Batch", ".ps1": "PowerShell",
    ".shader": "Shader", ".hlsl": "Shader", ".glsl": "Shader",
}
CATEGORIES = {
    "3D": {".blend", ".fbx", ".obj", ".stl", ".glb", ".gltf", ".3mf", ".step"},
    "Unity 씬·에셋": {".unity", ".prefab", ".mat", ".asset", ".anim", ".controller"},
    "이미지": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".psd", ".svg", ".heic"},
    "문서": {".md", ".txt", ".pdf", ".docx", ".doc", ".hwp", ".hwpx", ".pptx", ".xlsx", ".csv"},
    "소리": {".wav", ".mp3", ".ogg", ".flac", ".m4a"},
    "영상": {".mp4", ".mov", ".avi", ".mkv", ".webm"},
}


def project_kind(dirs, files):
    """폴더 안의 표시로 프로젝트 종류를 알아낸다. 표시가 없으면 None."""
    d = {x.lower() for x in dirs}
    f = {x.lower() for x in files}
    if "assets" in d and "projectsettings" in d:
        return "Unity"
    if "package.json" in f:
        return "JavaScript/TypeScript"
    if "pyproject.toml" in f or "requirements.txt" in f:
        return "Python"
    if any(x.endswith((".sln", ".csproj")) for x in f):
        return "C#"
    for marker, kind in (("cargo.toml", "Rust"), ("go.mod", "Go"),
                         ("pom.xml", "Java"), ("build.gradle", "Java/Kotlin"),
                         ("build.gradle.kts", "Java/Kotlin")):
        if marker in f:
            return kind
    return None


def classify(ext):
    if ext in LANGUAGES:
        return "코드", LANGUAGES[ext]
    for name, exts in CATEGORIES.items():
        if ext in exts:
            return name, None
    return "기타", None


def read_first_line(path):
    try:
        with open(path, "rb") as fh:
            raw = fh.read(4096)
    except OSError:
        return ""
    for encoding in ("utf-8-sig", "cp949"):
        try:
            text = raw.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    else:
        text = raw.decode("utf-8", errors="replace")
    for line in text.splitlines():
        line = line.strip().lstrip("#").strip()
        if line and not line.startswith(("<", "![", "[!", "---", "===")):
            return line[:120]
    return ""


def is_junction(path):
    check = getattr(os.path, "isjunction", None)  # Python 3.12+
    return bool(check and check(path))


def scan(root, year, exclude=(), skip_paths=()):
    root = os.path.abspath(root)
    norm = lambda p: os.path.normcase(os.path.abspath(p))
    names = {e.lower() for e in exclude if not os.path.isabs(e)}
    paths = {norm(e) for e in exclude if os.path.isabs(e)} | {norm(p) for p in skip_paths}
    projects, owner = {}, {}
    stats = {"skipped_dirs": 0, "errors": 0}

    def on_error(_):
        stats["errors"] += 1

    for current, dirs, files in os.walk(root, onerror=on_error):
        inherited = owner.get(current)  # (프로젝트 키, 표시로 찾았는지)
        kind = None
        if inherited is None or not inherited[1]:
            kind = project_kind(dirs, files)
        if kind:
            key, marked = current, True
            projects[key] = new_project(current, root, kind)
        elif inherited:
            key, marked = inherited
        else:
            key, marked = root, False
            projects.setdefault(key, new_project(root, root, "폴더"))
        project = projects[key]

        skip = set(ALWAYS_SKIP) | names
        if project["kind"] == "Unity":
            skip |= UNITY_SKIP
        elif project["kind"] == "C#":
            skip |= DOTNET_SKIP

        keep = []
        for d in dirs:
            full = os.path.join(current, d)
            if d.lower() in skip or norm(full) in paths or is_junction(full):
                stats["skipped_dirs"] += 1
                continue
            keep.append(d)
            if marked:
                owner[full] = (key, True)
            elif current == root:  # 표시 없는 첫 단계 폴더는 각각 프로젝트
                projects[full] = new_project(full, root, "폴더")
                owner[full] = (full, False)
            else:
                owner[full] = (key, False)
        dirs[:] = keep

        for name in files:
            low = name.lower()
            ext = os.path.splitext(low)[1]
            if low in JUNK_FILES or ext == ".meta":
                continue
            if project["kind"] == "Unity" and ext in (".sln", ".csproj"):
                continue  # Unity가 자동으로 만드는 파일
            path = os.path.join(current, name)
            try:
                when = datetime.fromtimestamp(os.stat(path).st_mtime)
            except (OSError, OverflowError, ValueError):
                stats["errors"] += 1
                continue
            if project["first"] is None or when < project["first"]:
                project["first"] = when
            if when.year != year:
                continue
            category, language = classify(ext)
            project["files"] += 1
            project["last"] = max(project["last"] or when, when)
            project["year_first"] = min(project["year_first"] or when, when)
            project["months"][when.month - 1] += 1
            bump(project["categories"], category)
            if language:
                bump(project["languages"], language)
            if low in ("readme.md", "readme.txt", "readme") and current == project["path"]:
                project["readme"] = read_first_line(path)

    found = [p for p in projects.values() if p["files"]]
    for p in found:
        p["new"] = p["first"].year == year
    found.sort(key=lambda p: p["last"], reverse=True)
    return found, stats


def new_project(path, root, kind):
    if path == root:
        name = os.path.basename(root) or root
        if kind == "폴더":
            name += " (바로 아래 파일)"
    else:
        name = os.path.relpath(path, root)
    return {"path": path, "name": name, "kind": kind, "files": 0, "first": None,
            "year_first": None, "last": None, "months": [0] * 12,
            "categories": {}, "languages": {}, "readme": "", "new": False}


def bump(counter, key):
    counter[key] = counter.get(key, 0) + 1
