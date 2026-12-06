from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database.connection import get_db

router = APIRouter()


@router.get("/")
def listar_escolas(db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT idEscola AS id, nomeEscola AS nome FROM tblEscola ORDER BY nomeEscola")).mappings()
    return [dict(row) for row in rows]
