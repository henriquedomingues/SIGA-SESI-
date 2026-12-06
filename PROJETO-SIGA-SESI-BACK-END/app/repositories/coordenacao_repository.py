from sqlalchemy import text

class CoordenacaoRepository:
    def __init__(self, db): self.db = db

    def school(self, user_id):
        return self.db.execute(text('SELECT idEscola FROM tblMatricula WHERE idUser=:id AND ativo=1 LIMIT 1'), {'id':user_id}).scalar()

    def classes(self, school):
        return self.db.execute(text('SELECT idClasseDeAula AS id, nomeClasse AS nome, anoLetivo FROM tblClasseDeAula WHERE idEscola=:school ORDER BY anoLetivo DESC,nomeClasse'), {'school':school}).mappings().all()

    def rows(self, school, class_id):
        return self.db.execute(text('''
          SELECT m.idMensagem AS atividadeId,m.tituloMensagem AS atividade,m.descricaoMensagem AS descricao,
                 m.dataMensagem AS data,m.dataLimite AS prazo,m.prioridade,m.solicitarConfirmacaoLeitura,m.agendada,m.dataAgendamento,m.publicada,m.permitirAtraso,m.arquivoObrigatorio,m.ativa,COALESCE(mat.nomeMateria,'Geral') AS materia,
                 a.idUser AS alunoId,u.nomeUser AS aluno,e.idEntrega,e.entregue,e.atrasada,e.dataEnvio,e.observacaoAluno,
                 e.nota,e.notaDivulgada,e.comentarioProfessor,e.anotacaoPrivada,e.bloqueada,e.corrigida,prof.nomeUser AS professor
          FROM tblEntregaAtividade e JOIN tblMensagem m ON m.idMensagem=e.idMensagem
          JOIN tblAluno a ON a.idUser=e.idAluno JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula
          JOIN tblUser u ON u.idUser=a.idUser LEFT JOIN tblUser prof ON prof.idUser=m.idProfessor
          LEFT JOIN tblMateria mat ON mat.idMateria=m.idMateria
          WHERE c.idEscola=:school AND c.idClasseDeAula=:class_id AND m.categoria='ATIVIDADE' AND m.ativa=1
          ORDER BY m.dataMensagem DESC,u.nomeUser
        '''), {'school':school,'class_id':class_id}).mappings().all()

    def students(self, school, class_id):
        return self.db.execute(text('''SELECT a.idUser AS id,u.nomeUser AS nome FROM tblAluno a
          JOIN tblClasseDeAula c ON c.idClasseDeAula=a.idClasseDeAula JOIN tblUser u ON u.idUser=a.idUser
          WHERE c.idEscola=:school AND c.idClasseDeAula=:class_id ORDER BY u.nomeUser'''),{'school':school,'class_id':class_id}).mappings().all()

    def inbox(self, school):
        return self.db.execute(text('''SELECT mc.id,mc.assunto,mc.mensagem,mc.dataEnvio,mc.lida,mc.idEntrega,
            p.nomeUser AS professor,a.nomeUser AS aluno,c.nomeClasse AS turma,m.tituloMensagem AS atividade
            FROM tblMensagemCoordenacao mc JOIN tblUser p ON p.idUser=mc.idProfessor
            JOIN tblUser a ON a.idUser=mc.idAluno JOIN tblAluno al ON al.idUser=mc.idAluno
            LEFT JOIN tblClasseDeAula c ON c.idClasseDeAula=al.idClasseDeAula
            LEFT JOIN tblEntregaAtividade e ON e.idEntrega=mc.idEntrega LEFT JOIN tblMensagem m ON m.idMensagem=e.idMensagem
            WHERE mc.idEscola=:school ORDER BY mc.dataEnvio DESC,mc.id DESC'''),{'school':school}).mappings().all()
