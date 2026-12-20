from fastapi import FastAPI
from pydantic import BaseModel, Field
from datetime import datetime, timezone

app = FastAPI()
notes = []
next_id = 1


@app.get("/health")
async def health():
    return {"status": "ok"}


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime


@app.post("/notes", status_code=201, response_model=NoteResponse)
async def create_note(note: NoteCreate):
    global next_id

    new_note = NoteResponse(id=next_id,
                            title=note.title,
                            content=note.content,
                            created_at=datetime.now(timezone.utc)
                            )

    notes.append(new_note)
    next_id += 1

    return new_note
