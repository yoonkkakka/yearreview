"""결산 결과를 FastAPI 서버(server.py)로 보낸다. 표준 라이브러리만 사용한다."""
import json
import urllib.error
import urllib.request

DEFAULT_SERVER = "http://127.0.0.1:8000"


class UploadError(Exception):
    pass


def build_body(projects, stats, year, root):
    """보낼 내용. 파일 내용은 넣지 않는다(README 첫 줄은 포함)."""
    def day(value):
        return value.date().isoformat()

    items = [{"name": p["name"], "kind": p["kind"], "new": p["new"], "files": p["files"],
              "first": day(p["year_first"]), "last": day(p["last"]), "months": p["months"],
              "categories": p["categories"], "languages": p["languages"], "readme": p["readme"]}
             for p in projects]
    body = {"year": year, "folder": root,
            "project_count": len(projects), "file_count": sum(p["files"] for p in projects),
            "data": {"projects": items, "stats": stats}}
    # 이름에 깨진 문자가 있어도 보낼 수 있게 바꾼다.
    return json.dumps(body, ensure_ascii=False).encode("utf-8", errors="replace")


def upload(server, body):
    request = urllib.request.Request(server.rstrip("/") + "/reviews", data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
    # 내 컴퓨터의 서버로 보낼 때 프록시를 거치지 않는다.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=30):
            pass
    except urllib.error.HTTPError as e:
        detail = e.read(500).decode("utf-8", errors="replace")
        raise UploadError(f"서버가 거절했습니다 (HTTP {e.code}): {detail}")
    except (OSError, ValueError) as e:
        raise UploadError(f"서버에 연결하지 못했습니다. server.py가 켜져 있는지 확인하세요: {e}")
