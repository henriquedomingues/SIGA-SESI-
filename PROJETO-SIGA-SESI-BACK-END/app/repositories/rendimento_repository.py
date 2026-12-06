from sqlalchemy import text


class RendimentoRepository:
    def __init__(self, db): self.db = db

    def atividades(self, aluno_id):
        return self.db.execute(text('''
            SELECT m.idMensagem AS id, m.tituloMensagem AS titulo, m.dataMensagem AS data,
                   m.dataLimite AS prazo, COALESCE(mat.nomeMateria, 'Geral') AS materia,
                   e.entregue, e.atrasada, e.dataEnvio,
                   CASE WHEN e.notaDivulgada = 1 THEN e.nota ELSE NULL END AS nota,
                   CASE WHEN e.notaDivulgada = 1 THEN e.comentarioProfessor ELSE NULL END AS comentario
            FROM tblEntregaAtividade e
            JOIN tblMensagem m ON m.idMensagem = e.idMensagem
            JOIN tblMensagemAluno ma ON ma.idMensagem = m.idMensagem AND ma.idUser = e.idAluno
            LEFT JOIN tblMateria mat ON mat.idMateria = m.idMateria
            WHERE e.idAluno = :id AND m.categoria = 'ATIVIDADE' AND m.ativa = 1
              AND (m.publicada = 1 OR (m.agendada = 1 AND m.dataAgendamento <= datetime('now','localtime')))
            ORDER BY m.dataMensagem DESC, m.idMensagem DESC
        '''), {'id': aluno_id}).mappings().all()

    def materias(self, aluno_id):
        return [row[0] for row in self.db.execute(text("""
            SELECT DISTINCT mat.nomeMateria FROM tblAluno a
            JOIN (SELECT idClasseDeAula, idMateria FROM tblClasseMateria
                  UNION SELECT idClasseDeAula, idMateria FROM tblProfessorClasseMateria) cm
                 ON cm.idClasseDeAula = a.idClasseDeAula
            JOIN tblMateria mat ON mat.idMateria = cm.idMateria
            WHERE a.idUser = :id ORDER BY mat.nomeMateria
        """), {'id': aluno_id})]
