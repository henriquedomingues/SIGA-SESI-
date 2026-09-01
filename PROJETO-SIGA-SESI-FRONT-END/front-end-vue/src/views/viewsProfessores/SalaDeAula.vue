<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import ProfessorDesign from './design.vue'
import api from '@/services/api'

type Aluno = { id: number; nome: string }
type Sala = {
  id: number
  nome: string
  anoLetivo: number
  materia: string
  totalAlunos: number
  alunos: Aluno[]
}
type Notificacao = {
  id: number
  titulo: string
  descricao: string
  data: string
  categoria: 'AVISO' | 'ATIVIDADE'
  prioridade: string
  materia: string | null
}
type NotificationPage = { items: Notificacao[]; total: number }

const PAGE_SIZE = 6
const route = useRoute()
const classId = Number(route.params.idSala)
const sala = ref<Sala | null>(null)
const notifications = ref<Notificacao[]>([])
const totalNotifications = ref(0)
const loadingRoom = ref(true)
const loadingNotifications = ref(false)
const errorMessage = ref('')
const currentPage = ref(0)
const selectedNotification = ref<Notificacao | null>(null)
const showDetails = ref(false)
const filters = ref({
  busca: '',
  categoria: null as string | null,
  alunoId: null as number | null,
  dataInicio: '',
  dataFim: '',
})

const totalPages = computed(() => Math.ceil(totalNotifications.value / PAGE_SIZE))
const canGoPrevious = computed(() => currentPage.value > 0)
const canGoNext = computed(() => currentPage.value + 1 < totalPages.value)
const pageLabel = computed(() => {
  if (!totalNotifications.value) return '0 notificações'
  const first = currentPage.value * PAGE_SIZE + 1
  const last = Math.min((currentPage.value + 1) * PAGE_SIZE, totalNotifications.value)
  return `${first}–${last} de ${totalNotifications.value}`
})
const contextualRoom = computed(() => sala.value ? {
  title: `Sala ${sala.value.nome}`,
  to: route.fullPath,
} : undefined)

function formatDate(value: string) {
  return new Intl.DateTimeFormat('pt-BR', { dateStyle: 'medium' })
    .format(new Date(value.replace(' ', 'T')))
}

function categoryLabel(category: Notificacao['categoria']) {
  return category === 'ATIVIDADE' ? 'Atividade' : 'Notificação'
}

async function loadNotifications() {
  if (!classId) return
  loadingNotifications.value = true
  errorMessage.value = ''

  try {
    const response = await api.get<NotificationPage>(`/api/professor/salas/${classId}/notificacoes`, {
      params: {
        aluno_id: filters.value.alunoId || undefined,
        categoria: filters.value.categoria || undefined,
        busca: filters.value.busca.trim() || undefined,
        data_inicio: filters.value.dataInicio || undefined,
        data_fim: filters.value.dataFim || undefined,
        limit: PAGE_SIZE,
        offset: currentPage.value * PAGE_SIZE,
      },
    })
    notifications.value = response.data.items
    totalNotifications.value = response.data.total
  } catch (error: any) {
    errorMessage.value = error.response?.data?.detail || 'Não foi possível carregar as notificações da sala.'
  } finally {
    loadingNotifications.value = false
  }
}

async function loadPage() {
  loadingRoom.value = true
  errorMessage.value = ''

  try {
    const response = await api.get<Sala>(`/api/professor/salas/${classId}`)
    sala.value = response.data
    await loadNotifications()
  } catch (error: any) {
    errorMessage.value = error.response?.data?.detail || 'Não foi possível carregar esta sala.'
  } finally {
    loadingRoom.value = false
  }
}

function applyFilters() {
  currentPage.value = 0
  loadNotifications()
}

function goToPage(page: number) {
  currentPage.value = page
  loadNotifications()
}

function openNotification(notification: Notificacao) {
  selectedNotification.value = notification
  showDetails.value = true
}

onMounted(loadPage)
</script>

<template>
  <ProfessorDesign
    :title="sala ? `Sala: ${sala.nome}` : 'Sala de Aula'"
    eyebrow="CENTRAL DE CONTROLE"
    :description="sala ? `Matéria: ${sala.materia}` : 'Carregando informações da sala.'"
    active="central"
    :room-context="contextualRoom"
  >
    <template #hero-action>
      <div v-if="sala" class="hero-stat">
        <v-icon icon="mdi-account-multiple-outline" size="22" />
        <strong>{{ sala.totalAlunos }}</strong>
        <span>alunos</span>
      </div>
    </template>

    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-5">
      {{ errorMessage }}
      <template #append>
        <v-btn variant="text" color="error" @click="loadPage">Tentar novamente</v-btn>
      </template>
    </v-alert>

    <div v-if="loadingRoom" class="loading-card">
      <v-progress-circular indeterminate color="#c7192d" />
      <span>Carregando sala de aula...</span>
    </div>

    <template v-else-if="sala && !errorMessage">
      <section class="filter-panel">
        <div class="filter-heading">
          <div>
            <p class="section-kicker">FILTROS</p>
            <h2>Atividades e notificações</h2>
          </div>
          <v-icon icon="mdi-filter-variant" color="#c7192d" />
        </div>

        <div class="filter-grid">
          <v-text-field
            v-model="filters.busca"
            label="Pesquisar atividades/notificações"
            prepend-inner-icon="mdi-magnify"
            variant="outlined"
            density="compact"
            hide-details
            clearable
            class="filter-search"
            @keyup.enter="applyFilters"
          />
          <v-select
            v-model="filters.categoria"
            :items="[{ title: 'Todas as categorias', value: null }, { title: 'Atividades', value: 'ATIVIDADE' }, { title: 'Notificações', value: 'AVISO' }]"
            label="Categoria"
            variant="outlined"
            density="compact"
            hide-details
            clearable
          />
          <v-select
            v-model="filters.alunoId"
            :items="[{ nome: 'Todos os alunos', id: null }, ...sala.alunos]"
            item-title="nome"
            item-value="id"
            label="Aluno"
            variant="outlined"
            density="compact"
            hide-details
            clearable
          />
          <v-text-field v-model="filters.dataInicio" label="A partir de" type="date" variant="outlined" density="compact" hide-details />
          <v-text-field v-model="filters.dataFim" label="Até" type="date" variant="outlined" density="compact" hide-details />
          <v-btn color="#c7192d" variant="flat" class="filter-button" @click="applyFilters">Filtrar</v-btn>
        </div>
      </section>

      <section class="notifications-section">
        <div class="section-title-row">
          <div>
            <p class="section-kicker">SUAS ATIVIDADES RECENTES</p>
            <h2>Publicações da sala</h2>
          </div>
          <span class="page-label">{{ pageLabel }}</span>
        </div>

        <div v-if="loadingNotifications" class="state-card">
          <v-progress-circular indeterminate color="#c7192d" size="28" />
          <span>Atualizando notificações...</span>
        </div>

        <div v-else-if="!notifications.length" class="state-card">
          <v-icon icon="mdi-bell-off-outline" color="#c7192d" size="28" />
          <div>
            <strong>Nenhuma publicação encontrada</strong>
            <span>Ajuste os filtros ou publique uma nova atividade para esta sala.</span>
          </div>
        </div>

        <div v-else class="notifications-grid">
          <article v-for="notification in notifications" :key="notification.id" class="notification-card">
            <div class="notification-topline">
              <v-chip size="x-small" color="#c7192d" variant="tonal">
                {{ categoryLabel(notification.categoria) }}
              </v-chip>
              <span>{{ formatDate(notification.data) }}</span>
            </div>
            <h3>{{ notification.titulo }}</h3>
            <p>{{ notification.materia || sala.materia }}</p>
            <div class="notification-footer">
              <span>{{ notification.prioridade }}</span>
              <v-btn size="small" color="#c7192d" variant="flat" @click="openNotification(notification)">
                Visualizar
              </v-btn>
            </div>
          </article>
        </div>

        <div class="pagination-controls">
          <v-btn icon="mdi-chevron-left" variant="text" :disabled="!canGoPrevious" @click="goToPage(currentPage - 1)" />
          <span>Página {{ totalPages ? currentPage + 1 : 0 }} de {{ totalPages }}</span>
          <v-btn icon="mdi-chevron-right" variant="text" :disabled="!canGoNext" @click="goToPage(currentPage + 1)" />
        </div>
      </section>
    </template>

    <v-dialog v-model="showDetails" max-width="560">
      <v-card v-if="selectedNotification" class="notification-dialog">
        <v-card-title>{{ selectedNotification.titulo }}</v-card-title>
        <v-card-subtitle>{{ categoryLabel(selectedNotification.categoria) }} · {{ formatDate(selectedNotification.data) }}</v-card-subtitle>
        <v-card-text>{{ selectedNotification.descricao }}</v-card-text>
        <v-card-actions>
          <v-spacer />
          <v-btn color="#c7192d" variant="text" @click="showDetails = false">Fechar</v-btn>
        </v-card-actions>
      </v-card>
    </v-dialog>
  </ProfessorDesign>
</template>

<style scoped>
.filter-panel, .notifications-section { max-width: 1440px; margin: 0 auto 18px; padding: 20px; background: #fff; border: 1px solid #e4dfda; box-shadow: 0 18px 50px rgba(42, 31, 28, .04); }
.filter-heading, .section-title-row, .notification-topline, .notification-footer, .pagination-controls { display: flex; align-items: center; justify-content: space-between; gap: 14px; }
.section-kicker { margin: 0 0 6px; color: #c7192d; font-size: 11px; font-weight: 800; letter-spacing: .14em; }
h2, .notification-card h3 { margin: 0; font-family: Georgia, 'Times New Roman', serif; font-weight: 500; }
h2 { font-size: 23px; }
.filter-grid { display: grid; grid-template-columns: 1.4fr repeat(4, minmax(140px, 1fr)) auto; gap: 10px; margin-top: 18px; }
.filter-button { align-self: center; min-width: 92px; }
.notifications-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin-top: 18px; }
.notification-card { min-height: 188px; padding: 16px; display: flex; flex-direction: column; background: #f7f5f2; border: 1px solid #e4dfda; border-left: 3px solid #c7192d; }
.notification-topline span, .notification-card p, .page-label, .notification-footer span { color: #67615c; font-size: 12px; }
.notification-card h3 { margin: 18px 0 7px; font-size: 20px; line-height: 1.15; }
.notification-card p { margin: 0; line-height: 1.4; }
.notification-footer { margin-top: auto; padding-top: 16px; }
.notification-footer span { color: #c7192d; font-size: 10px; font-weight: 800; letter-spacing: .08em; }
.pagination-controls { justify-content: center; margin-top: 18px; color: #67615c; font-size: 13px; }
.state-card, .loading-card { min-height: 150px; display: flex; align-items: center; justify-content: center; gap: 14px; padding: 24px; color: #67615c; background: #f7f5f2; border: 1px dashed #cfc7c1; }
.state-card div { display: grid; gap: 3px; }
.state-card strong { color: #302c29; font-family: Georgia, 'Times New Roman', serif; font-size: 18px; font-weight: 500; }
.notification-dialog :deep(.v-card-title) { font-family: Georgia, 'Times New Roman', serif; font-size: 24px; font-weight: 500; }
:global(.theme-dark) .filter-panel, :global(.theme-dark) .notifications-section, :global(.theme-dark) .notification-dialog { background: #1d1d20; border-color: #333336; box-shadow: none; }
:global(.theme-dark) h2, :global(.theme-dark) .notification-card h3, :global(.theme-dark) .state-card strong { color: #f5f2ef; }
:global(.theme-dark) .notification-card, :global(.theme-dark) .state-card, :global(.theme-dark) .loading-card { background: #252528; border-color: #3a3a3d; }
:global(.theme-dark) .notification-topline span, :global(.theme-dark) .notification-card p, :global(.theme-dark) .page-label, :global(.theme-dark) .pagination-controls, :global(.theme-dark) .state-card, :global(.theme-dark) .notification-footer span { color: #bbb5b1; }
@media (max-width: 1100px) { .filter-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); } .filter-search { grid-column: span 3; } }
@media (max-width: 700px) { .filter-panel, .notifications-section { padding: 16px; } .section-title-row { align-items: flex-start; flex-direction: column; } .filter-grid, .notifications-grid { grid-template-columns: 1fr; } .filter-search { grid-column: auto; } .filter-button { width: 100%; } }
</style>
