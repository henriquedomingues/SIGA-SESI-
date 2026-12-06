from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.services.conversa_service import ConversaService
from app.services.coordenacao_service import CoordenacaoService

router=APIRouter(tags=['contadores'])
@router.get('/contadores')
def contadores(db:Session=Depends(get_db),user:dict=Depends(get_current_user)):
    role=user.get('tipoUser');uid=int(user['sub'])
    if role=='ALUNO':
        row=db.execute(text("""SELECT SUM(CASE WHEN ma.lida=0 THEN 1 ELSE 0 END) AS novas,
          SUM(CASE WHEN m.categoria='ATIVIDADE' AND COALESCE(e.entregue,0)=0 THEN 1 ELSE 0 END) AS pendentes
          FROM tblMensagemAluno ma JOIN tblMensagem m ON m.idMensagem=ma.idMensagem LEFT JOIN tblEntregaAtividade e ON e.idMensagem=m.idMensagem AND e.idAluno=ma.idUser
          WHERE ma.idUser=:id AND m.ativa=1 AND (m.publicada=1 OR (m.agendada=1 AND m.dataAgendamento<=datetime('now','localtime')))"""),{'id':uid}).first()
        ids=[r[0] for r in db.execute(text("""SELECT e.idEntrega FROM tblEntregaAtividade e JOIN tblMensagem m ON m.idMensagem=e.idMensagem JOIN tblMensagemAluno ma ON ma.idMensagem=m.idMensagem AND ma.idUser=e.idAluno WHERE e.idAluno=:id AND m.ativa=1 AND m.categoria='ATIVIDADE' AND COALESCE(e.entregue,0)=0 AND (m.publicada=1 OR (m.agendada=1 AND m.dataAgendamento<=datetime('now','localtime')))"""),{'id':uid})]
        return {'notificacoes':row.novas or 0,'pendentes':row.pendentes or 0,'pendentes_ids':ids,'mensagens':0}
    if role in ('PROFESSOR','COORDENADOR'):
        conversations=ConversaService(db,user)
        school=CoordenacaoService(db).school(uid)
        pending=db.execute(text("""SELECT e.idEntrega FROM tblEntregaAtividade e JOIN tblMensagem m ON m.idMensagem=e.idMensagem
          JOIN tblAluno a ON a.idUser=e.idAluno JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula
          WHERE c.idEscola=:school AND m.ativa=1 AND m.categoria='ATIVIDADE' AND COALESCE(e.entregue,0)=0
          AND (:role='COORDENADOR' OR m.idProfessor=:uid)"""),{'school':school,'uid':uid,'role':role}).scalars().all()
        return {'mensagens':sum(r['naoLidas'] for r in conversations.list()),'notificacoes':0,'pendentes':len(pending),'pendentes_ids':pending}
    return {'mensagens':0,'notificacoes':0,'pendentes':0}

@router.post('/contadores/lidas')
def marcar_lidas(tipo:str,db:Session=Depends(get_db),user:dict=Depends(get_current_user)):
    role=user.get('tipoUser'); uid=int(user['sub'])
    if tipo=='mensagens' and role in ('PROFESSOR','COORDENADOR'):
        service=ConversaService(db,user)
        for item in service.list():
            if item['naoLidas']: service.read(item['id'])
        return {'success':True}
    if tipo=='notificacoes' and role=='ALUNO':
        db.execute(text('''UPDATE tblMensagemAluno SET lida=1,dataLeitura=datetime('now','localtime') WHERE idUser=:uid AND lida=0 AND idMensagem IN (SELECT idMensagem FROM tblMensagem WHERE ativa=1 AND (publicada=1 OR (agendada=1 AND dataAgendamento<=datetime('now','localtime'))))'''),{'uid':uid})
        db.commit(); return {'success':True}
    from fastapi import HTTPException
    raise HTTPException(status_code=400,detail='Categoria inválida')
