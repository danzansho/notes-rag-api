from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone

app = FastAPI()


class NoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1)


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime


class NoteUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str | None = Field(min_length=1, max_length=200, default=None)
    content: str | None = Field(min_length=1, default=None)


notes: list[NoteResponse] = []
next_id = 1


@app.get("/health")
async def health():
    return {"status": "ok"}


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


@app.get("/notes", response_model=list[NoteResponse])
async def get_notes():
    return notes


@app.get("/notes/{note_id}", response_model=NoteResponse)
async def get_note(note_id: int):
    for n in notes:
        if n.id == note_id:
            return n

    raise HTTPException(status_code=404, detail="Note not found")


@app.patch("/notes/{note_id}", response_model=NoteResponse)
async def patch_note(note_id: int, note_update: NoteUpdate):
    for n in notes:
        if n.id == note_id:
            if note_update.title is not None:
                n.title = note_update.title
            if note_update.content is not None:
                n.content = note_update.content
            return n

    raise HTTPException(status_code=404, detail="Note not found")


@app.delete("/notes/{note_id}", status_code=204)
async def delete_note(note_id: int):
    for n in notes:
        if n.id == note_id:
            notes.remove(n)
            return

    raise HTTPException(status_code=404, detail="Note not found")
