from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import role_required
from app.database.connection import get_db
from app.services.professor_service import ProfessorService


router = APIRouter()


@router.get("/professor")
def rota_professor(user=Depends(role_required("PROFESSOR"))):
    return {"msg": "Bem-vindo professor"}


@router.get("/professor/salas")
def listar_salas_do_professor(
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required("PROFESSOR")),
):
    return ProfessorService(db).list_classes(int(current_user["sub"]))
