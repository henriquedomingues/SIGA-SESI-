from sqlalchemy import text


class VisaoRepository:
    def __init__(self, db):
        self.db = db

    def rows(self, professor_id, class_id):
        return self.db.execute(text('''
            SELECT m.idMensagem AS atividadeId, m.tituloMensagem AS atividade,
                m.dataMensagem AS data, m.dataLimite AS prazo, m.descricaoMensagem AS descricao,
                COALESCE(mat.nomeMateria, 'Geral') AS materia, e.observacaoAluno, professor.nomeUser AS professor,
                a.idUser AS alunoId, u.nomeUser AS aluno,
                e.idEntrega, e.entregue, e.atrasada, e.dataEnvio,
                e.nota, e.notaDivulgada, e.anotacaoPrivada, e.comentarioProfessor
            FROM tblEntregaAtividade e
            JOIN tblMensagem m ON m.idMensagem = e.idMensagem
            LEFT JOIN tblMateria mat ON mat.idMateria = m.idMateria
            LEFT JOIN tblUser professor ON professor.idUser = m.idProfessor
            JOIN tblAluno a ON a.idUser = e.idAluno
            JOIN tblUser u ON u.idUser = a.idUser
            WHERE a.idClasseDeAula = :class_id AND m.idProfessor = :professor_id
              AND m.categoria = 'ATIVIDADE' AND m.ativa = 1
            ORDER BY m.dataMensagem DESC, m.idMensagem DESC, u.nomeUser
        '''), {'class_id': class_id, 'professor_id': professor_id}).mappings().all()

    def save_grade(self, delivery_id, values):
        self.db.execute(text('''UPDATE tblEntregaAtividade SET nota=:nota, notaDivulgada=:divulgada,
            anotacaoPrivada=:privada, comentarioProfessor=:comentario,
            corrigida=CASE WHEN :nota IS NULL THEN 0 ELSE 1 END WHERE idEntrega=:id'''), {'id': delivery_id, **values})
