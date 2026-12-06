# SIGA SESI

Aplicação web com Vue, FastAPI e SQLite. O banco não requer servidor MySQL.

## Banco de dados

O arquivo `PROJETO-SIGA-SESI-BACK-END/database/DB_SIGA_SESI.sql` contém o esquema e os dados convertidos do dump original `database/init.txt`, inclusive anexos. Ambos contêm dados pessoais: proteja o acesso e não os publique. A coluna `arquivoObrigatorio`, usada pela aplicação e ausente do dump, foi adicionada com valor padrão 0.

Na primeira inicialização do backend, o script cria automaticamente `PROJETO-SIGA-SESI-BACK-END/database/data/siga_sesi.sqlite3`. Nas inicializações seguintes, o banco existente é preservado; editar o SQL não altera um banco já criado. Faça cópias de segurança do arquivo SQLite quando a aplicação estiver parada. O diretório de dados é ignorado pelo Git. Para mudar o caminho, defina `SQLITE_PATH` no ambiente ou no `.env` do backend. Proteja também qualquer cópia do banco.

O dump é um retrato dos dados na data em que foi gerado, não uma cópia do conteúdo atual de um servidor MySQL. Para importar dados posteriores será necessário exportá-los e convertê-los separadamente.

## Execução

Configure `SECRET_KEY` em `PROJETO-SIGA-SESI-BACK-END/.env`, instale as dependências de `requirements.txt` e execute `uvicorn main:app --reload` nessa pasta. A interface pode ser iniciada com `npm ci` e `npm run dev` em `PROJETO-SIGA-SESI-FRONT-END/front-end-vue`. Alternativamente, use `docker compose up --build` na raiz; o diretório do backend é montado no contêiner, preservando o banco no projeto. A API atende na porta 8000 e a interface na 5173.

O banco existente é atualizado na inicialização para suportar telefone, endereço e foto do perfil; a coluna `sexo` é removida do SQLite. O arquivo histórico `database/init.txt` permanece como arquivo de origem, sem alterações. Fotos de perfil aceitam PNG, JPEG ou WebP de até 2 MB.
