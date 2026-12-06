from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user_id
from app.database.connection import get_db
from app.services.perfil_service import PerfilService

router = APIRouter(prefix='/perfil', tags=['perfil'])


class ContatoPerfil(BaseModel):
    model_config = ConfigDict(extra='forbid')
    telefone: str | None = Field(default=None, max_length=20)
    endereco: str | None = Field(default=None, max_length=255)


@router.get('')
def consultar_perfil(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    return PerfilService(db).get(user_id)


@router.put('')
def atualizar_contato(data: ContatoPerfil, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    return PerfilService(db).update_contact(user_id, data.telefone, data.endereco)


@router.get('/foto')
def consultar_foto(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    photo = PerfilService(db).get_photo(user_id)
    return Response(photo.fotoPerfil, media_type=photo.fotoTipo, headers={'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff'})


@router.put('/foto')
def atualizar_foto(arquivo: UploadFile = File(...), user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    return PerfilService(db).set_photo(user_id, arquivo)
