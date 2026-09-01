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
