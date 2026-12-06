from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.dependencies import role_required
from app.database.connection import get_db
from app.repositories.rendimento_repository import RendimentoRepository

router = APIRouter(prefix='/aluno', tags=['rendimento'])

@router.get('/rendimento')
def rendimento(db: Session = Depends(get_db), user: dict = Depends(role_required('ALUNO'))):
    repository = RendimentoRepository(db)
    aluno_id = int(user['sub'])
    return {'atividades': [dict(row) for row in repository.atividades(aluno_id)], 'materias': repository.materias(aluno_id)}
