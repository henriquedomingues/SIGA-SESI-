from fastapi import APIRouter, Depends, File, Form, UploadFile, HTTPException
from fastapi.responses import Response
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.services.conversa_service import ConversaService

router=APIRouter(prefix='/conversas',tags=['conversas'])
@router.get('')
def listar(db:Session=Depends(get_db), user:dict=Depends(get_current_user)):
    return ConversaService(db,user).list()
@router.get('/{cid}')
def detalhe(cid:int,db:Session=Depends(get_db),user:dict=Depends(get_current_user)):
    return ConversaService(db,user).get(cid)
@router.post('/{cid}/lida')
def lida(cid:int,db:Session=Depends(get_db),user:dict=Depends(get_current_user)):
    ConversaService(db,user).read(cid);return {'success':True}
@router.post('/{cid}/respostas',status_code=201)
def responder(cid:int,texto:str=Form(''),arquivos:list[UploadFile]=File(default=[]),db:Session=Depends(get_db),user:dict=Depends(get_current_user)):
    return ConversaService(db,user).reply(cid,texto,arquivos)
@router.get('/{cid}/anexos/{aid}')
def anexo(cid:int,aid:int,db:Session=Depends(get_db),user:dict=Depends(get_current_user)):
    ConversaService(db,user).access(cid)
    row=db.execute(text('''SELECT a.nome,a.arquivo FROM tblConversaAnexo a JOIN tblConversaResposta r ON r.id=a.respostaId WHERE a.id=:aid AND r.conversaId=:cid'''),{'aid':aid,'cid':cid}).first()
    if not row: raise HTTPException(404,'Anexo não encontrado')
    return Response(row.arquivo,media_type='application/octet-stream',headers={'Content-Disposition':'attachment','X-Content-Type-Options':'nosniff','Cache-Control':'private, no-store'})
