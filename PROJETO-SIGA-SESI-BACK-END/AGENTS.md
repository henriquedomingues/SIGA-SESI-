# Stack

- Python 3.12 (imagem Docker); FastAPI 0.135.2 e Uvicorn.
- MySQL, acessado por SQLAlchemy 2.0.48 e PyMySQL.
- Pydantic/Pydantic Settings para payloads e configuração via `.env`.
- JWT (`python-jose`) e Argon2 via Passlib para autenticação.
- SQLAdmin para o painel administrativo em `/admin`.
- `python-multipart` para formulários e anexos.

# Comandos Críticos

- Instalar dependências: `python -m pip install -r requirements.txt`
- Desenvolvimento: `uvicorn main:app --reload`
- Docker build: `docker build -t siga-sesi-backend .`
- Docker run: `docker run --env-file .env -p 8000:8000 siga-sesi-backend`
- Testes: não há suíte ou comando de testes configurado.
- Migrations: não há ferramenta ou migrations versionadas; o schema MySQL já deve existir.
- Lint/format: não há ferramenta ou script configurado.

# Estrutura Importante

- `main.py` → expõe `app` de `app.main`; é o alvo do Uvicorn/Docker.
- `app/main.py` → cria a aplicação, CORS, registra as rotas ativas e o admin.
- `app/api/routes/` → handlers HTTP ativos: login, escolas e notificações.
- `app/services/` → regras de autenticação, bloqueio de tentativas e notificações.
- `app/repositories/` → acesso a dados; notificações usa SQL textual via SQLAlchemy e autenticação usa ORM.
- `app/models/` → mappings ORM somente de `tblUser` e `tblMatricula`.
- `app/schemas/user_schema.py` → contratos Pydantic do login e token.
- `app/core/` → settings, sessão de banco, JWT, senha e dependências de autorização.
- `app/admin_panel/` → autenticação e views do SQLAdmin.
- `app/utils/parsers.py` → parsing/validação de listas JSON e datetimes recebidos em formulários.
- `app/routes/` e `app/config/` → compatibilidade/reexports; prefira os módulos em `app/api`, `app/core` e `app/database` para código novo.

# Regras de Desenvolvimento

- Preserve a divisão handler → service → repository: handlers resolvem `Depends(get_db)`/autorização e delegam regras de negócio aos services.
- Adicione endpoints em `app/api/routes/` e registre explicitamente o router em `app/main.py`; hoje só `auth`, `escolas` e `notificacoes` estão incluídos.
- Use `get_db` para sessões por requisição. Em fluxos de escrita, faça `commit()` apenas depois de todas as operações e `rollback()` ao capturar falhas, como em `NotificacaoService.create_notification`.
- Para tabelas já consultadas pelo domínio de notificações, mantenha o padrão de repository com `text()` e parâmetros nomeados; o SQL é específico de MySQL (`NOW()`, `ON DUPLICATE KEY`, `lastrowid`).
- Use os models/repositórios ORM existentes para `tblUser` e `tblMatricula`; não suponha que as demais tabelas do schema tenham models.
- Valide payloads simples com Pydantic. Para os formulários multipart de notificações, reaproveite `parse_id_list`, `parse_datetime` e as validações no service.
- Erros esperados devem ser `HTTPException` com status apropriado (401/403/404/413/422). Em falhas internas de transação, registre a exceção e retorne uma mensagem genérica, sem vazar detalhes.
- Endpoints protegidos usam `get_current_user`; ao receber um ID de usuário na rota, chame `validate_current_user_id` antes de consultar ou alterar seus dados. Restrições por perfil usam `role_required("ALUNO"|"PROFESSOR")`.
- Tokens são JWT de acesso, com `sub` como `idUser` string e `tipoUser`; gere-os exclusivamente por `create_access_token`. Senhas devem ser verificadas/geradas com o contexto Argon2 já configurado.
- O login exige usuário, tipo em maiúsculas, matrícula ativa na escola e senha válida; o limite de tentativas é mantido em memória por IP.
- Anexos de mensagens são armazenados como bytes no banco e têm limite de 10 MB por arquivo. Preserve a validação antes do commit.
- Mantenha os nomes de colunas/tabelas legados (`idUser`, `tblMensagem`, etc.) exatamente como estão no schema.

# O Que Evitar

- Não trate routers em `app/routes/`, nem os endpoints de aluno/professor, como ativos sem também registrá-los em `app/main.py`.
- Não crie migrations nem altere o schema MySQL por suposição: o repositório não versiona DDL e várias tabelas são externas aos models locais.
- Não interpolar valores do usuário em SQL; use parâmetros nomeados. A interpolação de tabelas/colunas em `get_existing_ids` é segura somente com os alvos internos fixos de `VALIDATION_TARGETS`.
- Não instancie sessões manualmente em handlers; a exceção atual é a autenticação do SQLAdmin, que controla seu próprio ciclo de vida.
- Não remova a validação de propriedade do `id_user`/`id_aluno`, nem substitua Argon2/JWT/configurações sem avaliar compatibilidade.
- Não exponha ou versione `.env`; ele precisa de `database_url` e `secret_key` e é carregado por `app/core/config.py`.
- Não adicione dependências, formatadores ou ferramentas de testes assumindo que já exista uma convenção no projeto.

# Referências Sob Demanda

- Inicialização, CORS e routers ativos: `app/main.py`
- Configuração de ambiente e banco: `app/core/config.py`, `app/database/connection.py`
- JWT, senha e autorização: `app/core/security.py`, `app/core/dependencies.py`
- Login e bloqueio por IP: `app/api/routes/auth.py`, `app/services/auth_service.py`, `app/services/login_attempt_service.py`
- Notificações, uploads, transações e validações: `app/api/routes/notificacoes.py`, `app/services/notificacao_service.py`, `app/repositories/notificacao_repository.py`
- Models e login por matrícula: `app/models/`, `app/repositories/user_repository.py`, `app/repositories/matricula_repository.py`
- Painel administrativo: `app/admin_panel/`
- Dependências e container: `requirements.txt`, `Dockerfile`
