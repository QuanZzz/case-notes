from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import sqlite3

DB_PATH = "cases.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute( 
          """CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                client TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT ''
            )"""
        )

init_db()

app = FastAPI(title="Case Notes API")

class CaseCreate(BaseModel):
  title: str = Field(min_length=1, max_length=200)
  client: str
  notes: str = ""

class Case(CaseCreate):
  id: int

class CaseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    client: str | None = None
    notes: str | None = None

@app.post("/cases", response_model=Case, status_code=201)
def create_case(payload: CaseCreate):
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO cases (title, client, notes) VALUES (?, ?, ?)",
            (payload.title, payload.client, payload.notes),
        )
    return Case(id=cur.lastrowid, **payload.model_dump())

@app.get("/cases", response_model=list[Case])
def list_cases(q: str | None = None):
    with get_conn() as conn:
        if q:
            rows = conn.execute(
                "SELECT * FROM cases WHERE title LIKE ? OR notes LIKE ?",
                (f"%{q}%", f"%{q}%"),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM cases").fetchall()
    return [Case(**dict(r)) for r in rows]

@app.get("/cases/{case_id}", response_model=Case)
def get_case(case_id: int):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return Case(**dict(row))


@app.delete("/cases/{case_id}", status_code=204)
def delete_case(case_id: int):
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM cases WHERE id = ?", (case_id,))
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Case not found")

@app.patch("/cases/{case_id}", response_model=Case)
def update_case(case_id: int, payload: CaseUpdate):
    data = payload.model_dump(exclude_unset=True, exclude_none=True)
    with get_conn() as conn:
        if data:
            set_clause = ", ".join(f"{k} = ?" for k in data)
            cur = conn.execute(
                f"UPDATE cases SET {set_clause} WHERE id = ?",
                (*data.values(), case_id),
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Case not found")
        row = conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return Case(**dict(row))