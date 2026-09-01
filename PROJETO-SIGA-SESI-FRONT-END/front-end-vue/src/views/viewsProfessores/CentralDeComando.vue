<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import ProfessorDesign from './design.vue'
import api from '@/services/api'

type Sala = {
  id: number
  nome: string
  anoLetivo: number
  materia: string
  totalAlunos: number
}

const salas = ref<Sala[]>([])
const busca = ref('')
const loading = ref(true)
const errorMessage = ref('')
const showComingSoon = ref(false)

const normalizar = (valor: string) => valor
  .normalize('NFD')
  .replace(/[\u0300-\u036f]/g, '')
  .toLocaleLowerCase('pt-BR')

const salasFiltradas = computed(() => {
  const termo = normalizar(busca.value.trim())
  if (!termo) return salas.value

  return salas.value.filter(sala =>
    normalizar(`${sala.nome} ${sala.anoLetivo} ${sala.materia}`).includes(termo),
  )
})

async function carregarSalas() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await api.get<Sala[]>('/api/professor/salas')
    salas.value = response.data
  } catch (error: any) {
    errorMessage.value = error.response?.data?.detail || 'Não foi possível carregar suas salas.'
  } finally {
    loading.value = false
  }
}

function visualizarSala() {
  showComingSoon.value = true
}

onMounted(carregarSalas)
</script>

<template>
  <ProfessorDesign
    title="Central de Controle"
    eyebrow="PAINEL DO PROFESSOR"
    description="Encontre rapidamente as salas e matérias sob sua responsabilidade."
    active="central"
  >
    <template #hero-action>
      <div class="hero-stat">
        <v-icon icon="mdi-google-classroom" size="22" />
        <strong>{{ loading ? '—' : salas.length }}</strong>
        <span>salas</span>
      </div>
    </template>

    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-5">
      {{ errorMessage }}
      <template #append>
        <v-btn variant="text" color="error" @click="carregarSalas">Tentar novamente</v-btn>
      </template>
    </v-alert>

    <v-snackbar v-model="showComingSoon" color="#222222" timeout="3000">
      A visualização detalhada da sala será disponibilizada em breve.
    </v-snackbar>

    <section class="rooms-panel">
      <div class="rooms-toolbar">
        <div>
          <p class="section-kicker">SUAS SALAS</p>
          <h2>Turmas sob sua responsabilidade</h2>
        </div>
        <v-text-field
          v-model="busca"
          label="Pesquisar por sala ou matéria"
          prepend-inner-icon="mdi-magnify"
          variant="outlined"
          density="compact"
          hide-details
          clearable
          color="#c7192d"
          class="search-field"
        />
      </div>

      <div v-if="loading" class="state-card">
        <v-progress-circular indeterminate color="#c7192d" size="30" />
        <span>Carregando suas salas...</span>
      </div>

      <div v-else-if="!errorMessage && !salas.length" class="state-card">
        <v-icon icon="mdi-google-classroom-outline" size="30" color="#c7192d" />
        <div>
          <strong>Nenhuma sala encontrada</strong>
          <span>Você ainda não possui salas e matérias vinculadas.</span>
        </div>
      </div>

      <div v-else-if="!errorMessage && !salasFiltradas.length" class="state-card">
        <v-icon icon="mdi-magnify-remove-outline" size="30" color="#c7192d" />
        <div>
          <strong>Nenhuma sala corresponde à pesquisa</strong>
          <span>Tente buscar por outro nome de sala ou matéria.</span>
        </div>
      </div>

      <div v-else-if="!errorMessage" class="rooms-grid">
        <article v-for="sala in salasFiltradas" :key="sala.id" class="room-card">
          <div class="room-card-topline">
            <v-icon icon="mdi-google-classroom-outline" color="#c7192d" size="22" />
            <span>Ano letivo {{ sala.anoLetivo }}</span>
          </div>
          <h3>{{ sala.nome }}</h3>
          <p class="subject-label">Matéria</p>
          <p class="subject-name">{{ sala.materia }}</p>
          <div class="room-card-footer">
            <span class="students-count">
              <v-icon icon="mdi-account-multiple-outline" size="18" />
              {{ sala.totalAlunos }} aluno{{ sala.totalAlunos === 1 ? '' : 's' }}
            </span>
            <v-btn color="#c7192d" variant="flat" size="small" @click="visualizarSala">
              Visualizar
            </v-btn>
          </div>
        </article>
      </div>
    </section>
  </ProfessorDesign>
</template>

<style scoped>
.rooms-panel { max-width: 1440px; margin: 0 auto; padding: 22px; background: #fff; border: 1px solid #e4dfda; box-shadow: 0 18px 50px rgba(42, 31, 28, .04); }
.rooms-toolbar { display: flex; align-items: end; justify-content: space-between; gap: 20px; margin-bottom: 22px; }
.section-kicker, .subject-label { margin: 0 0 6px; color: #c7192d; font-size: 11px; font-weight: 800; letter-spacing: .14em; }
.rooms-toolbar h2 { margin: 0; font-family: Georgia, 'Times New Roman', serif; font-size: 24px; font-weight: 500; }
.search-field { max-width: 360px; min-width: 280px; }
.rooms-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(245px, 1fr)); gap: 14px; }
.room-card { min-height: 214px; padding: 18px; display: flex; flex-direction: column; background: #f7f5f2; border: 1px solid #e4dfda; border-top: 3px solid #c7192d; }
.room-card-topline, .room-card-footer, .students-count { display: flex; align-items: center; }
.room-card-topline { justify-content: space-between; gap: 10px; }
.room-card-topline span { color: #77716c; font-size: 12px; font-weight: 600; }
.room-card h3 { margin: 18px 0 20px; font-family: Georgia, 'Times New Roman', serif; font-size: 25px; font-weight: 500; line-height: 1.1; }
.subject-name { min-height: 38px; margin: 0; color: #514c48; font-size: 14px; line-height: 1.35; }
.room-card-footer { justify-content: space-between; gap: 10px; margin-top: auto; padding-top: 18px; }
.students-count { gap: 6px; color: #67615c; font-size: 13px; }
.state-card { min-height: 160px; display: flex; align-items: center; justify-content: center; gap: 14px; padding: 24px; color: #67615c; background: #f7f5f2; border: 1px dashed #cfc7c1; }
.state-card div { display: grid; gap: 3px; }
.state-card strong { color: #302c29; font-family: Georgia, 'Times New Roman', serif; font-size: 18px; font-weight: 500; }
.state-card span { font-size: 13px; }
:global(.theme-dark) .rooms-panel { background: #1d1d20; border-color: #333336; box-shadow: none; }
:global(.theme-dark) .rooms-toolbar h2, :global(.theme-dark) .room-card h3, :global(.theme-dark) .state-card strong { color: #f5f2ef; }
:global(.theme-dark) .room-card, :global(.theme-dark) .state-card { background: #252528; border-color: #3a3a3d; }
:global(.theme-dark) .subject-name, :global(.theme-dark) .students-count, :global(.theme-dark) .room-card-topline span, :global(.theme-dark) .state-card { color: #bbb5b1; }
@media (max-width: 700px) { .rooms-panel { padding: 16px; } .rooms-toolbar { align-items: stretch; flex-direction: column; } .search-field { max-width: none; min-width: 0; } }
</style>
