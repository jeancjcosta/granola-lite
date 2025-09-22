from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..deps import get_db
from ..schemas import NoteOut, NoteCreate, NoteUpdate
from ..repositories import notes_repo

router = APIRouter(prefix="/notes", tags=["notes"])

@router.get("", response_model=List[NoteOut])
def list_notes(db: Session = Depends(get_db)):
    return notes_repo.list_notes(db)

@router.post("", response_model=NoteOut, status_code=201)
def create_note(payload: NoteCreate, db: Session = Depends(get_db)):
    return notes_repo.create_note(db, payload.title, payload.content)

@router.put("/{note_id}", response_model=NoteOut)
def update_note(note_id: int, payload: NoteUpdate, db: Session = Depends(get_db)):
    note = notes_repo.get_note(db, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return notes_repo.update_note(db, note, payload.title, payload.content)

@router.delete("/{note_id}", status_code=204)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = notes_repo.get_note(db, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    notes_repo.delete_note(db, note)
    return
