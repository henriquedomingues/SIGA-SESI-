import fcntl
import os
import sqlite3
import tempfile
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import BASE_DIR, settings


def initialize_database(path: Path) -> None:
    """Inicializa uma vez, sem substituir um banco existente."""
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock_path = path.parent / ".init.lock"
    with lock_path.open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if path.exists():
            migrate_database(path)
            return
        fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".siga-init-")
        os.close(fd)
        try:
            with sqlite3.connect(temporary) as db:
                db.executescript((BASE_DIR / "database" / "DB_SIGA_SESI.sql").read_text(encoding="utf-8"))
                if db.execute("PRAGMA foreign_key_check").fetchone():
                    raise RuntimeError("Banco inicial contém referências inválidas")
            os.replace(temporary, path)
            migrate_database(path)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)


def migrate_database(path: Path) -> None:
    """Atualiza bancos existentes sem substituir usuários, arquivos ou mensagens."""
    with sqlite3.connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        columns = {row[1] for row in db.execute("PRAGMA table_info(tblUser)")}
        if not columns:
            raise RuntimeError("Banco SQLite inválido: tabela tblUser ausente")
        if "sexo" in columns:
            db.execute("ALTER TABLE tblUser DROP COLUMN sexo")
        for name, column_type in (("endereco", "TEXT"), ("fotoPerfil", "BLOB"), ("fotoTipo", "TEXT")):
            if name not in columns:
                db.execute(f'ALTER TABLE tblUser ADD COLUMN "{name}" {column_type}')
        delivery_columns = {row[1] for row in db.execute("PRAGMA table_info(tblEntregaAtividade)")}
        for name, definition in (("notaDivulgada", "INTEGER NOT NULL DEFAULT 0"), ("anotacaoPrivada", "TEXT")):
            if name not in delivery_columns:
                db.execute(f'ALTER TABLE tblEntregaAtividade ADD COLUMN "{name}" {definition}')
        schema = db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND lower(name)='tbluser'").fetchone()[0]
        if "'COORDENADOR'" not in schema:
            # Recreate only tblUser with the same columns and constraints. SQLite preserves
            # references to tblUser because the replacement receives the original name.
            updated = schema.replace('CREATE TABLE "tbluser"', 'CREATE TABLE "tbluser_new"').replace("'ALUNO','PROFESSOR','ADMIN'", "'ALUNO','PROFESSOR','ADMIN','COORDENADOR'")
            if updated == schema or 'tbluser_new' not in updated:
                raise RuntimeError('Esquema de usuários incompatível com a migração de coordenação')
            db.execute(updated)
            db.execute('INSERT INTO tbluser_new SELECT * FROM tbluser')
            db.execute('DROP TABLE tbluser')
            db.execute('ALTER TABLE tbluser_new RENAME TO tbluser')
        db.execute("""CREATE TABLE IF NOT EXISTS tblMensagemCoordenacao (
            id INTEGER PRIMARY KEY AUTOINCREMENT, idProfessor INTEGER NOT NULL REFERENCES tblUser(idUser),
            idAluno INTEGER NOT NULL REFERENCES tblAluno(idUser), idEntrega INTEGER REFERENCES tblEntregaAtividade(idEntrega),
            idEscola INTEGER NOT NULL REFERENCES tblEscola(idEscola), assunto TEXT NOT NULL, mensagem TEXT NOT NULL,
            dataEnvio DATETIME NOT NULL DEFAULT (datetime('now','localtime')), lida INTEGER NOT NULL DEFAULT 0)""")
        db.execute("""CREATE TABLE IF NOT EXISTS tblConversaResposta (
            id INTEGER PRIMARY KEY AUTOINCREMENT, conversaId INTEGER NOT NULL REFERENCES tblMensagemCoordenacao(id) ON DELETE CASCADE,
            autorId INTEGER NOT NULL REFERENCES tblUser(idUser), texto TEXT NOT NULL DEFAULT '',
            dataEnvio DATETIME NOT NULL DEFAULT (datetime('now','localtime')),
            lidaProfessor INTEGER NOT NULL DEFAULT 0, lidaCoordenacao INTEGER NOT NULL DEFAULT 0)""")
        db.execute("""CREATE TABLE IF NOT EXISTS tblConversaAnexo (
            id INTEGER PRIMARY KEY AUTOINCREMENT, respostaId INTEGER NOT NULL REFERENCES tblConversaResposta(id) ON DELETE CASCADE,
            nome TEXT NOT NULL, tipo TEXT, arquivo BLOB NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS tblSigaMigracao (nome TEXT PRIMARY KEY)""")
        if not db.execute("SELECT 1 FROM tblSigaMigracao WHERE nome = 'coordenacao_teste_v1'").fetchone():
            if db.execute('SELECT 1 FROM tblEscola WHERE idEscola=1').fetchone() and not db.execute("SELECT 1 FROM tblUser WHERE emailUser='coordenacao.teste@siga.local' OR cpfUser='00000000999'").fetchone():
                db.execute("INSERT INTO tblUser (nomeUser,cpfUser,emailUser,password,tipoUser) VALUES (?,?,?,?,?)", ('Coordenação Teste','00000000999','coordenacao.teste@siga.local','$argon2id$v=19$m=65536,t=3,p=4$L6epaWtHtck5giSBPNEz2g$ArVZSId6Opd1rpG3RB4x0Fzu7lROdXEw5oZ60+vJ7is','COORDENADOR'))
                db.execute("INSERT INTO tblMatricula (idUser,idEscola,ativo) VALUES (last_insert_rowid(),1,1)")
            db.execute("INSERT INTO tblSigaMigracao (nome) VALUES ('coordenacao_teste_v1')")


sqlite3.register_converter("DATETIME", lambda value: __import__("datetime").datetime.fromisoformat(value.decode()))
database_path = settings.sqlite_path.expanduser().resolve()
initialize_database(database_path)
engine = create_engine(
    f"sqlite:///{database_path}",
    connect_args={"check_same_thread": False, "detect_types": sqlite3.PARSE_DECLTYPES},
)


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, _connection_record):
    dbapi_connection.execute("PRAGMA foreign_keys = ON")


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
