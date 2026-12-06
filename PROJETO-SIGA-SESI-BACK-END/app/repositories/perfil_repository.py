from sqlalchemy import text
from sqlalchemy.orm import Session


class PerfilRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, user_id: int):
        return self.db.execute(text('''
            SELECT u.idUser AS id, u.nomeUser AS nome, u.cpfUser AS cpf,
                   u.emailUser AS email, u.tipoUser AS perfil, u.endereco,
                   CASE WHEN u.fotoPerfil IS NULL THEN 0 ELSE 1 END AS temFoto,
                   (SELECT telefoneUser FROM tblTelefoneUser WHERE idUser = u.idUser ORDER BY idTelefone LIMIT 1) AS telefone,
                   mat.rm, esc.nomeEscola AS escola, c.nomeClasse AS turma, c.anoLetivo
            FROM tblUser u
            LEFT JOIN tblMatricula mat ON mat.idMatricula = (
                SELECT idMatricula FROM tblMatricula WHERE idUser = u.idUser AND ativo = 1 ORDER BY idMatricula DESC LIMIT 1
            )
            LEFT JOIN tblEscola esc ON esc.idEscola = mat.idEscola
            LEFT JOIN tblAluno a ON a.idUser = u.idUser
            LEFT JOIN tblClasseDeAula c ON c.idClasseDeAula = a.idClasseDeAula
            WHERE u.idUser = :id
        '''), {'id': user_id}).mappings().first()

    def update_contact(self, user_id: int, telefone: str | None, endereco: str | None):
        self.db.execute(text('UPDATE tblUser SET endereco = :endereco WHERE idUser = :id'), {'id': user_id, 'endereco': endereco})
        row = self.db.execute(text('SELECT idTelefone FROM tblTelefoneUser WHERE idUser = :id ORDER BY idTelefone LIMIT 1'), {'id': user_id}).first()
        if row:
            self.db.execute(text('UPDATE tblTelefoneUser SET telefoneUser = :telefone WHERE idTelefone = :id'), {'telefone': telefone, 'id': row.idTelefone})
        elif telefone:
            self.db.execute(text('INSERT INTO tblTelefoneUser (idUser, telefoneUser) VALUES (:id, :telefone)'), {'id': user_id, 'telefone': telefone})

    def photo(self, user_id: int):
        return self.db.execute(text('SELECT fotoPerfil, fotoTipo FROM tblUser WHERE idUser = :id'), {'id': user_id}).first()

    def update_photo(self, user_id: int, content: bytes | None, content_type: str | None):
        self.db.execute(text('UPDATE tblUser SET fotoPerfil = :foto, fotoTipo = :tipo WHERE idUser = :id'), {'foto': content, 'tipo': content_type, 'id': user_id})
