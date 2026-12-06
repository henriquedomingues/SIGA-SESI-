from fastapi import HTTPException
from sqlalchemy import text
from app.services.coordenacao_service import CoordenacaoService

class ConversaService:
    def __init__(self, db, user): self.db=db; self.user=user; self.id=int(user['sub']); self.role=user.get('tipoUser')
    def access(self, cid):
        if self.role not in ('PROFESSOR','COORDENADOR'): raise HTTPException(403,'Acesso negado')
        school=CoordenacaoService(self.db).school(self.id)
        row=self.db.execute(text('''SELECT mc.*,p.nomeUser AS professor,a.nomeUser AS aluno,c.nomeClasse AS turma,
          m.tituloMensagem AS atividade,m.descricaoMensagem AS descricao,m.dataLimite AS prazo,
          e.entregue,e.atrasada,e.nota FROM tblMensagemCoordenacao mc
          JOIN tblUser p ON p.idUser=mc.idProfessor JOIN tblUser a ON a.idUser=mc.idAluno
          JOIN tblAluno al ON al.idUser=mc.idAluno LEFT JOIN tblClasseDeAula c ON c.idClasseDeAula=al.idClasseDeAula
          LEFT JOIN tblEntregaAtividade e ON e.idEntrega=mc.idEntrega LEFT JOIN tblMensagem m ON m.idMensagem=e.idMensagem
          WHERE mc.id=:id AND mc.idEscola=:school AND (:role='COORDENADOR' OR mc.idProfessor=:user)'''),{'id':cid,'school':school,'role':self.role,'user':self.id}).mappings().first()
        if not row: raise HTTPException(404,'Conversa não encontrada')
        return dict(row)
    def list(self):
        if self.role not in ('PROFESSOR','COORDENADOR'): raise HTTPException(403,'Acesso negado')
        school=CoordenacaoService(self.db).school(self.id)
        return [dict(r) for r in self.db.execute(text('''SELECT mc.id,mc.assunto,mc.mensagem,mc.dataEnvio,mc.lida,mc.idProfessor,mc.idAluno,mc.idEntrega,
          p.nomeUser AS professor,a.nomeUser AS aluno,m.tituloMensagem AS atividade,
          (SELECT COUNT(*) FROM tblConversaResposta r WHERE r.conversaId=mc.id AND ((:role='PROFESSOR' AND r.lidaProfessor=0) OR (:role='COORDENADOR' AND r.lidaCoordenacao=0))) + CASE WHEN :role='COORDENADOR' AND mc.lida=0 THEN 1 ELSE 0 END AS naoLidas
          FROM tblMensagemCoordenacao mc JOIN tblUser p ON p.idUser=mc.idProfessor JOIN tblUser a ON a.idUser=mc.idAluno
          LEFT JOIN tblEntregaAtividade e ON e.idEntrega=mc.idEntrega LEFT JOIN tblMensagem m ON m.idMensagem=e.idMensagem
          WHERE mc.idEscola=:school AND (:role='COORDENADOR' OR mc.idProfessor=:user)
          ORDER BY COALESCE((SELECT MAX(dataEnvio) FROM tblConversaResposta WHERE conversaId=mc.id),mc.dataEnvio) DESC,mc.id DESC'''),{'school':school,'role':self.role,'user':self.id}).mappings()]
    def get(self,cid):
        info=self.access(cid)
        replies=[dict(r) for r in self.db.execute(text('''SELECT r.id,r.texto,r.dataEnvio,r.autorId,u.nomeUser AS autor,u.tipoUser AS perfil
           FROM tblConversaResposta r JOIN tblUser u ON u.idUser=r.autorId WHERE r.conversaId=:id ORDER BY r.id'''),{'id':cid}).mappings()]
        for r in replies:
            r['anexos']=[dict(x) for x in self.db.execute(text('SELECT id,nome,tipo,length(arquivo) AS tamanho FROM tblConversaAnexo WHERE respostaId=:id'),{'id':r['id']}).mappings()]
        return {'conversa':info,'respostas':replies}
    def read(self,cid):
        self.access(cid)
        if self.role=='COORDENADOR':
            self.db.execute(text('UPDATE tblMensagemCoordenacao SET lida=1 WHERE id=:id'),{'id':cid})
            self.db.execute(text('UPDATE tblConversaResposta SET lidaCoordenacao=1 WHERE conversaId=:id'),{'id':cid})
        else: self.db.execute(text('UPDATE tblConversaResposta SET lidaProfessor=1 WHERE conversaId=:id'),{'id':cid})
        self.db.commit()
    def reply(self,cid,message,files):
        self.access(cid); message=(message or '').strip()
        if len(message)>4000 or (not message and not files): raise HTTPException(422,'Escreva uma mensagem ou anexe um arquivo')
        if len(files)>5: raise HTTPException(422,'Envie até 5 arquivos por mensagem')
        attachments=[]
        for f in files:
            content=f.file.read(10*1024*1024+1)
            if len(content)>10*1024*1024: raise HTTPException(413,'Arquivo excede 10 MB')
            attachments.append((f.filename or 'arquivo',f.content_type,content))
        try:
            result=self.db.execute(text('INSERT INTO tblConversaResposta (conversaId,autorId,texto,lidaProfessor,lidaCoordenacao) VALUES (:cid,:user,:msg,:lp,:lc)'),{'cid':cid,'user':self.id,'msg':message,'lp':self.role=='PROFESSOR','lc':self.role=='COORDENADOR'})
            for name,kind,content in attachments:
                self.db.execute(text('INSERT INTO tblConversaAnexo (respostaId,nome,tipo,arquivo) VALUES (:id,:name,:kind,:content)'),{'id':result.lastrowid,'name':name[:255],'kind':kind,'content':content})
            self.db.commit()
        except Exception: self.db.rollback(); raise
        return {'success':True}
