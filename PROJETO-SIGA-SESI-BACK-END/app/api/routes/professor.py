from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.dependencies import role_required
from app.database.connection import get_db
from app.services.professor_service import ProfessorService


router = APIRouter()


@router.get("/professor")
def rota_professor(user=Depends(role_required("PROFESSOR"))):
    return {"msg": "Bem-vindo professor"}


@router.get("/professor/alunos/{student_id}/foto")
def obter_foto_aluno(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required("PROFESSOR")),
):
    photo = ProfessorService(db).get_student_photo(int(current_user["sub"]), student_id)
    return Response(content=photo.fotoPerfil, media_type=photo.fotoTipo,
                    headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"})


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


@router.get("/professor/salas/{class_id}/atividades/{message_id}")
def visualizar_atividade(
    class_id: int,
    message_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required("PROFESSOR")),
):
    return ProfessorService(db).get_activity(int(current_user["sub"]), class_id, message_id)


@router.get("/professor/salas/{class_id}/notificacoes/{message_id}")
def visualizar_notificacao(
    class_id: int,
    message_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required("PROFESSOR")),
):
    return ProfessorService(db).get_class_notification(int(current_user["sub"]), class_id, message_id)


@router.get("/professor/salas/{class_id}/atividades/{message_id}/entregas/{delivery_id}")
def visualizar_entrega(
    class_id: int,
    message_id: int,
    delivery_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required("PROFESSOR")),
):
    return ProfessorService(db).get_activity_delivery(
        int(current_user["sub"]), class_id, message_id, delivery_id,
    )


@router.get("/professor/salas/{class_id}/atividades/{message_id}/entregas/{delivery_id}/arquivos/{file_id}")
def obter_arquivo_entrega(
    class_id: int,
    message_id: int,
    delivery_id: int,
    file_id: int,
    download: bool = False,
    db: Session = Depends(get_db),
    current_user: dict = Depends(role_required("PROFESSOR")),
):
    file = ProfessorService(db).get_delivery_file(
        int(current_user["sub"]), class_id, message_id, delivery_id, file_id,
    )
    if file["arquivo"] is None:
        raise HTTPException(status_code=404, detail="Conteudo do arquivo indisponivel")
    headers = {}
    if download:
        safe_name = (file["nome"] or "arquivo").replace('"', '')
        headers["Content-Disposition"] = f'attachment; filename="{safe_name}"'
    return Response(content=file["arquivo"], media_type=file["tipo"] or "application/octet-stream", headers=headers)
