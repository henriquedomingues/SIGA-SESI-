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

@router.get('/coordenacao/pessoas/{person_id}')
def pessoa(person_id:int,db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    service=CoordenacaoService(db);school=service.school(int(user['sub']))
    person=db.execute(text('''SELECT u.idUser AS id,u.nomeUser AS nome,u.tipoUser AS perfil,u.cpfUser AS cpf,u.emailUser AS email,u.endereco,mat.rm,mat.ativo,mat.idEscola,
       (SELECT nomeEscola FROM tblEscola WHERE idEscola=mat.idEscola) AS escola,
       (SELECT telefoneUser FROM tblTelefoneUser WHERE idUser=u.idUser ORDER BY idTelefone LIMIT 1) AS telefone,
       c.nomeClasse AS turma,c.idClasseDeAula AS salaId
       FROM tblUser u JOIN tblMatricula mat ON mat.idUser=u.idUser AND mat.ativo=1
       LEFT JOIN tblAluno a ON a.idUser=u.idUser LEFT JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula
       WHERE u.idUser=:id AND mat.idEscola=:school AND u.tipoUser IN ('PROFESSOR','ALUNO') LIMIT 1'''),{'id':person_id,'school':school}).mappings().first()
    if not person: raise HTTPException(404,'Pessoa não encontrada')
    data=dict(person)
    if person['perfil']=='PROFESSOR':
        data['turmas']=[dict(r) for r in db.execute(text('''SELECT DISTINCT c.idClasseDeAula AS id,c.nomeClasse AS nome,c.anoLetivo,mat.nomeMateria AS materia FROM tblProfessorClasseMateria pcm JOIN tblClasseDeAula c ON c.idClasseDeAula=pcm.idClasseDeAula JOIN tblMateria mat ON mat.idMateria=pcm.idMateria WHERE pcm.idUser=:id AND c.idEscola=:school'''),{'id':person_id,'school':school}).mappings()]
        data['atividades']=[dict(r) for r in db.execute(text('''SELECT DISTINCT m.idMensagem AS id,m.tituloMensagem AS titulo,m.dataMensagem AS data,m.descricaoMensagem AS descricao,m.dataLimite AS prazo,m.prioridade,m.publicada,m.ativa,mat.nomeMateria AS materia,m.categoria FROM tblMensagem m LEFT JOIN tblMateria mat ON mat.idMateria=m.idMateria JOIN tblMensagemAluno ma ON ma.idMensagem=m.idMensagem JOIN tblAluno a ON a.idUser=ma.idUser JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula WHERE m.idProfessor=:id AND c.idEscola=:school ORDER BY m.dataMensagem DESC'''),{'id':person_id,'school':school}).mappings()]
        data['avaliacoes']=[dict(r) for r in db.execute(text('''SELECT u.nomeUser AS aluno,m.tituloMensagem AS atividade,e.nota,e.notaDivulgada,e.comentarioProfessor,e.anotacaoPrivada,e.entregue,e.atrasada,e.dataEnvio,e.observacaoAluno FROM tblEntregaAtividade e JOIN tblMensagem m ON m.idMensagem=e.idMensagem JOIN tblAluno a ON a.idUser=e.idAluno JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula JOIN tblUser u ON u.idUser=a.idUser WHERE m.idProfessor=:id AND c.idEscola=:school AND (e.nota IS NOT NULL OR e.anotacaoPrivada IS NOT NULL OR e.comentarioProfessor IS NOT NULL)'''),{'id':person_id,'school':school}).mappings()]
    else:
        data['atividades']= [r for r in service.overview(int(user['sub']),person['salaId'])['registros'] if r['alunoId']==person_id] if person['salaId'] else []
    data['matriculas']=[dict(row) for row in db.execute(text("""SELECT m.idMatricula,m.rm,m.ativo,e.nomeEscola AS escola FROM tblMatricula m JOIN tblEscola e ON e.idEscola=m.idEscola WHERE m.idUser=:id AND m.idEscola=:school ORDER BY m.idMatricula DESC"""), {'id':person_id,'school':school}).mappings()]
    if person['perfil']=='ALUNO':
        data['notificacoes']=[dict(row) for row in db.execute(text("""SELECT m.idMensagem AS id,m.tituloMensagem AS titulo,m.descricaoMensagem AS descricao,m.dataMensagem AS data,m.categoria,m.prioridade,ma.lida,ma.dataLeitura,p.nomeUser AS professor,mat.nomeMateria AS materia FROM tblMensagemAluno ma JOIN tblMensagem m ON m.idMensagem=ma.idMensagem LEFT JOIN tblUser p ON p.idUser=m.idProfessor LEFT JOIN tblMateria mat ON mat.idMateria=m.idMateria WHERE ma.idUser=:id AND EXISTS (SELECT 1 FROM tblMatricula professor_school WHERE professor_school.idUser=m.idProfessor AND professor_school.idEscola=:school) ORDER BY m.dataMensagem DESC"""),{'id':person_id,'school':school}).mappings()]
    for activity in data.get('atividades', []):
        if activity.get('idEntrega'):
            activity['arquivos']=[dict(row) for row in db.execute(text('SELECT idArquivo AS id, nomeArquivo AS nome, tipoArquivo AS tipo, tamanhoArquivo AS tamanho FROM tblArquivoEntrega WHERE idEntrega=:id'), {'id':activity['idEntrega']}).mappings()]
    data['telefones']=[row[0] for row in db.execute(text('SELECT telefoneUser FROM tblTelefoneUser WHERE idUser=:id ORDER BY idTelefone'),{'id':person_id}) if row[0]]
    return data

@router.get('/coordenacao/pessoas/{person_id}/foto')
def foto_pessoa(person_id:int,db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    school=CoordenacaoService(db).school(int(user['sub']))
    row=db.execute(text('''SELECT u.fotoPerfil,u.fotoTipo FROM tblUser u JOIN tblMatricula m ON m.idUser=u.idUser AND m.ativo=1 WHERE u.idUser=:id AND m.idEscola=:school AND u.tipoUser IN ('ALUNO','PROFESSOR') LIMIT 1'''),{'id':person_id,'school':school}).first()
    if not row or not row.fotoPerfil: raise HTTPException(404,'Foto não encontrada')
    return Response(row.fotoPerfil,media_type=row.fotoTipo,headers={'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'})

@router.get('/coordenacao/professores')
def professores(db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    school=CoordenacaoService(db).school(int(user['sub']))
    result=[dict(row) for row in db.execute(text('''SELECT DISTINCT u.idUser AS id,u.nomeUser AS nome FROM tblUser u JOIN tblMatricula m ON m.idUser=u.idUser AND m.ativo=1 WHERE u.tipoUser='PROFESSOR' AND m.idEscola=:school ORDER BY u.nomeUser'''),{'school':school}).mappings()]
    assignments=db.execute(text('''SELECT DISTINCT pcm.idUser AS professorId, c.idClasseDeAula AS salaId, c.nomeClasse AS turma, c.anoLetivo, mat.nomeMateria AS materia FROM tblProfessorClasseMateria pcm JOIN tblClasseDeAula c ON c.idClasseDeAula=pcm.idClasseDeAula JOIN tblMateria mat ON mat.idMateria=pcm.idMateria WHERE c.idEscola=:school ORDER BY c.anoLetivo DESC,c.nomeClasse,mat.nomeMateria'''), {'school':school}).mappings().all()
    grouped={}
    for row in assignments: grouped.setdefault(row['professorId'], []).append(dict(row))
    for professor in result: professor['turmas']=grouped.get(professor['id'], [])
    return result

@router.get('/coordenacao/alunos')
def alunos_escola(db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    school=CoordenacaoService(db).school(int(user['sub']))
    return [dict(row) for row in db.execute(text('''SELECT a.idUser AS id,u.nomeUser AS nome,c.idClasseDeAula AS salaId,c.nomeClasse AS turma,c.anoLetivo
       FROM tblAluno a JOIN tblUser u ON u.idUser=a.idUser JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula
       WHERE c.idEscola=:school ORDER BY u.nomeUser'''),{'school':school}).mappings()]

@router.get('/coordenacao/entregas/{delivery_id}/arquivos/{file_id}')
def arquivo_aluno(delivery_id:int,file_id:int,db:Session=Depends(get_db),user:dict=Depends(role_required('COORDENADOR'))):
    school=CoordenacaoService(db).school(int(user['sub']))
    row=db.execute(text("""SELECT f.arquivo FROM tblArquivoEntrega f JOIN tblEntregaAtividade e ON e.idEntrega=f.idEntrega JOIN tblAluno a ON a.idUser=e.idAluno JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula WHERE f.idArquivo=:file AND e.idEntrega=:delivery AND c.idEscola=:school"""),{'file':file_id,'delivery':delivery_id,'school':school}).first()
    if not row or row.arquivo is None: raise HTTPException(404,detail='Arquivo não encontrado')
    return Response(row.arquivo,media_type='application/octet-stream',headers={'Content-Disposition':'attachment','X-Content-Type-Options':'nosniff','Cache-Control':'private, no-store'})
