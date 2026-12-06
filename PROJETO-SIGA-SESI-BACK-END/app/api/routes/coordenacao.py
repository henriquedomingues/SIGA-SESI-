from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.dependencies import role_required
from app.database.connection import get_db
from app.services.coordenacao_service import CoordenacaoService
from app.services.relatorio_pdf_service import gerar_relatorio

router=APIRouter(tags=['coordenação'])
class Mensagem(BaseModel):
    alunoId: int
    entregaId: int | None = None
    assunto: str = Field(min_length=1,max_length=150)
    mensagem: str = Field(min_length=1,max_length=4000)
    @field_validator('assunto','mensagem')
    @classmethod
    def nonempty(cls, value):
        if not value.strip(): raise ValueError('Campo obrigatório')
        return value.strip()

@router.post('/professor/coordenacao/mensagens',status_code=201)
def enviar(data: Mensagem,db: Session=Depends(get_db),user:dict=Depends(role_required('PROFESSOR'))):
    return CoordenacaoService(db).send(int(user['sub']),data)

@router.get('/coordenacao/salas')
def salas(db: Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    service=CoordenacaoService(db);return [dict(r) for r in service.repo.classes(service.school(int(user['sub'])))]

@router.get('/coordenacao/salas/{class_id}')
def dados(class_id:int,db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    return CoordenacaoService(db).overview(int(user['sub']),class_id)

@router.get('/coordenacao/mensagens')
def mensagens(db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    service=CoordenacaoService(db);return [dict(r) for r in service.repo.inbox(service.school(int(user['sub'])))]

@router.put('/coordenacao/mensagens/{message_id}/lida')
def marcar(message_id:int,db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    service=CoordenacaoService(db);school=service.school(int(user['sub']))
    result=db.execute(text('UPDATE tblMensagemCoordenacao SET lida=1 WHERE id=:id AND idEscola=:school'),{'id':message_id,'school':school})
    if not result.rowcount: raise HTTPException(status_code=404,detail='Mensagem não encontrada')
    db.commit();return {'success':True}

@router.get('/coordenacao/salas/{class_id}/relatorio.pdf')
def pdf(class_id:int,quadrimestre:int=0,aluno_id:int|None=None,db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    if quadrimestre not in (0,1,2,3): raise HTTPException(status_code=422,detail='Quadrimestre inválido')
    result=CoordenacaoService(db).overview(int(user['sub']),class_id)
    aluno=next((x for x in result['alunos'] if x['id']==aluno_id),None) if aluno_id else None
    if aluno_id and not aluno: raise HTTPException(status_code=404,detail='Aluno não encontrado')
    rows=[]
    for r in result['registros']:
        date=r['data']
        if isinstance(date,str): date=datetime.fromisoformat(date)
        if not date or date.year!=result['sala']['anoLetivo'] or (aluno_id and r['alunoId']!=aluno_id): continue
        if quadrimestre and (date.month-1)//4+1!=quadrimestre: continue
        rows.append(r)
    return Response(gerar_relatorio(result['sala'],rows,f'{quadrimestre}º quadrimestre' if quadrimestre else 'Ano letivo',aluno['nome'] if aluno else None, publico='coordenação'),media_type='application/pdf',headers={'Content-Disposition':'attachment; filename="relatorio-coordenacao.pdf"','Cache-Control':'private, no-store'})

@router.get('/coordenacao/panorama')
def panorama(db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    service=CoordenacaoService(db); school=service.school(int(user['sub']))
    result=[]
    for room in service.repo.classes(school):
        info=service.overview(int(user['sub']),room.id)
        rows=[r for r in info['registros'] if r['data'] and (r['data'].year if hasattr(r['data'],'year') else datetime.fromisoformat(r['data']).year)==room.anoLetivo]
        notes=[float(r['nota']) for r in rows if r['nota'] is not None]
        result.append({'id':room.id,'nome':room.nome,'anoLetivo':room.anoLetivo,'alunos':len(info['alunos']),'atividades':len({r['atividadeId'] for r in rows}),'entregues':sum(bool(r['entregue']) for r in rows),'pendentes':sum(not r['entregue'] for r in rows),'media':round(sum(notes)/len(notes),2) if notes else None})
    return result
