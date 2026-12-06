from sqlalchemy import text
from sqlalchemy.orm import Session


class ProfessorRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_student_photo(self, professor_id: int, student_id: int):
        return self.db.execute(text("""
            SELECT u.fotoPerfil, u.fotoTipo
            FROM tblAluno a
            JOIN tblUser u ON u.idUser = a.idUser
            WHERE a.idUser = :student_id
              AND EXISTS (
                  SELECT 1 FROM tblProfessorClasseMateria pcm
                  WHERE pcm.idUser = :professor_id
                    AND pcm.idClasseDeAula = a.idClasseDeAula
              )
        """), {"professor_id": professor_id, "student_id": student_id}).first()

    def list_classes(self, professor_id: int):
        return self.db.execute(text("""
            SELECT
                c.idClasseDeAula AS id,
                c.nomeClasse AS nome,
                c.anoLetivo AS anoLetivo,
                REPLACE(GROUP_CONCAT(DISTINCT m.nomeMateria), ',', ', ') AS materia,
                COUNT(DISTINCT a.idUser) AS totalAlunos
            FROM tblProfessorClasseMateria pcm
            JOIN tblClasseDeAula c
                ON c.idClasseDeAula = pcm.idClasseDeAula
            JOIN tblMateria m ON m.idMateria = pcm.idMateria
            LEFT JOIN tblAluno a ON a.idClasseDeAula = c.idClasseDeAula
            WHERE pcm.idUser = :professor_id
            GROUP BY c.idClasseDeAula, c.nomeClasse, c.anoLetivo
            ORDER BY c.anoLetivo DESC, c.nomeClasse
        """), {"professor_id": professor_id}).mappings().all()

    def get_class(self, professor_id: int, class_id: int):
        return self.db.execute(text("""
            SELECT
                c.idClasseDeAula AS id,
                c.nomeClasse AS nome,
                c.anoLetivo AS anoLetivo,
                REPLACE(GROUP_CONCAT(DISTINCT m.nomeMateria), ',', ', ') AS materia,
                COUNT(DISTINCT a.idUser) AS totalAlunos
            FROM tblProfessorClasseMateria pcm
            JOIN tblClasseDeAula c
                ON c.idClasseDeAula = pcm.idClasseDeAula
            JOIN tblMateria m ON m.idMateria = pcm.idMateria
            LEFT JOIN tblAluno a ON a.idClasseDeAula = c.idClasseDeAula
            WHERE pcm.idUser = :professor_id
              AND pcm.idClasseDeAula = :class_id
            GROUP BY c.idClasseDeAula, c.nomeClasse, c.anoLetivo
        """), {
            "professor_id": professor_id,
            "class_id": class_id,
        }).mappings().first()

    def list_class_students(self, class_id: int):
        return self.db.execute(text("""
            SELECT a.idUser AS id, u.nomeUser AS nome
            FROM tblAluno a
            JOIN tblUser u ON u.idUser = a.idUser
            WHERE a.idClasseDeAula = :class_id
            ORDER BY u.nomeUser
        """), {"class_id": class_id}).mappings().all()

    def student_belongs_to_class(self, student_id: int, class_id: int) -> bool:
        return self.db.execute(text("""
            SELECT 1
            FROM tblAluno
            WHERE idUser = :student_id AND idClasseDeAula = :class_id
        """), {
            "student_id": student_id,
            "class_id": class_id,
        }).first() is not None

    def list_class_notifications(
        self,
        professor_id: int,
        class_id: int,
        filters: dict,
        limit: int,
        offset: int,
    ):
        query, params = self._class_notifications_query(
            professor_id,
            class_id,
            filters,
        )
        query = """
            SELECT DISTINCT m.idMensagem AS id, m.tituloMensagem AS titulo,
                   m.descricaoMensagem AS descricao, m.dataMensagem AS data,
                   m.categoria, m.prioridade, mat.nomeMateria AS materia
        """ + query + " ORDER BY m.dataMensagem DESC, m.idMensagem DESC LIMIT :limit OFFSET :offset"
        params.update({"limit": limit, "offset": offset})
        return self.db.execute(text(query), params).mappings().all()

    def count_class_notifications(
        self,
        professor_id: int,
        class_id: int,
        filters: dict,
    ) -> int:
        query, params = self._class_notifications_query(
            professor_id,
            class_id,
            filters,
        )
        result = self.db.execute(
            text("SELECT COUNT(DISTINCT m.idMensagem) " + query),
            params,
        ).scalar_one()
        return int(result or 0)

    def get_activity(self, professor_id: int, class_id: int, message_id: int):
        return self.db.execute(text("""
            SELECT m.idMensagem AS id, m.tituloMensagem AS titulo,
                   m.categoria, m.dataLimite AS prazo, m.arquivoObrigatorio,
                   c.nomeClasse AS turma, c.anoLetivo, mat.nomeMateria AS materia,
                   COUNT(DISTINCT a.idUser) AS totalAlunos,
                   SUM(CASE WHEN e.entregue = TRUE THEN 1 ELSE 0 END) AS entregues
            FROM tblMensagem m
            JOIN tblClasseDeAula c ON c.idClasseDeAula = :class_id
            LEFT JOIN tblMateria mat ON mat.idMateria = m.idMateria
            LEFT JOIN tblAluno a ON a.idClasseDeAula = c.idClasseDeAula
            LEFT JOIN tblEntregaAtividade e
                ON e.idMensagem = m.idMensagem AND e.idAluno = a.idUser
            WHERE m.idMensagem = :message_id
              AND m.idProfessor = :professor_id
              AND m.categoria = 'ATIVIDADE'
              AND m.ativa = TRUE
              AND (
                    m.idClasseDeAula = :class_id
                    OR EXISTS (SELECT 1 FROM tblMensagemAluno ma JOIN tblAluno al ON al.idUser = ma.idUser WHERE ma.idMensagem = m.idMensagem AND al.idClasseDeAula = :class_id)
                    OR EXISTS (
                        SELECT 1 FROM tblMensagemClasse mc
                        WHERE mc.idMensagem = m.idMensagem
                          AND mc.idClasseDeAula = :class_id
                  )
              )
            GROUP BY m.idMensagem, m.tituloMensagem, m.categoria, m.dataLimite,
                     m.arquivoObrigatorio, c.nomeClasse, c.anoLetivo, mat.nomeMateria
        """), {
            "professor_id": professor_id,
            "class_id": class_id,
            "message_id": message_id,
        }).mappings().first()

    def get_class_notification(self, professor_id: int, class_id: int, message_id: int):
        return self.db.execute(text("""
            SELECT m.idMensagem AS id, m.tituloMensagem AS titulo,
                   m.descricaoMensagem AS descricao, m.dataMensagem AS data,
                   m.solicitarConfirmacaoLeitura,
                   c.nomeClasse AS turma, c.anoLetivo, mat.nomeMateria AS materia,
                   COUNT(DISTINCT a.idUser) AS totalAlunos,
                   SUM(CASE WHEN ma.lida = TRUE THEN 1 ELSE 0 END) AS vistos
            FROM tblMensagem m
            JOIN tblClasseDeAula c ON c.idClasseDeAula = :class_id
            LEFT JOIN tblMateria mat ON mat.idMateria = m.idMateria
            LEFT JOIN tblAluno a ON a.idClasseDeAula = c.idClasseDeAula
            LEFT JOIN tblMensagemAluno ma
                ON ma.idMensagem = m.idMensagem AND ma.idUser = a.idUser
            WHERE m.idMensagem = :message_id
              AND m.idProfessor = :professor_id
              AND m.categoria = 'AVISO'
              AND m.ativa = TRUE
              AND (
                    m.idClasseDeAula = :class_id
                    OR EXISTS (
                        SELECT 1 FROM tblMensagemClasse mc
                        WHERE mc.idMensagem = m.idMensagem
                          AND mc.idClasseDeAula = :class_id
                  )
              )
            GROUP BY m.idMensagem, m.tituloMensagem, m.descricaoMensagem, m.dataMensagem,
                     m.solicitarConfirmacaoLeitura, c.nomeClasse, c.anoLetivo, mat.nomeMateria
        """), {
            "professor_id": professor_id,
            "class_id": class_id,
            "message_id": message_id,
        }).mappings().first()

    def list_notification_viewers(self, class_id: int, message_id: int):
        return self.db.execute(text("""
            SELECT a.idUser AS alunoId, u.nomeUser AS alunoNome, ma.dataLeitura AS dataLeitura
            FROM tblMensagemAluno ma
            JOIN tblAluno a ON a.idUser = ma.idUser AND a.idClasseDeAula = :class_id
            JOIN tblUser u ON u.idUser = a.idUser
            WHERE ma.idMensagem = :message_id
              AND ma.lida = TRUE
            ORDER BY ma.dataLeitura DESC, u.nomeUser
        """), {"class_id": class_id, "message_id": message_id}).mappings().all()

    def list_activity_deliveries(self, class_id: int, message_id: int):
        return self.db.execute(text("""
            SELECT a.idUser AS alunoId, u.nomeUser AS alunoNome,
                   e.idEntrega AS idEntrega, COALESCE(e.entregue, FALSE) AS entregue,
                   COALESCE(e.atrasada, FALSE) AS atrasada, e.observacaoAluno AS mensagem,
                   e.dataEnvio AS dataEntrega,
                   GROUP_CONCAT(DISTINCT af.nomeArquivo) AS arquivos
            FROM tblAluno a
            JOIN tblUser u ON u.idUser = a.idUser
            LEFT JOIN tblEntregaAtividade e
                ON e.idMensagem = :message_id AND e.idAluno = a.idUser
            LEFT JOIN tblArquivoEntrega af ON af.idEntrega = e.idEntrega
            WHERE a.idClasseDeAula = :class_id
            GROUP BY a.idUser, u.nomeUser, e.idEntrega, e.entregue, e.atrasada,
                     e.observacaoAluno, e.dataEnvio
            ORDER BY u.nomeUser
        """), {"class_id": class_id, "message_id": message_id}).mappings().all()

    def get_activity_delivery(self, class_id: int, message_id: int, delivery_id: int):
        return self.db.execute(text("""
            SELECT e.idEntrega, e.idAluno AS alunoId, e.idMensagem AS atividadeId, e.entregue, e.atrasada, e.nota, e.notaDivulgada, e.anotacaoPrivada, e.comentarioProfessor,
                   e.observacaoAluno AS mensagem, e.dataEnvio AS dataEntrega,
                   u.nomeUser AS alunoNome, c.nomeClasse AS turma, mat.nomeMateria AS materia,
                   m.tituloMensagem AS atividadeTitulo, m.arquivoObrigatorio
            FROM tblEntregaAtividade e
            JOIN tblAluno a ON a.idUser = e.idAluno AND a.idClasseDeAula = :class_id
            JOIN tblUser u ON u.idUser = a.idUser
            JOIN tblClasseDeAula c ON c.idClasseDeAula = a.idClasseDeAula
            JOIN tblMensagem m ON m.idMensagem = e.idMensagem
            LEFT JOIN tblMateria mat ON mat.idMateria = m.idMateria
            WHERE e.idEntrega = :delivery_id
              AND e.idMensagem = :message_id
        """), {
            "class_id": class_id,
            "message_id": message_id,
            "delivery_id": delivery_id,
        }).mappings().first()

    def list_delivery_files(self, delivery_id: int):
        return self.db.execute(text("""
            SELECT idArquivo AS id, nomeArquivo AS nome, tipoArquivo AS tipo,
                   tamanhoArquivo AS tamanho, dataUpload AS dataUpload
            FROM tblArquivoEntrega
            WHERE idEntrega = :delivery_id
            ORDER BY idArquivo
        """), {"delivery_id": delivery_id}).mappings().all()

    def get_delivery_file(self, delivery_id: int, file_id: int):
        return self.db.execute(text("""
            SELECT nomeArquivo AS nome, tipoArquivo AS tipo, arquivo
            FROM tblArquivoEntrega
            WHERE idEntrega = :delivery_id AND idArquivo = :file_id
        """), {"delivery_id": delivery_id, "file_id": file_id}).mappings().first()

    @staticmethod
    def _class_notifications_query(professor_id: int, class_id: int, filters: dict):
        query = """
            FROM tblMensagem m
            LEFT JOIN tblMateria mat ON mat.idMateria = m.idMateria
            WHERE m.idProfessor = :professor_id
              AND m.ativa = TRUE
              AND (
                    m.publicada = TRUE
                    OR (m.agendada = TRUE AND m.dataAgendamento <= datetime('now', 'localtime'))
              )
              AND (
                    m.idClasseDeAula = :class_id
                    OR EXISTS (
                        SELECT 1
                        FROM tblMensagemClasse mc
                        WHERE mc.idMensagem = m.idMensagem
                          AND mc.idClasseDeAula = :class_id
                    )
              )
        """
        params = {"professor_id": professor_id, "class_id": class_id}

        if filters.get("student_id") is not None:
            query += """
                AND EXISTS (
                    SELECT 1
                    FROM tblMensagemAluno ma
                    WHERE ma.idMensagem = m.idMensagem
                      AND ma.idUser = :student_id
                )
            """
            params["student_id"] = filters["student_id"]
        if filters.get("category"):
            query += " AND m.categoria = :category"
            params["category"] = filters["category"]
        if filters.get("search"):
            query += """
                AND (m.tituloMensagem LIKE :search
                     OR m.descricaoMensagem LIKE :search)
            """
            params["search"] = f"%{filters['search']}%"
        if filters.get("date_from"):
            query += " AND DATE(m.dataMensagem) >= :date_from"
            params["date_from"] = filters["date_from"]
        if filters.get("date_to"):
            query += " AND DATE(m.dataMensagem) <= :date_to"
            params["date_to"] = filters["date_to"]

        return query, params
