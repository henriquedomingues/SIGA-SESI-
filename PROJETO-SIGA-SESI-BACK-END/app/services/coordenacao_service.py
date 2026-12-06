from fastapi import HTTPException
from sqlalchemy import text
from app.repositories.coordenacao_repository import CoordenacaoRepository
from app.repositories.professor_repository import ProfessorRepository

class CoordenacaoService:
    def __init__(self, db): self.db=db; self.repo=CoordenacaoRepository(db)
    def school(self, user):
        school=self.repo.school(user)
        if not school: raise HTTPException(status_code=403,detail='Usuário sem escola ativa')
        return school
    def overview(self,user,class_id):
        school=self.school(user)
        room=next((dict(x) for x in self.repo.classes(school) if x.id==class_id),None)
        if not room: raise HTTPException(status_code=404,detail='Sala não encontrada')
        return {'sala':room,'alunos':[dict(x) for x in self.repo.students(school,class_id)],'registros':[dict(x) for x in self.repo.rows(school,class_id)]}
    def send(self, professor, data):
        school=self.school(professor)
        row=self.db.execute(text('''SELECT a.idClasseDeAula FROM tblAluno a JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula WHERE a.idUser=:id AND c.idEscola=:school'''),{'id':data.alunoId,'school':school}).first()
        if not row or not ProfessorRepository(self.db).get_class(professor,row.idClasseDeAula): raise HTTPException(status_code=404,detail='Aluno não encontrado nas suas turmas')
        if data.entregaId is not None:
            delivery=self.db.execute(text('''SELECT e.idEntrega FROM tblEntregaAtividade e JOIN tblMensagem m ON m.idMensagem=e.idMensagem WHERE e.idEntrega=:entrega AND e.idAluno=:aluno AND m.idProfessor=:professor'''),{'entrega':data.entregaId,'aluno':data.alunoId,'professor':professor}).first()
            if not delivery: raise HTTPException(status_code=404,detail='Entrega não encontrada')
        try:
            self.db.execute(text('''INSERT INTO tblMensagemCoordenacao (idProfessor,idAluno,idEntrega,idEscola,assunto,mensagem) VALUES (:professor,:aluno,:entrega,:school,:assunto,:mensagem)'''),{'professor':professor,'aluno':data.alunoId,'entrega':data.entregaId,'school':school,'assunto':data.assunto.strip(),'mensagem':data.mensagem.strip()})
            self.db.commit()
        except Exception: self.db.rollback(); raise
        return {'success':True}
