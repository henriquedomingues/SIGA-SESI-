from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.repositories.professor_repository import ProfessorRepository


class ProfessorService:
    def __init__(self, db: Session):
        self.repository = ProfessorRepository(db)

    def get_student_photo(self, professor_id: int, student_id: int):
        photo = self.repository.get_student_photo(professor_id, student_id)
        if not photo or not photo.fotoPerfil:
            raise HTTPException(status_code=404, detail="Foto não encontrada")
        return photo

    def list_classes(self, professor_id: int) -> list[dict]:
        return [dict(row) for row in self.repository.list_classes(professor_id)]

    def get_class(self, professor_id: int, class_id: int) -> dict:
        classroom = self.repository.get_class(professor_id, class_id)
        if not classroom:
            raise HTTPException(status_code=404, detail="Sala nao encontrada")

        return {
            **dict(classroom),
            "alunos": [dict(row) for row in self.repository.list_class_students(class_id)],
        }

    def list_class_notifications(
        self,
        professor_id: int,
        class_id: int,
        filters: dict,
        limit: int,
        offset: int,
    ) -> dict:
        if not self.repository.get_class(professor_id, class_id):
            raise HTTPException(status_code=404, detail="Sala nao encontrada")
        if filters.get("student_id") is not None and not self.repository.student_belongs_to_class(
            filters["student_id"], class_id,
        ):
            raise HTTPException(status_code=422, detail="Aluno nao pertence a esta sala")

        safe_limit = max(1, min(limit, 6))
        safe_offset = max(0, offset)
        return {
            "items": [dict(row) for row in self.repository.list_class_notifications(
                professor_id,
                class_id,
                filters,
                safe_limit,
                safe_offset,
            )],
            "total": self.repository.count_class_notifications(
                professor_id,
                class_id,
                filters,
            ),
        }

    def get_activity(self, professor_id: int, class_id: int, message_id: int) -> dict:
        activity = self.repository.get_activity(professor_id, class_id, message_id)
        if not activity:
            raise HTTPException(status_code=404, detail="Atividade nao encontrada nesta sala")

        data = dict(activity)
        total = int(data.pop("totalAlunos") or 0)
        delivered = int(data.pop("entregues") or 0)
        return {
            **data,
            "arquivoObrigatorio": bool(data["arquivoObrigatorio"]),
            "entregues": delivered,
            "naoEntregues": max(0, total - delivered),
            "entregas": [
                {
                    **dict(row),
                    "entregue": bool(row.entregue),
                    "atrasada": bool(row.atrasada),
                    "arquivos": row.arquivos.split(", ") if row.arquivos else [],
                }
                for row in self.repository.list_activity_deliveries(class_id, message_id)
            ],
        }

    def get_class_notification(self, professor_id: int, class_id: int, message_id: int) -> dict:
        notification = self.repository.get_class_notification(professor_id, class_id, message_id)
        if not notification:
            raise HTTPException(status_code=404, detail="Notificacao nao encontrada nesta sala")

        data = dict(notification)
        total = int(data.pop("totalAlunos") or 0)
        viewed = int(data.pop("vistos") or 0)
        return {
            **data,
            "solicitarConfirmacaoLeitura": bool(data["solicitarConfirmacaoLeitura"]),
            "vistos": viewed,
            "naoVistos": max(0, total - viewed),
            "visualizadores": [dict(row) for row in self.repository.list_notification_viewers(class_id, message_id)],
        }

    def get_activity_delivery(
        self, professor_id: int, class_id: int, message_id: int, delivery_id: int,
    ) -> dict:
        if not self.repository.get_activity(professor_id, class_id, message_id):
            raise HTTPException(status_code=404, detail="Atividade nao encontrada nesta sala")
        delivery = self.repository.get_activity_delivery(class_id, message_id, delivery_id)
        if not delivery:
            raise HTTPException(status_code=404, detail="Entrega nao encontrada")
        return {
            **dict(delivery),
            "entregue": bool(delivery.entregue),
            "atrasada": bool(delivery.atrasada),
            "arquivoObrigatorio": bool(delivery.arquivoObrigatorio),
            "arquivos": [dict(row) for row in self.repository.list_delivery_files(delivery_id)],
        }

    def get_delivery_file(
        self, professor_id: int, class_id: int, message_id: int, delivery_id: int, file_id: int,
    ) -> dict:
        self.get_activity_delivery(professor_id, class_id, message_id, delivery_id)
        file = self.repository.get_delivery_file(delivery_id, file_id)
        if not file:
            raise HTTPException(status_code=404, detail="Arquivo nao encontrado")
        return dict(file)
