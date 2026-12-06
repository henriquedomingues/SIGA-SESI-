from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.admin_panel import setup_admin_panel
from app.api.routes import auth, escolas, notificacoes, professor, perfil, visao, rendimento, coordenacao, conversas, contadores



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth")
app.include_router(escolas.router, prefix="/escolas")
app.include_router(notificacoes.router, prefix="/api")
app.include_router(professor.router, prefix="/api")
app.include_router(perfil.router, prefix="/api")
app.include_router(visao.router, prefix="/api")
app.include_router(rendimento.router, prefix="/api")
app.include_router(coordenacao.router, prefix="/api")
app.include_router(conversas.router, prefix="/api")
app.include_router(contadores.router, prefix="/api")

setup_admin_panel(app)
