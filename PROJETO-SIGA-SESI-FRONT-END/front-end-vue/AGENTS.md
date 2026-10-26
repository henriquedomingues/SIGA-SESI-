# Stack

- Vue 3.5 com Composition API, Single-File Components e TypeScript 5.9.
- Vite 7; Node `^20.19.0 || >=22.12.0`; npm com `package-lock.json`.
- Vue Router 4 (HTML5 history) e Pinia 3.
- Vuetify 4, Sass e Material Design Icons (`@mdi/font`) para UI/estilos.
- Axios para API e `jwt-decode` para ler JWTs.

# Comandos Críticos

- Instalar dependências determinísticas: `npm ci`
- Desenvolvimento: `npm run dev` (porta 5173; servidor exposto em `0.0.0.0`)
- Checagem de tipos: `npm run type-check`
- Build de produção (inclui checagem de tipos): `npm run build`
- Build sem type-check: `npm run build-only`
- Pré-visualizar build: `npm run preview`
- Docker build: `docker build -t siga-sesi-frontend .`
- Testes, lint e format: não há scripts ou configuração ativos.

# Estrutura Importante

- `src/main.ts` → registra Vuetify, Pinia e router; ponto de montagem da SPA.
- `src/App.vue` → shell mínimo (`v-app` e `RouterView`).
- `src/router/index.ts` → rotas e guardas de autenticação/perfil.
- `src/services/api.ts` → única instância Axios; base URL via `VITE_API_BASE_URL` (fallback `http://localhost:8000`) e Bearer token.
- `src/views/` → telas de login e criação de notificações do professor.
- `src/views/viewsAlunos/` → layout reutilizável e tela de notificações do aluno.
- `src/views/viewsProfessores/design.vue` → layout reutilizável das telas de professor; `CentralDeComando.vue` é um painel estático inicial.
- `src/composables/` → tema persistido e leitura do usuário autenticado.
- `src/plugins/vuetify.ts` → configuração global do Vuetify.
- `src/stores/counter.ts` → store Pinia de exemplo, sem uso no fluxo atual.
- `vite.config.ts` e `tsconfig*.json` → alias `@` para `src`, plugins e regras TypeScript.

# Regras de Desenvolvimento

- Escreva telas em `<script setup lang="ts">`, usando `ref`/`computed`/composables; os tipos de payload e estado ficam próximos da view que os usa.
- Use componentes Vuetify para interação/layout e CSS local em `<style scoped>` para a aparência específica. Os layouts de aluno/professor intencionalmente têm estilos não scoped compartilhados dentro do próprio componente.
- Reutilize `AlunoLayout.vue` ou `viewsProfessores/design.vue` ao criar telas de cada área, passando props e slots existentes, em vez de duplicar navegação, tema e logout.
- Toda comunicação HTTP deve usar `@/services/api`; não crie novas instâncias Axios e não repita manualmente o header `Authorization`.
- Mantenha o contrato com o backend: login em JSON; criação de notificação e envio de atividade em `FormData`; listas de IDs de notificações são JSON serializado nos campos `classes`/`alunos`.
- Faça validação local explícita antes de enviar formulários e exiba mensagens no estado da tela. O backend continua sendo a fonte final de validação; exponha `response.data.detail` quando disponível.
- O login grava somente `token` e `tipoUser` no `localStorage`. O JWT tem `sub` (ID) e `tipoUser`; use `useAuthenticatedUser` para buscar nome/turma em `/api/usuario/:id`.
- Rotas privadas declaram `meta.requiresAuth` e `meta.role` (`ALUNO` ou `PROFESSOR`). Ao adicionar uma rota protegida, registre-a no router com esses metadados e mantenha o destino coerente com o perfil.
- Logout e JWT inválido/expirado removem ambas as chaves (`token`, `tipoUser`) e redirecionam para `/`.
- O tema usa a chave `siga-theme` e o atributo `data-theme`; reutilize `useAppTheme` em vez de criar estado de tema por tela.

# O Que Evitar

- Não suponha que Pinia seja o estado do produto: o único store existente é o contador gerado pelo template e não é consumido.
- Não navegue para `/aluno/notificacoes` sem criar a rota: o menu de `AlunoLayout` a referencia, mas a rota ativa do aluno é somente `/aluno`.
- Não altere nomes/payloads da API ou a base URL padrão sem alinhar com o backend; a API já acrescenta o token automaticamente.
- Não confie apenas no `tipoUser` do `localStorage` para uma nova autorização: preserve o guarda que também decodifica e verifica a expiração do JWT. A permissão no frontend não substitui a validação do backend.
- Não envie `Content-Type` manualmente ao usar `FormData`; deixe o Axios/browser definir o boundary.
- Não introduza framework de estado, formulário, testes, lint ou formatador apenas por convenção: não há configuração atual para eles.
- Não edite `package-lock.json` manualmente; atualize-o por npm quando dependências forem deliberadamente alteradas.

# Referências Sob Demanda

- Inicialização e UI global: `src/main.ts`, `src/App.vue`, `src/plugins/vuetify.ts`
- Rotas, guarda e perfis: `src/router/index.ts`
- API, token e usuário atual: `src/services/api.ts`, `src/composables/useAuthenticatedUser.ts`
- Login e validações locais: `src/views/LoginView.vue`
- Fluxo do professor e formulário multipart: `src/views/ProfessorView.vue`
- Fluxo do aluno, filtros e entrega: `src/views/viewsAlunos/NotificacoesView.vue`
- Layouts, tema e logout: `src/views/viewsAlunos/AlunoLayout.vue`, `src/views/viewsProfessores/design.vue`, `src/composables/useAppTheme.ts`
- Configuração, scripts e container: `package.json`, `vite.config.ts`, `Dockerfile`
