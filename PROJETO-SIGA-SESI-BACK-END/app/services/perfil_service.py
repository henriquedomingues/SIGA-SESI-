from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.repositories.perfil_repository import PerfilRepository

MAX_PHOTO_SIZE = 2 * 1024 * 1024


class PerfilService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = PerfilRepository(db)

    def get(self, user_id: int):
        row = self.repository.get(user_id)
        if not row:
            raise HTTPException(status_code=404, detail='Usuário não encontrado')
        return dict(row)

    def update_contact(self, user_id: int, telefone: str | None, endereco: str | None):
        self.get(user_id)
        try:
            self.repository.update_contact(user_id, telefone.strip() or None if telefone else None, endereco.strip() or None if endereco else None)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        return self.get(user_id)

    def get_photo(self, user_id: int):
        row = self.repository.photo(user_id)
        if not row or not row.fotoPerfil:
            raise HTTPException(status_code=404, detail='Foto não encontrada')
        return row

    def set_photo(self, user_id: int, file: UploadFile):
        self.get(user_id)
        content = file.file.read(MAX_PHOTO_SIZE + 1)
        if len(content) > MAX_PHOTO_SIZE:
            raise HTTPException(status_code=413, detail='A foto deve ter no máximo 2 MB')
        if content.startswith(b'\x89PNG\r\n\x1a\n'):
            content_type = 'image/png'
        elif content.startswith(b'\xff\xd8\xff'):
            content_type = 'image/jpeg'
        elif content.startswith(b'RIFF') and content[8:12] == b'WEBP':
            content_type = 'image/webp'
        else:
            raise HTTPException(status_code=422, detail='Selecione uma imagem JPEG, PNG ou WebP válida')
        try:
            self.repository.update_photo(user_id, content, content_type)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
        return {'success': True}
