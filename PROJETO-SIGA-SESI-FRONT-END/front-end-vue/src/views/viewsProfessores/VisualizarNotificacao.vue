<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ProfessorDesign from './design.vue'
import api from '@/services/api'
import StudentAvatar from '@/components/StudentAvatar.vue'

type Visualizador = { alunoId: number; alunoNome: string; dataLeitura: string | null }
type Notificacao = {
  id: number
  titulo: string
  descricao: string
  data: string
  materia: string | null
  turma: string
  anoLetivo: number
  solicitarConfirmacaoLeitura: boolean
  vistos: number
  naoVistos: number
  visualizadores: Visualizador[]
}

const route = useRoute()
const router = useRouter()
const classId = Number(route.params.idSala)
const notificationId = Number(route.params.idNotificacao)
const notificacao = ref<Notificacao | null>(null)
const loading = ref(true)
const errorMessage = ref('')
const busca = ref('')

const visualizadoresFiltrados = computed(() => {
  const termo = busca.value.trim().toLocaleLowerCase('pt-BR')
  return (notificacao.value?.visualizadores || []).filter(item =>
    !termo || item.alunoNome.toLocaleLowerCase('pt-BR').includes(termo),
  )
})

const navigationTrail = computed(() => notificacao.value ? [
  { title: `Sala ${notificacao.value.turma}`, to: `/centraldecomando/salas/${classId}` },
  { title: notificacao.value.titulo, to: route.fullPath, current: true },
] : [])

function formatDate(value: string | null) {
  if (!value) return '—'
  return new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short' })
    .format(new Date(value.replace(' ', 'T')))
}

async function carregarNotificacao() {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await api.get<Notificacao>(`/api/professor/salas/${classId}/notificacoes/${notificationId}`)
    notificacao.value = response.data
  } catch (error: any) {
    errorMessage.value = error.response?.data?.detail || 'Não foi possível carregar a notificação.'
  } finally {
    loading.value = false
  }
}

onMounted(carregarNotificacao)
</script>

<template>
  <ProfessorDesign
    :title="notificacao ? notificacao.titulo : 'Visualizar notificação'"
    eyebrow="ACOMPANHAMENTO DE NOTIFICAÇÃO"
    :description="notificacao ? `ID da notificação #${notificacao.id} · ${notificacao.materia || 'Matéria não informada'}` : 'Carregando informações da notificação.'"
    active="central"
    :navigation-trail="navigationTrail"
  >
    <template #hero-action>
      <div v-if="notificacao" class="hero-stat">
        <v-icon icon="mdi-eye-outline" size="22" />
        <strong>{{ notificacao.vistos }}</strong>
        <span>vistos</span>
      </div>
    </template>

    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-5">
      {{ errorMessage }}
      <template #append><v-btn variant="text" color="error" @click="carregarNotificacao">Tentar novamente</v-btn></template>
    </v-alert>

    <div v-if="loading" class="state-card"><v-progress-circular indeterminate color="#c7192d" /><span>Carregando notificação...</span></div>

    <template v-else-if="notificacao && !errorMessage">
      <v-alert v-if="!notificacao.solicitarConfirmacaoLeitura" type="warning" variant="tonal" class="mb-5 confirmation-alert">
        Esta notificação não solicita confirmação de leitura. Os indicadores abaixo mostram apenas as visualizações que foram registradas pelo sistema.
      </v-alert>

      <section class="notification-panel">
        <div class="notification-info">
          <div><span>TIPO DE PUBLICAÇÃO</span><strong>Notificação</strong></div>
          <div><span>TURMA</span><strong>{{ notificacao.turma }} · {{ notificacao.anoLetivo }}</strong></div>
          <div><span>PUBLICADA EM</span><strong>{{ formatDate(notificacao.data) }}</strong></div>
          <div><span>CONFIRMAÇÃO DE LEITURA</span><strong>{{ notificacao.solicitarConfirmacaoLeitura ? 'Solicitada' : 'Não solicitada' }}</strong></div>
        </div>
        <div class="view-summary">
          <div class="summary-item success"><span>Viram</span><strong>{{ notificacao.vistos }}</strong></div>
          <div class="summary-item error"><span>Não viram</span><strong>{{ notificacao.naoVistos }}</strong></div>
        </div>
      </section>

      <section class="content-panel">
        <p class="section-kicker">MENSAGEM DA NOTIFICAÇÃO</p>
        <p class="notification-message">{{ notificacao.descricao }}</p>
      </section>

      <section class="table-panel">
        <div class="panel-heading">
          <div><p class="section-kicker">ALUNOS QUE VISUALIZARAM</p><h2>Registros de visualização</h2></div>
          <v-btn variant="text" prepend-icon="mdi-arrow-left" @click="router.push({ name: 'sala-de-aula', params: { idSala: classId } })">Voltar à sala</v-btn>
        </div>
        <v-text-field v-model="busca" label="Pesquisar por nome" prepend-inner-icon="mdi-magnify" variant="outlined" density="compact" hide-details clearable class="search-field" />
        <div class="table-scroll">
          <v-table density="comfortable">
            <thead><tr><th>Nome do aluno</th><th>Situação</th><th>Data de visualização</th></tr></thead>
            <tbody>
              <tr v-for="visualizador in visualizadoresFiltrados" :key="visualizador.alunoId">
                <td class="student-name"><div class="student-name-content"><StudentAvatar :student-id="visualizador.alunoId" :name="visualizador.alunoNome" /> <span>{{ visualizador.alunoNome }}</span></div></td>
                <td><v-chip size="x-small" color="success" variant="tonal">Visualizou</v-chip></td>
                <td>{{ formatDate(visualizador.dataLeitura) }}</td>
              </tr>
              <tr v-if="!visualizadoresFiltrados.length"><td colspan="3" class="empty-row">Nenhuma visualização registrada.</td></tr>
            </tbody>
          </v-table>
        </div>
      </section>
    </template>
  </ProfessorDesign>
</template>

<style scoped>
.student-name-content { display: flex; align-items: center; gap: 10px; padding: 6px 0; }
.notification-panel, .content-panel, .table-panel { max-width: 1440px; margin: 0 auto 18px; padding: 20px; background: #fff; border: 1px solid #e4dfda; box-shadow: 0 18px 50px rgba(42,31,28,.04); }.notification-panel, .notification-info, .view-summary, .panel-heading { display: flex; align-items: center; justify-content: space-between; gap: 16px; }.notification-info { flex: 1; align-items: stretch; justify-content: flex-start; flex-wrap: wrap; }.notification-info div { min-width: 155px; display: grid; gap: 5px; }.notification-info span, .section-kicker { color: #c7192d; font-size: 10px; font-weight: 800; letter-spacing: .12em; }.notification-info strong { color: #403a36; font-size: 14px; }.view-summary { flex-shrink: 0; }.summary-item { min-width: 112px; padding: 12px 15px; display: grid; gap: 3px; border-left: 3px solid; background: #f7f5f2; }.summary-item span { color: #67615c; font-size: 12px; }.summary-item strong { font: 500 28px/1 Georgia, 'Times New Roman', serif; }.summary-item.success { border-color: #4d856b; }.summary-item.success strong { color: #347457; }.summary-item.error { border-color: #c7192d; }.summary-item.error strong { color: #c7192d; }.notification-message { max-width: 860px; margin: 0; color: #514c48; white-space: pre-wrap; line-height: 1.6; }.panel-heading { align-items: flex-start; margin-bottom: 18px; }.section-kicker { margin: 0 0 6px; }h2 { margin: 0; font: 500 23px Georgia, 'Times New Roman', serif; }.search-field { max-width: 360px; margin-bottom: 16px; }.table-scroll { overflow-x: auto; border: 1px solid #e4dfda; }th { color: #67615c; font-size: 11px; font-weight: 800; }td { font-size: 13px; }.student-name { min-width: 180px; font-weight: 700; }.empty-row { padding: 30px; text-align: center; color: #67615c; }.state-card { min-height: 180px; display: flex; align-items: center; justify-content: center; gap: 14px; color: #67615c; background: #f7f5f2; border: 1px dashed #cfc7c1; }
:global(.theme-dark) .notification-panel, :global(.theme-dark) .content-panel, :global(.theme-dark) .table-panel { background: #1d1d20; border-color: #333336; box-shadow: none; }:global(.theme-dark) .summary-item { background: #252528; }:global(.theme-dark) h2, :global(.theme-dark) .notification-info strong, :global(.theme-dark) .student-name { color: #f5f2ef; }:global(.theme-dark) .notification-message, :global(.theme-dark) th, :global(.theme-dark) td, :global(.theme-dark) .summary-item span { color: #bbb5b1; }
@media (max-width: 900px) { .notification-panel, .panel-heading { align-items: stretch; flex-direction: column; }.view-summary { align-self: stretch; }.summary-item { flex: 1; } } @media (max-width: 700px) { .notification-panel, .content-panel, .table-panel { padding: 16px; }.search-field { max-width: none; } }
</style>
