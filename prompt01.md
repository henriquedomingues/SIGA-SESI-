# Implementação: visualização de tarefas e entregas

## 1. O que precisa ser feito

- Fazer o botão **Visualizar tarefa** abrir a tela de acompanhamento da atividade.
- Exibir os dados da atividade, totais de entregas e a lista de alunos da turma destinatária.
- Fazer o botão **Visualizar** de cada aluno abrir os detalhes da entrega, com ações para abrir e baixar o anexo.
- Integrar frontend, API FastAPI e o banco sem criar estruturas duplicadas.
- Criar o acompanhamento de notificações com vistos/não vistos e uma lista apenas de alunos que visualizaram.

## 2. O que foi encontrado no frontend

- Frontend em Vue 3 + TypeScript + Vuetify, com rotas protegidas por perfil.
- `viewsProfessores/design.vue` é o layout reutilizável do professor e `CentralDeComando.vue` é a tela de origem.
- A API é centralizada em `src/services/api.ts`.
- `SalaDeAula.vue` já lista as publicações da turma; o botão de atividade agora é o ponto de entrada para o novo fluxo.
- O layout compartilhado do professor é `viewsProfessores/design.vue`; as novas telas o reutilizam, inclusive para tema, navegação e contexto da sala.

## 3. O que foi encontrado no banco

- O schema já possui as estruturas necessárias: `tblmensagem` (atividade), `tblmensagemclasse`/`tblmensagemaluno` (destinatários), `tblentregaatividade` (entrega) e `tblarquivoentrega` (anexo da entrega).
- Há relacionamentos com aluno, classe, matéria e professor. A coluna `arquivoObrigatorio` foi confirmada no banco já instalado.

## 4. Plano de implementação

1. [x] Mapear telas, rotas e APIs existentes relacionadas a atividades e entregas.
2. [x] Criar endpoints protegidos para resumo/lista de entregas, detalhe da entrega e conteúdo do arquivo.
3. [x] Registrar rotas de frontend e conectar a navegação da sala.
4. [x] Criar as duas telas reutilizando o layout e os estilos existentes.
5. [x] Executar verificações estáticas, validar o banco e testar o fluxo integrado de leitura.

## 5. O que já foi concluído

- [x] Leitura dos dois arquivos `AGENTS.md`.
- [x] Inspeção inicial do `database/init.sql` e identificação das tabelas de atividade e entrega.
- [x] Criação deste arquivo de acompanhamento.
- [x] Análise do fluxo existente de criação de atividades, envio do aluno, salas e layout do professor.
- [x] Inclusão da opção **Exigir arquivo na entrega** no formulário de criação de atividade.
- [x] Criação automática de registros em `tblEntregaAtividade` para todos os destinatários ao publicar uma atividade nova.
- [x] Validação no envio do aluno quando um arquivo for obrigatório.
- [x] Implementação dos endpoints protegidos de professor para: resumo/lista de entregas, detalhe da entrega e acesso ao arquivo enviado.
- [x] Implementação de `VisualizarTarefa.vue` com resumo, totais, filtros e tabela de alunos.
- [x] Implementação de `DetalhesEntrega.vue` com placeholder de foto, dados da entrega, mensagem e ações de visualizar/baixar arquivo.
- [x] Registro das rotas e ligação do botão **Visualizar tarefa** na tela da sala.
- [x] Verificação: `npm run type-check` e `npm run build` concluídos sem erros; compilação sintática dos módulos Python concluída sem erros; `git diff --check` concluído sem problemas de whitespace.
- [x] Confirmação no MySQL: a coluna `tblMensagem.arquivoObrigatorio` existe.
- [x] Confirmação no MySQL: não há entregas pendentes para o backfill das atividades antigas.
- [x] Teste integrado de leitura: resumo de atividade real validado pela camada de serviço.
- [x] Teste integrado de leitura: detalhes e metadados de arquivo de entrega real validados pela camada de serviço.
- [x] Confirmação de registro das três novas rotas na aplicação FastAPI.
- [x] Navegação hierárquica adicionada ao layout do professor: abaixo de **Central de Controle**, as telas exibem os níveis clicáveis de sala, tarefa e entrega.
- [x] Setas de voltar e avançar adicionadas no topo das subpáginas; elas usam o histórico de navegação do navegador.
- [x] Setas reposicionadas à esquerda do título da página (por exemplo, antes de “Sala 3B” e “Tarefa 2”).
- [x] Detalhe da entrega ajustado para receber o nome da sala e manter a hierarquia completa no menu.
- [x] Verificação após o ajuste de navegação: `npm run build`, compilação sintática Python e `git diff --check` concluídos sem erros.
- [x] Criada a tela `VisualizarNotificacao.vue`, seguindo o design da visualização de tarefa e adaptada para acompanhamentos de leitura.
- [x] Criado o endpoint protegido de professor para o resumo da notificação e a lista de alunos que visualizaram.
- [x] O botão de avisos na sala passou a abrir a nova tela, substituindo o diálogo anterior.
- [x] A tela mostra vistos/não vistos, a mensagem da notificação e apenas a tabela de alunos que visualizaram; não há botões de entrega ou arquivo.
- [x] Incluído alerta quando a confirmação de leitura não foi solicitada.
- [x] Validação final da notificação: `npm run build`, compilação Python, registro da rota e consulta integrada da notificação #6 concluídos sem erros.

## 6. O que ainda falta

- [ ] Opcional: registrar uma migração formal quando o projeto adotar ferramenta de migrations (o projeto atualmente não possui uma).

## 7. SQL que precisa ser executado manualmente

Nenhum SQL adicional é necessário no banco atual: a coluna `arquivoObrigatorio` foi confirmada e não há entregas antigas pendentes. Os scripts abaixo ficam versionados como referência para outros ambientes.

SQL de `arquivoObrigatorio`:

```sql
ALTER TABLE tblMensagem
    ADD COLUMN arquivoObrigatorio TINYINT(1) NOT NULL DEFAULT 0
    AFTER permitirAtraso;
```

O `database/init.sql` não foi regravado porque o dump contém anexos binários e a ferramenta de patch não pode manipulá-lo com segurança. Para instalações novas, inclua a mesma coluna na definição de `tblMensagem`; para bancos existentes, execute o SQL acima.

O script `database/manual/20260912_backfill_entregas_atividades.sql` cria entregas pendentes de atividades antigas de forma idempotente. No banco validado, ele não é necessário porque a consulta encontrou zero pendências.
