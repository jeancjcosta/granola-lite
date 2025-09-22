from sqlalchemy.orm import Session
from typing import List, Optional
from ..models import Note

def list_notes(db: Session) -> List[Note]:
    return db.query(Note).order_by(Note.id.desc()).all()

def create_note(db: Session, title: str, content: str) -> Note:
    note = Note(title=title, content=content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

def get_note(db: Session, note_id: int) -> Optional[Note]:
    return db.get(Note, note_id)

def update_note(db: Session, note: Note, title: Optional[str], content: Optional[str]) -> Note:
    if title is not None:
        note.title = title
    if content is not None:
        note.content = content
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

def delete_note(db: Session, note: Note) -> None:
    db.delete(note)
    db.commit()
