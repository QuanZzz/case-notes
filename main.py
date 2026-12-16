from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Case Notes API")

class CaseCreate(BaseModel):
  title: str = Field(min_length=1, max_length=200)
  client: str
  notes: str = ""

class Case(CaseCreate):
  id: int

cases: dict[int, Case] = {
    1: Case(id=1, title="Smith v. Jones", client="Smith", notes="contract dispute"),
    2: Case(id=2, title="Lease review", client="ABC Corp", notes="commercial lease renewal"),
}
next_id = 3

@app.post("/cases", response_model=Case, status_code=201)
def create_case(payload: CaseCreate):
  global next_id
  case = Case(id=next_id, **payload.model_dump())
  cases[next_id] = case
  next_id += 1
  return case

@app.get("/cases", response_model=list[Case])
def list_cases(q: str | None = None):
  result = list(cases.values())
  if q:
    q = q.lower()
    result = [c for c in result if q in c.title.lower() or q in c.notes.lower()]
  return result

@app.get("/cases/{case_id}", response_model=Case)
def get_case(case_id: int):
  if case_id not in cases:
    raise HTTPException(status_code=404, detail="Case not found")
  return cases[case_id]