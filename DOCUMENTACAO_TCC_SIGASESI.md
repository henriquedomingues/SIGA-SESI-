# SIGA SESI

## Documentação técnica e acadêmica — estágio atual

**Curso:** Análise e Desenvolvimento de Sistemas  
**Natureza:** Projeto em desenvolvimento para TCC  
**Base da análise:** código-fonte, configurações, script de banco e histórico Git disponíveis no repositório, analisados em 15 de setembro de 2026.

> **Critério de evidência.** “Implementado” significa que há código ativo e/ou estrutura de dados correspondente. “Parcial” indica uma implementação existente com lacunas, inconsistências ou sem validação ponta a ponta. “Planejado” decorre da proposta ou de artefatos não ligados à aplicação ativa. Onde não há evidência suficiente, registra-se expressamente essa limitação.

## Resumo executivo

O SIGA SESI é uma plataforma web em desenvolvimento para concentrar comunicação escolar e acompanhamento de atividades no contexto descrito pelo projeto. A necessidade identificada é reduzir a dispersão de informações acadêmicas entre meios distintos, oferecendo um ponto de acesso para publicação de avisos e atividades, consulta pelo aluno e acompanhamento pelo professor.

No estágio analisado, a solução possui uma aplicação Vue 3 com interfaces de login, área de aluno e área de professor; uma API FastAPI; banco MySQL; autenticação por senha com Argon2 e token JWT; e orquestração local por Docker Compose. O aluno autenticado consulta mensagens destinadas a ele, filtra-as, marca leituras e envia entregas com anexos. O professor possui telas para criar avisos/atividades, selecionar turmas ou alunos, consultar salas sob sua responsabilidade e visualizar leituras, entregas e arquivos. Há também painel SQLAdmin para usuários do tipo `ADMIN`, limitado aos cadastros de usuário e matrícula.

O projeto ainda não realiza todo o escopo inicialmente proposto. Não existem perfil, rotas ou telas de coordenador e responsável; não há funcionalidade de correção/nota/reabertura, embora o banco possua colunas/tabela relacionadas; não há testes automatizados. Há incompatibilidade relevante entre o código atual e o script de inicialização: a aplicação consulta e grava `tblMensagem.arquivoObrigatorio`, coluna que não está definida no `database/init.sql`. Assim, o resultado atual deve ser apresentado como protótipo funcional em evolução, cuja consolidação requer alinhamento de banco, endurecimento das permissões e testes integrados.

---

# 1. Introdução e contexto

## 1.1 Tema, problema e justificativa

O tema é o desenvolvimento de um sistema de informação web para comunicação e acompanhamento acadêmico. Conforme a proposta fornecida, o problema é a comunicação, a organização e o acompanhamento de atividades escolares dispersos em diferentes meios. Os arquivos não comprovam quais meios são usados pela instituição nem quantificam o problema; portanto, não é possível afirmar dados institucionais, volume de usuários ou impacto já medido.

A centralização proposta é relevante porque pode reunir avisos, atividades, prazos e entregas em uma interface com perfis distintos. Espera-se que alunos encontrem demandas acadêmicas com mais organização, professores publiquem e acompanhem conteúdos em um mesmo ambiente, e a instituição disponha de uma base para acompanhamento. A participação de coordenadores e responsáveis integra a visão original, porém ainda não está materializada no sistema analisado.

## 1.2 Objetivos

**Objetivo geral.** Desenvolver uma plataforma web para centralizar a comunicação entre perfis escolares e o acompanhamento de avisos, atividades e entregas, no contexto do SIGA SESI.

| Objetivo específico | Situação |
|---|---|
| Autenticar usuários vinculados a uma escola e liberar acesso por perfil | Implementado para ALUNO e PROFESSOR; ADMIN usa fluxo separado do painel |
| Disponibilizar avisos e atividades a alunos destinatários | Implementado, sujeito ao alinhamento do schema |
| Permitir confirmação de leitura e filtros de mensagens | Implementado |
| Permitir envio de entrega com observação e arquivos | Parcial: existe no código, sem validação automatizada e com validação de tamanho ausente nesse fluxo |
| Permitir ao professor criar comunicações e selecionar destinatários | Parcial: existe, mas a rota de criação não exige papel PROFESSOR nem vincula o autor autenticado |
| Permitir professor consultar turmas, mensagens, visualizações e entregas | Implementado no código e nas telas |
| Oferecer visão de coordenação e de responsáveis | Não implementado |
| Corrigir, atribuir nota e reabrir atividades | Não implementado, embora o banco antecipe campos/registro para isso |

## 1.3 Público-alvo e perfis

| Perfil | Papel evidenciado |
|---|---|
| Aluno | Faz login, visualiza mensagens destinadas a si, marca leitura e envia entrega de atividade. |
| Professor | Faz login, cria aviso/atividade, consulta suas salas e acompanha mensagens, visualizações e entregas. |
| Administrador | Perfil `ADMIN` existente no banco e no SQLAdmin; administra usuários e matrículas pelo painel `/admin`. Não há tela SPA nem rota JWT para ele. |
| Coordenador | Planejado na proposta; não há tipo correspondente no `enum` de usuários, endpoint ou tela. |
| Pai/Responsável | Planejado na proposta; não há entidade, relacionamento, endpoint ou tela. |

---

# 2. Requisitos identificados

## 2.1 Requisitos funcionais

| ID | Descrição | Perfil | Status |
|---|---|---|---|
| RF01 | Autenticar por e-mail, CPF ou RM, senha, tipo e escola. | Aluno/Professor/Admin | Implementado |
| RF02 | Validar vínculo de matrícula ativo na escola selecionada antes de emitir token. | Aluno/Professor/Admin | Implementado |
| RF03 | Listar escolas na tela de login. | Público | Parcial: endpoint retorna lista fixa, não consulta o banco. |
| RF04 | Criar aviso ou atividade com prioridade, destinatários, agendamento e anexos. | Professor | Parcial |
| RF05 | Destinar mensagem a turmas e/ou alunos específicos. | Professor | Implementado no serviço/repositório |
| RF06 | Criar registro de entrega para destinatários de atividades. | Aluno | Implementado no serviço/repositório |
| RF07 | Consultar mensagens próprias com filtros de leitura, matéria, categoria, prioridade e período. | Aluno | Implementado |
| RF08 | Confirmar leitura individual ou de todas as mensagens. | Aluno | Implementado |
| RF09 | Enviar ou atualizar entrega, observação e arquivos. | Aluno | Parcial |
| RF10 | Bloquear entrega, exigir arquivo e controlar atraso conforme atividade. | Aluno | Parcial; regra existe, mas depende de coluna ausente no script. |
| RF11 | Listar salas atribuídas ao professor e alunos por sala. | Professor | Implementado |
| RF12 | Consultar mensagens de sala com busca, filtros e paginação. | Professor | Implementado |
| RF13 | Consultar visualizadores de aviso, entregas e baixar arquivo de entrega. | Professor | Implementado |
| RF14 | Administrar usuários e matrículas no painel administrativo. | Admin | Implementado com escopo limitado |
| RF15 | Acompanhar alunos como coordenador. | Coordenador | Não implementado |
| RF16 | Acompanhar vida escolar como responsável. | Responsável | Não implementado |
| RF17 | Corrigir entrega, nota, comentário e reabertura. | Professor | Não implementado |

## 2.2 Requisitos não funcionais observados

| Área | Evidência / situação |
|---|---|
| Segurança | JWT de acesso com expiração de 30 minutos configurável, Argon2, senha excluída do formulário de edição administrativa e consultas SQL parametrizadas. Há fragilidades descritas no capítulo 10. |
| Usabilidade | UI SPA com Vuetify, feedback de carregamento/erro em telas e filtros. |
| Responsividade | Há componentes Vuetify e media queries em telas de sala; não há teste formal de responsividade. |
| Manutenibilidade | Backend separa rotas, serviços e repositórios; frontend centraliza HTTP em `services/api.ts`. Existem módulos legados/reexports e regras ainda concentradas em serviços SQL. |
| Compatibilidade | Frontend exige Node `^20.19.0` ou `>=22.12.0`; Docker usa navegador/cliente web compatível. Não há matriz formal de navegadores. |
| Disponibilidade/escalabilidade | Não há SLA, monitoramento, cache, fila ou estratégia de escala registrada. |
| Acessibilidade | Componentes de UI trazem semântica básica, mas não há auditoria, metas WCAG ou testes de teclado/leitor de tela. |

---

# 3. Tecnologias e arquitetura

## 3.1 Tecnologias utilizadas

| Tecnologia | Versão disponível | Função | Onde é utilizada |
|---|---:|---|---|
| Python | 3.12 na imagem Docker | Linguagem do backend | `PROJETO-SIGA-SESI-BACK-END` |
| FastAPI | 0.135.2 | API HTTP | `app/main.py`, rotas |
| Uvicorn | 0.42.0 | Servidor ASGI | Dockerfile/comando de desenvolvimento |
| SQLAlchemy | 2.0.48 | Sessões, ORM e SQL textual | `database`, models, repositories |
| PyMySQL | 1.1.2 | Driver MySQL | URL de conexão |
| MySQL | 8.0 / dump 8.0.46 | Banco relacional | `database/init.sql`, Compose |
| Pydantic / Settings | 2.12.5 / 2.13.1 | Contratos e `.env` | schemas e `core/config.py` |
| python-jose | 3.5.0 | JWT | `core/security.py` |
| Passlib + Argon2 | 1.7.4 / esquema Argon2 | Hash/verificação de senha | `core/security.py` |
| SQLAdmin | 0.31.0 | Painel administrativo | `app/admin_panel` |
| python-multipart | 0.0.22 | Formulários e upload | rotas de notificações |
| Vue | 3.5.32 | SPA | `src` |
| TypeScript | 5.9.3 | Tipagem frontend | views, router, configuração |
| Vite | 7.3.1 | Build e servidor local | `vite.config.ts`, scripts npm |
| Vue Router | 4.6.4 | Rotas e guardas SPA | `src/router/index.ts` |
| Vuetify | 4.0.3 | Biblioteca visual | views e plugin |
| Pinia | 3.0.4 | Estado | há somente store contador de template, sem uso no produto |
| Axios | 1.13.6 | Cliente HTTP | `src/services/api.ts` |
| jwt-decode | 4.0.0 | Leitura do JWT no guarda frontend | router |
| Sass / Material Design Icons | 1.98.0 / 7.4.47 | Estilos e ícones | frontend |
| Docker / Docker Compose | não fixada | Execução de MySQL, API e SPA | Dockerfiles e `docker-compose.yml` |
| npm | lockfile presente | Gerenciador de pacotes frontend | `package-lock.json` |
| Git | histórico presente | Versionamento | `.git` |

## 3.2 Arquitetura real

```text
Usuário
  ↓ navegador
Vue 3 + Vuetify (SPA, Router e Axios)
  ↓ HTTP/JSON ou multipart + Bearer JWT
FastAPI
  ↓ rotas → serviços → repositórios/modelos
SQLAlchemy + PyMySQL
  ↓
MySQL (dbsigasesi)
```

O frontend usa uma instância Axios com URL base configurável por `VITE_API_BASE_URL` e fallback `http://localhost:8000`; o interceptor inclui `Authorization: Bearer <token>`. O backend registra ativamente `auth`, `escolas`, `notificacoes` e `professor`. Arquivos presentes em `app/routes/` e rotas de aluno não são incluídos em `app/main.py` e, portanto, não pertencem à API ativa. O Docker Compose cria os serviços `mysql`, `backend` e `frontend`; a aplicação de banco é inicializada por `database/init.sql` somente quando o volume é novo.

Autenticação usa token JWT com `sub` (ID) e `tipoUser`; autorização ocorre por `role_required` em endpoints de professor e por comparação do ID de rota com o `sub` nos endpoints pessoais. O guarda frontend complementa a navegação, mas não substitui autorização do servidor.

## 3.3 Estrutura de diretórios

| Caminho | Responsabilidade |
|---|---|
| `PROJETO-SIGA-SESI-FRONT-END/front-end-vue/src` | Código da SPA. |
| `src/views` | Login e criação de comunicação pelo professor. |
| `src/views/viewsAlunos` | Layout e lista de notificações do aluno. |
| `src/views/viewsProfessores` | Layout, central, sala e detalhes de acompanhamento. |
| `src/router` | Rotas privadas e guarda de token/papel. |
| `src/services` | Instância Axios compartilhada. |
| `src/composables` | Usuário autenticado e tema persistido. |
| `src/plugins` | Configuração Vuetify. |
| `app/api/routes` | Handlers HTTP ativos do backend. |
| `app/services` | Regras de autenticação, notificações e professor. |
| `app/repositories` | Consultas/escritas no banco. |
| `app/models` | Mapeamentos ORM de usuário e matrícula. |
| `app/core` / `app/database` | Configuração, segurança, dependências e sessão. |
| `app/admin_panel` | Painel SQLAdmin de usuário e matrícula. |
| `database/init.sql` | DDL e dados iniciais MySQL. |
| `app/routes` e `app/config` | Camada legada/de compatibilidade; não é a referência dos routers ativos. |

---

# 4. Banco de dados

## 4.1 Modelo de dados

O script define 17 tabelas InnoDB, charset `utf8mb4`, sem views, procedures ou triggers. Ele contém dados iniciais, inclusive usuários, mensagens, entregas e blobs de exemplo; tais dados devem ser tratados como ambiente de desenvolvimento, não como dados de produção. O dump expõe metadados pessoais em conteúdo binário inserido; não devem ser republicados em documentação/apresentações.

| Tabela | Colunas principais / papel |
|---|---|
| `tblUser` | `idUser` (PK), nome, CPF único, e-mail único, hash de senha, `tipoUser` (`ALUNO`, `PROFESSOR`, `ADMIN`) e sexo. |
| `tblAluno` | PK/FK `idUser`, turma opcional; especialização de usuário. |
| `tblProfessor` | PK/FK `idUser`; especialização de usuário. |
| `tblMatricula` | PK `idMatricula`, usuário, escola, RM e ativo; único composto (`idUser`, `ativo`). |
| `tblEscola` | PK, nome e código `ceEscola`. |
| `tblEmailEscola`, `tblTelefoneEscola` | Contatos vinculados à escola. |
| `tblTelefoneUser` | Contato vinculado ao usuário. |
| `tblClasseDeAula` | PK, nome, ano letivo e escola. |
| `tblMateria` | PK e nome da disciplina. |
| `tblClasseMateria` | Associação N:N entre classe e matéria. |
| `tblProfessorClasseMateria` | Associação ternária professor–matéria–classe. |
| `tblMensagem` | Aviso/atividade, título, descrição, autor, matéria, classe, prioridade, agendamento, publicação, prazo, atraso e ativa. |
| `tblMensagemClasse` | Associação N:N de mensagem e classe. |
| `tblMensagemAluno` | Associação mensagem–aluno com leitura, data e indicador de destinatário direto. |
| `tblAnexo` | Anexos de mensagem em `longblob`. |
| `tblEntregaAtividade` | Entrega por aluno/mensagem: envio, atraso, bloqueio, nota, comentário e correção. |
| `tblArquivoEntrega` | Arquivos de entrega em `longblob`. |
| `tblReaberturaAtividade` | Registro de novo prazo, professor e motivo. |

## 4.2 Relacionamentos e integridade

`tblUser` se especializa em `tblAluno` e `tblProfessor` em relação 1:0..1; cada aluno pode estar em uma turma, e uma turma possui vários alunos. Escola possui turmas e contatos; matrícula relaciona usuário e escola. Turma e matéria são N:N por `tblClasseMateria`; professor, matéria e turma são N:N:N por `tblProfessorClasseMateria`.

Uma mensagem pode apontar para matéria, classe principal e professor; pode alcançar várias classes por `tblMensagemClasse` e vários alunos por `tblMensagemAluno`. A tabela de destinatários conserva o estado de leitura. Para atividade, `tblEntregaAtividade` conecta mensagem e aluno; cada entrega pode ter muitos arquivos e registros de reabertura. As FKs aplicam `CASCADE` em associações e anexos; em alguns vínculos de mensagem usam `SET NULL`.

**Inconsistência crítica.** O backend inclui `arquivoObrigatorio` no `INSERT` e no `SELECT` de `tblMensagem`; essa coluna não está na definição da tabela do script. Em banco criado exclusivamente pelo `init.sql`, criação, consulta de prazo e telas do professor podem falhar. Também não há migrations versionadas para reconciliar esta alteração.

---

# 5. Telas, APIs e fluxos

## 5.1 Inventário de telas SPA

| Tela / arquivo | Rota | Perfil | Situação e ações |
|---|---|---|---|
| Login — `LoginView.vue` | `/` | público | Implementada: carrega escolas, identifica por e-mail/CPF/RM, envia login, valida campos e redireciona. Recuperação de senha apenas exibe mensagem de indisponibilidade. |
| Notificações do aluno — `NotificacoesView.vue` | `/aluno` | ALUNO | Implementada: lista, filtros, expansão, leitura, “marcar todas”, anexos exibidos como metadados e envio de entrega. A rota é a página, embora o menu também aponte para `/aluno/notificacoes`, inexistente. |
| Criar notificação — `ProfessorView.vue` | `/professor` | PROFESSOR | Parcial: formulário de aviso/atividade, turmas/alunos, agenda, prioridade e anexos; exibe recentes. Depende do schema e a API não restringe autor. |
| Central de Controle — `CentralDeComando.vue` | `/centraldecomando` | PROFESSOR | Implementada: consulta e busca salas do professor. |
| Sala de Aula — `SalaDeAula.vue` | `/centraldecomando/salas/:idSala` | PROFESSOR | Implementada: dados da sala, alunos, filtros, busca e paginação de mensagens. |
| Visualizar tarefa — `VisualizarTarefa.vue` | `/centraldecomando/salas/:idSala/atividades/:idAtividade` | PROFESSOR | Implementada: totais e lista/filtro de entregas; abre detalhes. |
| Visualizar notificação — `VisualizarNotificacao.vue` | `/centraldecomando/salas/:idSala/notificacoes/:idNotificacao` | PROFESSOR | Implementada: leitura e lista de visualizadores. |
| Detalhes da entrega — `DetalhesEntrega.vue` | `/centraldecomando/salas/:idSala/atividades/:idAtividade/entregas/:idEntrega` | PROFESSOR | Implementada: observação, dados e visualização/download de arquivo. |

Layouts `AlunoLayout.vue` e `design.vue` fornecem navegação, usuário, logout e alternância de tema. Não há telas para coordenador, responsável ou admin na SPA.

## 5.2 API ativa (resumo)

| Método e rota | Controle | Finalidade |
|---|---|---|
| `POST /auth/login` | credenciais | Emite JWT. |
| `GET /escolas/` | nenhum | Retorna escola fixa. |
| `GET/POST /api/notificacoes*` | JWT; algumas rotas validam ID | Configuração, criação, lista, leitura e dashboard. |
| `POST /api/entrega/{mensagem}/{aluno}` | JWT + ID próprio | Envio de entrega. |
| `GET /api/usuario/{id}` | JWT + ID próprio | Resumo para layout. |
| `GET /api/professor/*` | JWT + `PROFESSOR` | Salas, mensagens, detalhes e arquivo de entrega. |
| `/admin` | sessão SQLAdmin + `ADMIN` | Administração limitada de usuário/matrícula. |

## 5.3 Fluxos reais

**Login:** usuário informa tipo, escola, identificador e senha → API localiza usuário → confirma tipo, matrícula ativa e Argon2 → JWT de 30 min → SPA salva token/tipo e navega para aluno ou professor.

**Publicação:** professor preenche formulário → SPA busca configurações e envia `FormData` → serviço valida campos/IDs, grava mensagem, vínculos de turma/aluno, entregas para atividade e anexos → commit → alunos destinatários podem consultar. A autoria não é derivada do token: o formulário envia `id_professor`, o que é uma lacuna de autorização.

**Aluno:** SPA lê o ID do JWT → consulta suas mensagens → ao abrir, confirma leitura → em atividade, envia observação/arquivos → serviço verifica bloqueio, prazo e exigência de arquivo → atualiza a entrega.

**Acompanhamento docente:** professor consulta somente salas presentes em `tblProfessorClasseMateria` → lista mensagens em sala → visualiza quem leu aviso ou entregas/arquivos de atividade.

---

# 6. Regras de negócio

| ID | Regra e onde é aplicada | Status |
|---|---|---|
| RN01 | Login requer identificador válido, tipo compatível, matrícula ativa na escola e senha correta (`AuthService`). | Implementado |
| RN02 | Após 10 falhas, IP é bloqueado em memória (`login_attempt_service`). Reinício do processo limpa o bloqueio. | Implementado com limitação |
| RN03 | JWT precisa conter `sub`, ser do tipo `access` e não estar expirado (`core/security`, dependencies). | Implementado |
| RN04 | Endpoints de professor exigem `tipoUser=PROFESSOR`; operações pessoais comparam ID da URL e token. | Parcial: criação/gerência global de notificações aceitam qualquer JWT. |
| RN05 | Título, descrição e ao menos um destino são obrigatórios; categoria/prioridade pertencem a conjuntos fechados. | Implementado |
| RN06 | Atividade exige prazo; agendamento exige data futura; aviso não utiliza prazo/atraso/exigência de arquivo. | Parcial, dependente da coluna ausente. |
| RN07 | IDs de turma, aluno, matéria e professor são validados contra tabelas permitidas antes de gravar. | Implementado |
| RN08 | Destinatários de turmas e diretos são unificados; atividade cria entrega para cada destinatário. | Implementado |
| RN09 | Entrega bloqueada é recusada; após prazo sem permissão de atraso é recusada; arquivo obrigatório deve existir. | Parcial |
| RN10 | Anexo de mensagem tem máximo de 10 MB. | Implementado; não há equivalente no upload de entrega. |
| RN11 | Professor só visualiza sala a que está associado; filtro de aluno exige que ele pertença à sala. | Implementado |

---

# 7. Funcionalidades, resultados e estado atual

## 7.1 Resultado alcançado

- Autenticação para alunos e professores por escola, com JWT e senha em Argon2.
- Layouts de aluno/professor, tema claro/escuro persistido e logout.
- Publicação modelada de avisos e atividades, seleção de destinatários e anexos.
- Consulta de mensagens pelo aluno, leitura, filtros e dashboard de contagens por API.
- Entrega de atividade com observação, arquivo, prazo e sinalização de atraso no código.
- Central do professor, listagem de salas, mensagens, leitura de avisos, entregas e acesso a arquivos.
- Painel administrativo autenticado para editar/consultar usuários e criar/editar matrículas.

## 7.2 Resultado esperado, ainda não comprovado

- Fluxo completo em banco inicializado do zero, após corrigir `arquivoObrigatorio`.
- Coordenação e responsável.
- Avaliação/correção e reabertura de atividades.
- Recuperação de senha, cadastro público, notificações em tempo real/e-mail e integrações externas.
- Evidência de validação com usuários ou benefícios mensurados.

## 7.3 Mapa de maturidade (estimativa técnica)

| Dimensão | Estimativa | Fundamentação |
|---|---:|---|
| Planejamento | 55% | Problema e perfis estão descritos, mas sem artefatos formais de requisitos ou escopo validado. |
| Requisitos | 50% | Fluxos principais existem; perfis essenciais da proposta faltam. |
| UX/UI | 65% | Interface consistente, feedbacks e responsividade pontual; falta avaliação de acessibilidade/usabilidade. |
| Frontend | 70% | Rotas e telas de aluno/professor compilam; há rota de menu inexistente e perfis ausentes. |
| Backend | 65% | Boa divisão em camadas e rotas principais; autorização incompleta e módulos legados. |
| Banco de dados | 60% | Modelo rico com FKs; ausência de migration e incompatibilidade crítica com código. |
| Autenticação | 70% | JWT, Argon2 e matrícula ativa; token no localStorage e bloqueio em memória limitam a robustez. |
| Funcionalidades | 60% | Comunicação e acompanhamento básicos existem; não inclui coordenador, responsável ou avaliação. |
| Testes | 10% | Build frontend executado com sucesso; não há suíte automatizada. |
| Segurança | 45% | Controles básicos existem, mas CORS aberto, permissões de notificação e uploads requerem correção. |
| Documentação | 65% | Esta documentação e `AGENTS.md` ajudam; README praticamente vazio e sem contrato de API/schema versionado. |

---

# 8. Segurança, UX e qualidade de código

## 8.1 Análise de segurança

**Pontos positivos:** senha é verificada por Argon2; segredo e conexão são lidos de `.env`; JWT expira; SQL textual usa parâmetros nomeados; endpoints pessoais conferem o ID; painel admin exige usuário `ADMIN`; tamanho de anexo de mensagem é limitado a 10 MB.

**Riscos e recomendações prioritárias:**

1. `allow_origins=["*"]` combinado com credenciais deve ser restringido aos domínios autorizados; definir política explícita de CORS.
2. `POST /api/notificacoes`, configurações e lista geral de criadas exigem apenas token. Um aluno autenticado pode, em tese, criar mensagem, consultar cadastros e informar outro professor. Exigir `role_required("PROFESSOR")`, ignorar `id_professor` do cliente e usar `sub` do token; restringir dados à autoria/sala.
3. `send_delivery` não limita tamanho, quantidade ou tipo de arquivos. Reaplicar limites antes de ler/gravar, preferencialmente com armazenamento externo protegido em vez de blob ilimitado.
4. JWT é guardado no `localStorage`, vulnerável a roubo caso ocorra XSS. Avaliar cookie `HttpOnly`, `Secure`, `SameSite`, CSP e sanitização; nenhuma política CSP foi encontrada.
5. O painel exporta dados pessoais e o modelo contém CPF/e-mail. Definir perfis administrativos, auditoria, minimização e política LGPD antes de uso real.
6. O bloqueio por IP está apenas na memória do processo, não possui janela temporal visível e não persiste/escala entre instâncias. Adotar rate limiting compartilhado e logs de auditoria.
7. O script/dump e arquivos `.env` precisam permanecer fora de repositórios públicos; não expor segredos ou dados de exemplo reais.

## 8.2 Experiência do usuário

A interface possui identidade visual consistente com Vuetify, navegação lateral por área, tema, feedback de carga/erro e filtros. O professor dispõe de trilha de navegação em detalhes; o aluno organiza mensagens por filtros e expansão. São limitações observáveis: `/aluno/notificacoes` consta no menu, mas não é rota registrada; anexos de mensagem são listados ao aluno, porém não há endpoint/tela de download; não existem testes responsivos, análise de contraste, textos alternativos abrangentes ou navegação por teclado validada.

## 8.3 Qualidade do código

Há separação adequada de handlers, serviços e repositórios; Axios é centralizado; TypeScript passou no `vue-tsc`; e o build Vite foi concluído nesta análise. Contudo, há duplicidade/legado em `app/routes` e `app/config`, apenas dois modelos ORM para schema maior, falta de migrations e de lint/formatter. Tratamento transacional é cuidadoso na criação de notificações, mas os commits de leitura/entrega não possuem tratamento explícito de falha. A presença de artefatos `__pycache__`, ambiente virtual e build no diretório de trabalho merece revisão de `.gitignore`.

---

# 9. Testes, metodologia e histórico

## 9.1 Testes

Não foram encontrados testes unitários, de integração, API, E2E, lint ou scripts de testes automatizados. Foi executado `npm run build` no frontend: **concluído com sucesso**, incluindo `vue-tsc --build` e `vite build`. A tentativa de compilação Python com o comando `python` não pôde ser executada porque esse executável não está disponível no ambiente analisado; isso não equivale a falha do backend.

| Funcionalidade | Cenário recomendado | Resultado esperado | Status atual |
|---|---|---|---|
| Login | credencial, tipo e matrícula válidos | JWT e redirecionamento correto | Sem teste automatizado |
| Login | 10 falhas por IP | bloqueio e mensagem apropriada | Sem teste automatizado |
| Autorização | aluno chama criação/listagem global de notificações | 403 | Falha esperada até correção |
| Atividade | banco inicializado pelo `init.sql` | criar/consultar atividade | Provável falha pela coluna ausente |
| Entrega | prazo encerrado sem atraso | 403 | Sem teste automatizado |
| Entrega | arquivo obrigatório/arquivo > limite | recusa correta | Limite de entrega não implementado |
| Professor | acesso a sala alheia | 404/403 | Sem teste automatizado |
| Frontend | build e checagem de tipos | compilação bem-sucedida | Executado com sucesso |

Estratégia sugerida: pytest/TestClient para serviços e rotas FastAPI com banco efêmero; testes de integração em MySQL com schema migrado; Vitest para composables/guardas; Playwright/Cypress para login, publicação e entrega; e testes manuais de responsividade/acessibilidade documentados em casos de teste.

## 9.2 Metodologia e histórico

Não há documentos suficientes para afirmar uma metodologia formal (Scrum, Kanban etc.). A continuidade pode adotar ciclos curtos: levantamento/validação do problema → requisitos priorizados → protótipo/modelagem → implementação por módulo → testes → validação com perfis → documentação.

O histórico Git permite registrar esta linha do tempo mínima: criação e organização/refatoração inicial em 04/08/2026; tema e logout em 10/08; painel administrativo em 11/08; Docker em 17/08; configurações de depuração em 18/08; pesquisa de turmas/ajustes visuais e funcionalidade de sala de aula em 01/09. Não foi possível confirmar decisões além das mensagens de commit.

---

# 10. Limitações, pendências e trabalhos futuros

## Prioridade alta

- Criar migration/alteração versionada para `tblMensagem.arquivoObrigatorio` e testar banco do zero.
- Restringir criação, configurações e gerenciamento de notificações a professor; derivar autor do JWT e validar vínculo professor–turma/matéria.
- Limitar e validar uploads de entrega; adicionar tratamento de erro/transação.
- Corrigir rota do menu de aluno ou registrar `/aluno/notificacoes`.
- Implementar testes de login, autorização, publicação e entrega.

## Prioridade média

- Implementar correção, nota, comentário e reabertura, aproveitando campos/tabela já existentes somente após validar requisitos.
- Criar rotas de download seguro de anexos de mensagens e política de armazenamento de arquivos.
- Substituir endpoint fixo de escolas por consulta ao banco, com autorização adequada.
- Restringir CORS, revisar tokens e proteção de dados pessoais.
- Remover/consolidar módulos legados e documentar contrato OpenAPI, setup e banco.

## Prioridade baixa

- Implementar coordenação e responsáveis após modelagem de papéis e relacionamentos.
- Auditoria, observabilidade, logs estruturados, paginação ampla e estratégia de escala.
- Avaliação de acessibilidade, pesquisa com usuários, notificações em tempo real e integrações aprovadas.

---

# 11. Impacto esperado e conclusão atual

Espera-se que a centralização reduza a necessidade de procurar avisos e atividades em múltiplos canais. Para alunos, o benefício esperado é organização de demandas e registro de entrega; para professores, publicação e acompanhamento por turma; para a coordenação e responsáveis, um futuro ponto de consulta, ainda sem implementação. Esses benefícios são hipóteses de impacto e não resultados validados por pesquisa com usuários.

No estágio atual, o SIGA SESI demonstra uma solução web tecnicamente estruturada para os fluxos iniciais de aluno e professor. A combinação Vue/FastAPI/MySQL, autenticação e modelo relacional fornece uma base coerente. A conclusão não é de TCC finalizado: antes de qualquer validação institucional, o projeto precisa alinhar o banco ao código, fechar lacunas de autorização, testar os fluxos e completar os perfis/regras que fazem parte do escopo proposto.

## Tabela geral do projeto

| Item | Situação | Observação |
|---|---|---|
| Problema definido | Parcial | Definido genericamente; sem pesquisa/medida documental. |
| Objetivo definido | Implementado | Consolidado nesta documentação com base nos arquivos. |
| Requisitos | Parcial | Inferidos do código; falta especificação/versionamento formal. |
| Frontend | Parcial | Aluno/professor compilam; outros perfis ausentes. |
| Backend | Parcial | API ativa com lacunas de autorização/schema. |
| Banco de dados | Parcial | Modelo rico; incompatibilidade `arquivoObrigatorio`. |
| Login | Implementado | JWT, Argon2 e matrícula ativa. |
| Aluno | Parcial | Consulta/leitura/entrega existentes. |
| Professor | Parcial | Criação e acompanhamento existentes; segurança a corrigir. |
| Coordenador | Não implementado | Sem perfil/rotas/telas. |
| Responsável | Não implementado | Sem perfil/entidade/rotas/telas. |
| Atividades | Parcial | Fluxo no código, dependente do schema. |
| Entregas | Parcial | Envio/consulta existem; correção e limites faltam. |
| Notificações | Parcial | Implementadas; permissões insuficientes. |
| Testes | Não implementado | Apenas build manual verificado. |
| Segurança | Parcial | Controles básicos e riscos relevantes. |
| Documentação | Parcial | Documento presente; README/API/migrations precisam evoluir. |

---

# 12. Estrutura sugerida para o TCC

1. **Introdução:** contextualização, problema, justificativa, objetivos, metodologia e estrutura.
2. **Fundamentação teórica:** sistemas de informação educacionais, comunicação escolar, engenharia de requisitos, arquitetura web, bancos relacionais, UX/acessibilidade, segurança/LGPD e tecnologias empregadas. Pesquisar fontes acadêmicas e oficiais; não inserir referências não verificadas.
3. **Análise do problema:** público, evidências do problema, necessidades, personas (se validadas) e requisitos.
4. **Desenvolvimento da solução:** arquitetura, modelagem de dados, protótipos, regras e decisões técnicas.
5. **Implementação:** frontend, backend, API, autenticação, banco, Docker e funcionalidades comprovadas.
6. **Testes e validação:** plano, casos, resultados, defeitos e avaliação com usuários autorizados.
7. **Resultados e discussão:** comparação entre problema, requisitos e solução; limites das evidências.
8. **Conclusão:** contribuições, limitações e trabalhos futuros.

---

# 13. Roteiro de apresentação oral

1. **Problema:** identificamos necessidade de concentrar comunicação e atividades escolares, hoje potencialmente dispersas.
2. **Proposta:** plataforma web SIGA SESI para avisos, atividades e entregas.
3. **Público:** aluno e professor já possuem fluxos; coordenação e responsáveis são escopo futuro.
4. **Solução:** professor publica, aluno consulta/confirma/envia, professor acompanha por sala.
5. **Tecnologias:** Vue 3, Vuetify, FastAPI, MySQL, JWT, Argon2 e Docker.
6. **Estado atual:** login, notificações, entregas e acompanhamento docente implementados parcialmente/ativamente conforme demonstrado.
7. **Próximos passos:** alinhar schema, permissões, testes, correção de atividades e demais perfis.
8. **Objetivo final:** disponibilizar um ambiente confiável e centralizado para os fluxos escolares definidos e validados.

---

# 14. Possíveis perguntas da banca

| Pergunta | Resposta sugerida baseada nos arquivos |
|---|---|
| 1. Qual problema o sistema resolve? | A proposta busca centralizar comunicação e acompanhamento de atividades; não afirmamos métricas sem pesquisa de campo. |
| 2. Quem já pode usar? | Alunos e professores na SPA; administradores no SQLAdmin. |
| 3. Coordenador e responsável já existem? | Não. São perfis da proposta sem implementação no código/modelo atual. |
| 4. Como ocorre o login? | Por identificador, senha, tipo e escola, validando matrícula ativa e emitindo JWT. |
| 5. Como a senha é protegida? | A verificação usa Passlib configurado com Argon2; não há senha em texto claro no modelo de fluxo. |
| 6. Por que Vue e FastAPI? | O repositório adota SPA tipada e API Python de rotas rápidas; a escolha é evidenciada pela implementação. |
| 7. Como o professor alcança os alunos? | Por turma e/ou destinatário direto, criando registros em `tblMensagemAluno`. |
| 8. Como atividades diferem de avisos? | `categoria` diferencia AVISO/ATIVIDADE; atividade cria entrega, usa prazo e regra de atraso. |
| 9. Como o aluno entrega? | Envia observação e arquivos via formulário multipart; o serviço atualiza a entrega. |
| 10. O professor pode corrigir? | O banco tem campos de nota/comentário/corrigida, mas não há endpoint ou UI: é pendência. |
| 11. Há controle de acesso? | Há JWT, checagem de papel em rotas docentes e comparação de ID em rotas pessoais; criação de notificação ainda requer correção. |
| 12. O que falta no banco? | A coluna `arquivoObrigatorio` usada pela aplicação não está no script inicial; faltam migrations. |
| 13. Como arquivos são armazenados? | Em `longblob` nas tabelas de anexo/arquivo de entrega. |
| 14. Há limite de upload? | Mensagem limita cada anexo a 10 MB; entrega ainda não possui essa proteção, que deve ser implementada. |
| 15. Há testes? | Não há suíte automatizada; nesta análise, o build e type-check do frontend passaram. |
| 16. O sistema é responsivo? | Usa Vuetify e media queries pontuais; ainda precisa de validação formal em dispositivos. |
| 17. Como a privacidade é tratada? | Há hash de senha e variáveis de ambiente; por conter CPF/e-mail, o projeto precisa aprofundar LGPD, CORS e auditoria. |
| 18. O sistema escala? | Não há evidência de estratégia de escala; é trabalho futuro. |
| 19. Qual é o diferencial atual? | Conecta publicação, leitura, entrega e consulta docente por sala no mesmo modelo de mensagens. |
| 20. Qual é a principal limitação? | Incompatibilidade schema–código e lacunas de autorização/testes antes de uso real. |
| 21. Como validarão o impacto? | Com plano de testes e validação orientada a alunos/professores, registrando resultados sem antecipá-los. |
| 22. Por que há painel admin? | Para consultar/editar usuários e matrículas, restrito ao papel ADMIN; não substitui coordenação. |

## Anexo: comandos de verificação

```bash
# Frontend
cd PROJETO-SIGA-SESI-FRONT-END/front-end-vue
npm ci
npm run build

# Backend (em ambiente com Python disponível)
cd PROJETO-SIGA-SESI-BACK-END
python -m pip install -r requirements.txt
uvicorn main:app --reload

# Ambiente integrado
docker compose up --build
```
