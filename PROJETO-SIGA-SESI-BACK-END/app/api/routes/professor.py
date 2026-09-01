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


@router.get("/professor/salas/{class_id}")
def obter_sala_do_professor(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required("PROFESSOR")),
):
    return ProfessorService(db).get_class(int(current_user["sub"]), class_id)


@router.get("/professor/salas/{class_id}/notificacoes")
def listar_notificacoes_da_sala(
    class_id: int,
    aluno_id: int | None = None,
    categoria: str | None = None,
    busca: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
    limit: int = 6,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required("PROFESSOR")),
):
    return ProfessorService(db).list_class_notifications(
        int(current_user["sub"]),
        class_id,
        {
            "student_id": aluno_id,
            "category": categoria,
            "search": busca.strip() if busca else None,
            "date_from": data_inicio,
            "date_to": data_fim,
        },
        limit,
        offset,
    )
