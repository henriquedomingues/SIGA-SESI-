from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.repositories.professor_repository import ProfessorRepository


class ProfessorService:
    def __init__(self, db: Session):
        self.repository = ProfessorRepository(db)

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
