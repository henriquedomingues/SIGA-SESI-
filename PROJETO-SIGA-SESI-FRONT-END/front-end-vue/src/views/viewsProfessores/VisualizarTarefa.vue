<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ProfessorDesign from './design.vue'
import api from '@/services/api'
import StudentAvatar from '@/components/StudentAvatar.vue'

type Entrega = {
  alunoId: number
  alunoNome: string
  idEntrega: number | null
  entregue: boolean
  atrasada: boolean
  mensagem: string | null
  dataEntrega: string | null
  arquivos: string[]
}
type Atividade = {
  id: number
  titulo: string
  materia: string | null
  turma: string
  anoLetivo: number
  prazo: string | null
  arquivoObrigatorio: boolean
  entregues: number
  naoEntregues: number
  entregas: Entrega[]
}

const route = useRoute()
const router = useRouter()
const classId = Number(route.params.idSala)
const activityId = Number(route.params.idAtividade)
const atividade = ref<Atividade | null>(null)
const loading = ref(true)
const errorMessage = ref('')
const busca = ref('')
const filtroEntrega = ref<'TODOS' | 'ENTREGUES' | 'NAO_ENTREGUES'>('TODOS')

const entregasFiltradas = computed(() => {
  const term = busca.value.trim().toLocaleLowerCase('pt-BR')
  return (atividade.value?.entregas || []).filter(entrega => {
    const matchName = !term || entrega.alunoNome.toLocaleLowerCase('pt-BR').includes(term)
    const matchStatus = filtroEntrega.value === 'TODOS'
      || (filtroEntrega.value === 'ENTREGUES' && entrega.entregue)
      || (filtroEntrega.value === 'NAO_ENTREGUES' && !entrega.entregue)
    return matchName && matchStatus
  })
})

const navigationTrail = computed(() => atividade.value ? [
  {
    title: `Sala ${atividade.value.turma}`,
    to: `/centraldecomando/salas/${classId}`,
  },
  {
    title: atividade.value.titulo,
    to: route.fullPath,
    current: true,
  },
] : [])

function formatDate(value: string | null) {
  if (!value) return '—'
  return new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short' })
    .format(new Date(value.replace(' ', 'T')))
}

function statusLabel(entrega: Entrega) {
  if (!entrega.entregue) return 'Não entregue'
  return entrega.atrasada ? 'Entregue com atraso' : 'Entregue'
}

function statusColor(entrega: Entrega) {
  if (!entrega.entregue) return 'error'
  return entrega.atrasada ? 'warning' : 'success'
}

async function carregarAtividade() {
  loading.value = true
  errorMessage.value = ''
  try {
    const response = await api.get<Atividade>(`/api/professor/salas/${classId}/atividades/${activityId}`)
    atividade.value = response.data
  } catch (error: any) {
    errorMessage.value = error.response?.data?.detail || 'Não foi possível carregar a atividade.'
  } finally {
    loading.value = false
  }
}

function visualizarEntrega(entrega: Entrega) {
  if (!entrega.idEntrega) return
  router.push({
    name: 'detalhes-entrega',
    params: { idSala: classId, idAtividade: activityId, idEntrega: entrega.idEntrega },
  })
}

onMounted(carregarAtividade)
</script>

<template>
  <ProfessorDesign
    :title="atividade ? atividade.titulo : 'Visualizar tarefa'"
    eyebrow="ACOMPANHAMENTO DE ATIVIDADE"
    :description="atividade ? `ID da tarefa #${atividade.id} · ${atividade.materia || 'Matéria não informada'}` : 'Carregando informações da tarefa.'"
    active="central"
    :navigation-trail="navigationTrail"
  >
    <template #hero-action>
      <div v-if="atividade" class="hero-stat">
        <v-icon icon="mdi-clipboard-check-outline" size="22" />
        <strong>{{ atividade.entregues }}</strong>
        <span>entregas</span>
      </div>
    </template>

    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-5">
      {{ errorMessage }}
      <template #append><v-btn variant="text" color="error" @click="carregarAtividade">Tentar novamente</v-btn></template>
    </v-alert>

    <div v-if="loading" class="state-card"><v-progress-circular indeterminate color="#c7192d" /><span>Carregando atividade...</span></div>

    <template v-else-if="atividade && !errorMessage">
      <section class="activity-panel">
        <div class="activity-info">
          <div><span>TIPO DE ATIVIDADE</span><strong>Atividade</strong></div>
          <div><span>TURMA</span><strong>{{ atividade.turma }} · {{ atividade.anoLetivo }}</strong></div>
          <div><span>PRAZO</span><strong>{{ formatDate(atividade.prazo) }}</strong></div>
          <div><span>ARQUIVO</span><strong>{{ atividade.arquivoObrigatorio ? 'Obrigatório' : 'Opcional' }}</strong></div>
        </div>
        <div class="delivery-summary">
          <div class="summary-item success"><span>Entregaram</span><strong>{{ atividade.entregues }}</strong></div>
          <div class="summary-item error"><span>Não entregaram</span><strong>{{ atividade.naoEntregues }}</strong></div>
        </div>
      </section>

      <section class="table-panel">
        <div class="panel-heading">
          <div><p class="section-kicker">ENTREGAS DA TURMA</p><h2>Alunos e situação da atividade</h2></div>
          <v-btn variant="text" prepend-icon="mdi-arrow-left" @click="router.push({ name: 'sala-de-aula', params: { idSala: classId } })">Voltar à sala</v-btn>
        </div>
        <div class="filters">
          <v-text-field v-model="busca" label="Pesquisar por nome" prepend-inner-icon="mdi-magnify" variant="outlined" density="compact" hide-details clearable />
          <v-select v-model="filtroEntrega" :items="[{ title: 'Todas as situações', value: 'TODOS' }, { title: 'Entregues', value: 'ENTREGUES' }, { title: 'Não entregues', value: 'NAO_ENTREGUES' }]" label="Situação" variant="outlined" density="compact" hide-details />
        </div>
        <div class="table-scroll">
          <v-table density="comfortable">
            <thead><tr><th>Nome do aluno</th><th>Situação</th><th>Enviou?</th><th>Mensagem enviada</th><th>Arquivo enviado</th><th>Arquivo obrigatório?</th><th>Data de entrega</th><th>Ação</th></tr></thead>
            <tbody>
              <tr v-for="entrega in entregasFiltradas" :key="entrega.alunoId">
                <td class="student-name"><div class="student-name-content"><StudentAvatar :student-id="entrega.alunoId" :name="entrega.alunoNome" /> <span>{{ entrega.alunoNome }}</span></div></td>
                <td><v-chip size="x-small" :color="statusColor(entrega)" variant="tonal">{{ statusLabel(entrega) }}</v-chip></td>
                <td>{{ entrega.entregue ? 'Sim' : 'Não' }}</td>
                <td class="message-cell">{{ entrega.mensagem || '—' }}</td>
                <td>{{ entrega.arquivos.length ? entrega.arquivos.join(', ') : '—' }}</td>
                <td>{{ atividade.arquivoObrigatorio ? 'Sim' : 'Não' }}</td>
                <td>{{ formatDate(entrega.dataEntrega) }}</td>
                <td><v-btn size="small" color="#c7192d" variant="flat" :disabled="!entrega.idEntrega" @click="visualizarEntrega(entrega)">Visualizar</v-btn></td>
              </tr>
              <tr v-if="!entregasFiltradas.length"><td colspan="8" class="empty-row">Nenhum aluno encontrado.</td></tr>
            </tbody>
          </v-table>
        </div>
      </section>
    </template>
  </ProfessorDesign>
</template>

<style scoped>
.student-name-content { display: flex; align-items: center; gap: 10px; padding: 6px 0; }
.activity-panel, .table-panel { max-width: 1440px; margin: 0 auto 18px; padding: 20px; background: #fff; border: 1px solid #e4dfda; box-shadow: 0 18px 50px rgba(42,31,28,.04); }
.activity-panel, .activity-info, .delivery-summary, .panel-heading, .filters { display: flex; align-items: center; justify-content: space-between; gap: 16px; }
.activity-info { flex: 1; align-items: stretch; justify-content: flex-start; flex-wrap: wrap; }.activity-info div { min-width: 150px; display: grid; gap: 5px; }.activity-info span, .section-kicker { color: #c7192d; font-size: 10px; font-weight: 800; letter-spacing: .12em; }.activity-info strong { color: #403a36; font-size: 14px; }.delivery-summary { flex-shrink: 0; }.summary-item { min-width: 112px; padding: 12px 15px; display: grid; gap: 3px; border-left: 3px solid; background: #f7f5f2; }.summary-item span { color: #67615c; font-size: 12px; }.summary-item strong { font: 500 28px/1 Georgia, 'Times New Roman', serif; }.summary-item.success { border-color: #4d856b; }.summary-item.success strong { color: #347457; }.summary-item.error { border-color: #c7192d; }.summary-item.error strong { color: #c7192d; }
.panel-heading { align-items: flex-start; margin-bottom: 18px; }.section-kicker { margin: 0 0 6px; }h2 { margin: 0; font: 500 23px Georgia, 'Times New Roman', serif; }.filters { justify-content: flex-start; margin-bottom: 16px; }.filters > * { max-width: 340px; }.table-scroll { overflow-x: auto; border: 1px solid #e4dfda; }th { white-space: nowrap; color: #67615c; font-size: 11px; font-weight: 800; }td { font-size: 13px; }.student-name { min-width: 170px; font-weight: 700; }.message-cell { min-width: 190px; max-width: 300px; }.empty-row { padding: 30px; text-align: center; color: #67615c; }.state-card { min-height: 180px; display: flex; align-items: center; justify-content: center; gap: 14px; color: #67615c; background: #f7f5f2; border: 1px dashed #cfc7c1; }
:global(.theme-dark) .activity-panel, :global(.theme-dark) .table-panel { background: #1d1d20; border-color: #333336; box-shadow: none; }:global(.theme-dark) .summary-item { background: #252528; }:global(.theme-dark) h2, :global(.theme-dark) .activity-info strong, :global(.theme-dark) .student-name { color: #f5f2ef; }:global(.theme-dark) th, :global(.theme-dark) td, :global(.theme-dark) .summary-item span { color: #bbb5b1; }
@media (max-width: 900px) { .activity-panel, .panel-heading { align-items: stretch; flex-direction: column; }.delivery-summary { align-self: stretch; }.summary-item { flex: 1; }.filters { flex-direction: column; }.filters > * { width: 100%; max-width: none; } }
</style>
