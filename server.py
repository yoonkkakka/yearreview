"""결산 결과를 저장하고 조회하는 FastAPI 서버. 내 컴퓨터에서만 접속할 수 있다.

실행: python server.py [포트]   (문서 화면: http://127.0.0.1:8000/docs)
"""
import json
import os
import sqlite3
import sys
from contextlib import closing
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from github_history import PAGE, GitHubError, history

DB = Path(os.environ.get("YEAR_REVIEW_DB")
          or Path(__file__).resolve().parent / "output" / "reviews.db")


class Review(BaseModel):
    year: int
    folder: str
    project_count: int
    file_count: int
    data: dict


app = FastAPI(title="올해 결산")
# 다른 웹사이트가 도메인을 127.0.0.1로 돌려 접근하는 것을 막는다.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("""create table if not exists reviews (
        year integer, folder text, project_count integer, file_count integer,
        data text, updated_at text, primary key (year, folder))""")
    return db


@app.post("/reviews")
def save(review: Review, request: Request):
    """같은 연도와 폴더의 기록이 있으면 덮어쓴다."""
    # 웹페이지가 확인 절차 없이 보낼 수 있는 형식은 받지 않는다.
    if not request.headers.get("content-type", "").startswith("application/json"):
        raise HTTPException(415, "application/json만 받습니다.")
    with closing(connect()) as db, db:
        db.execute("insert or replace into reviews values (?,?,?,?,?,?)",
                   (review.year, review.folder, review.project_count, review.file_count,
                    json.dumps(review.data), datetime.now().isoformat(timespec="seconds")))
    return {"saved": True}


@app.get("/reviews")
def reviews(year: int | None = None):
    query = "select year, folder, project_count, file_count, updated_at from reviews"
    args = ()
    if year is not None:
        query, args = query + " where year = ?", (year,)
    with closing(connect()) as db:
        return [dict(row) for row in db.execute(query + " order by year desc, folder", args)]


@app.get("/reviews/{year}")
def review(year: int, folder: str | None = None):
    """해당 연도의 상세 기록. folder를 주면 그 폴더만."""
    query, args = "select * from reviews where year = ?", [year]
    if folder is not None:
        query, args = query + " and folder = ?", args + [folder]
    with closing(connect()) as db:
        rows = [dict(row) for row in db.execute(query, args)]
    if not rows:
        raise HTTPException(404, "저장된 기록이 없습니다.")
    for row in rows:
        row["data"] = json.loads(row["data"])
    return rows


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


@app.get("/commits")
def commits(url: str):
    try:
        return history(url)
    except GitHubError as e:
        raise HTTPException(e.status, str(e))


@app.get("/report")
def report():
    """가장 최근 연도의 결산 페이지."""
    output = Path(__file__).resolve().parent / "output"
    pages = sorted(output.glob("[0-9][0-9][0-9][0-9].html"))
    if not pages:
        raise HTTPException(404, "아직 만든 결산이 없습니다. main.py를 먼저 실행하세요.")
    return FileResponse(pages[-1], media_type="text/html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[1]) if len(sys.argv) > 1 else 8000)
