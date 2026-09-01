from sqlalchemy.orm import Session

from app.repositories.professor_repository import ProfessorRepository


class ProfessorService:
    def __init__(self, db: Session):
        self.repository = ProfessorRepository(db)

    def list_classes(self, professor_id: int) -> list[dict]:
        return [dict(row) for row in self.repository.list_classes(professor_id)]
