from fastapi import HTTPException
from app.repositories.professor_repository import ProfessorRepository
from app.repositories.visao_repository import VisaoRepository
from app.services.professor_service import ProfessorService


class VisaoService:
    def __init__(self, db):
        self.db = db
        self.prof = ProfessorRepository(db)
        self.repo = VisaoRepository(db)

    def overview(self, professor_id, class_id):
        room = self.prof.get_class(professor_id, class_id)
        if not room:
            raise HTTPException(status_code=404, detail='Sala não encontrada')
        return {'sala': dict(room), 'alunos': [dict(x) for x in self.prof.list_class_students(class_id)],
                'registros': [dict(x) for x in self.repo.rows(professor_id, class_id)]}

    def grade(self, professor_id, class_id, message_id, delivery_id, data):
        if not self.prof.get_class(professor_id, class_id):
            raise HTTPException(status_code=404, detail='Sala não encontrada')
        delivery = ProfessorService(self.db).get_activity_delivery(professor_id, class_id, message_id, delivery_id)
        if not delivery['entregue']:
            raise HTTPException(status_code=422, detail='A atividade precisa estar entregue para ser avaliada')
        if data.divulgada and data.nota is None:
            raise HTTPException(status_code=422, detail='Informe uma nota antes de divulgar')
        try:
            self.repo.save_grade(delivery_id, {'nota': data.nota, 'divulgada': data.divulgada,
                'privada': data.anotacaoPrivada, 'comentario': data.comentarioProfessor})
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        return ProfessorService(self.db).get_activity_delivery(professor_id, class_id, message_id, delivery_id)
