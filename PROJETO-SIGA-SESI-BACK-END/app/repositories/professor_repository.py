from sqlalchemy import text
from sqlalchemy.orm import Session


class ProfessorRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_classes(self, professor_id: int):
        return self.db.execute(text("""
            SELECT
                c.idClasseDeAula AS id,
                c.nomeClasse AS nome,
                c.anoLetivo AS anoLetivo,
                GROUP_CONCAT(
                    DISTINCT m.nomeMateria
                    ORDER BY m.nomeMateria
                    SEPARATOR ', '
                ) AS materia,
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
                GROUP_CONCAT(
                    DISTINCT m.nomeMateria
                    ORDER BY m.nomeMateria
                    SEPARATOR ', '
                ) AS materia,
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

    @staticmethod
    def _class_notifications_query(professor_id: int, class_id: int, filters: dict):
        query = """
            FROM tblMensagem m
            LEFT JOIN tblMateria mat ON mat.idMateria = m.idMateria
            WHERE m.idProfessor = :professor_id
              AND m.ativa = TRUE
              AND (
                    m.publicada = TRUE
                    OR (m.agendada = TRUE AND m.dataAgendamento <= NOW())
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
