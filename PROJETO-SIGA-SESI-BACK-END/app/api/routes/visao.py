from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from datetime import datetime
from app.services.relatorio_pdf_service import gerar_relatorio
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session
from app.core.dependencies import role_required
from app.database.connection import get_db
from app.services.visao_service import VisaoService

router = APIRouter(prefix='/professor', tags=['avaliações'])

class Avaliacao(BaseModel):
    model_config = ConfigDict(extra='forbid')
    nota: float | None = Field(default=None, ge=0, le=10, allow_inf_nan=False)
    divulgada: bool = False
    anotacaoPrivada: str | None = Field(default=None, max_length=4000)
    comentarioProfessor: str | None = Field(default=None, max_length=4000)

@router.get('/salas/{class_id}/visao-geral')
def visao(class_id: int, db: Session = Depends(get_db), user: dict = Depends(role_required('PROFESSOR'))):
    return VisaoService(db).overview(int(user['sub']), class_id)

@router.put('/salas/{class_id}/atividades/{message_id}/entregas/{delivery_id}/avaliacao')
def avaliar(class_id: int, message_id: int, delivery_id: int, data: Avaliacao, db: Session = Depends(get_db), user: dict = Depends(role_required('PROFESSOR'))):
    return VisaoService(db).grade(int(user['sub']), class_id, message_id, delivery_id, data)

@router.get('/salas/{class_id}/relatorio.pdf')
def relatorio(class_id: int, periodo: str = 'ano', mes: int = 1, quadrimestre: int = 1, aluno_id: int | None = None, db: Session = Depends(get_db), user: dict = Depends(role_required('PROFESSOR'))):
    if periodo not in ('ano', 'mes', 'quadrimestre') or not 1 <= mes <= 12 or quadrimestre not in (1, 2, 3):
        raise HTTPException(status_code=422, detail='Período inválido')
    result = VisaoService(db).overview(int(user['sub']), class_id)
    alunos = result['alunos']
    aluno = next((x for x in alunos if x['id'] == aluno_id), None) if aluno_id is not None else None
    if aluno_id is not None and not aluno:
        raise HTTPException(status_code=404, detail='Aluno não encontrado na sala')
    rows = []
    for row in result['registros']:
        date = row['data']
        if isinstance(date, str): date = datetime.fromisoformat(date)
        if date.year != result['sala']['anoLetivo'] or (aluno_id is not None and row['alunoId'] != aluno_id): continue
        if periodo == 'mes' and date.month != mes: continue
        if periodo == 'quadrimestre' and (date.month - 1) // 4 + 1 != quadrimestre: continue
        rows.append(row)
    label = f'Mês {mes:02d}' if periodo == 'mes' else f'{quadrimestre}º quadrimestre' if periodo == 'quadrimestre' else 'Ano letivo'
    pdf = gerar_relatorio(result['sala'], rows, label, aluno['nome'] if aluno else None)
    return Response(content=pdf, media_type='application/pdf', headers={'Content-Disposition':'attachment; filename="relatorio-siga-sesi.pdf"', 'Cache-Control':'private, no-store'})
