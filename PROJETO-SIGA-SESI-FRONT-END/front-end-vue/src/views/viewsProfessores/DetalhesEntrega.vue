<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ProfessorDesign from './design.vue'
import api from '@/services/api'
import StudentAvatar from '@/components/StudentAvatar.vue'
import MensagemCoordenacao from '@/components/MensagemCoordenacao.vue'

type Arquivo = { id: number; nome: string; tipo: string | null; tamanho: number | null; dataUpload: string | null }
type Entrega = {
  idEntrega: number
  atividadeId: number
  atividadeTitulo: string
  nota: number | null
  notaDivulgada: boolean
  anotacaoPrivada: string | null
  comentarioProfessor: string | null
  alunoId: number
  alunoNome: string
  turma: string
  materia: string | null
  entregue: boolean
  atrasada: boolean
  mensagem: string | null
  dataEntrega: string | null
  arquivoObrigatorio: boolean
  arquivos: Arquivo[]
}

const route = useRoute()
const router = useRouter()
const classId = Number(route.params.idSala)
const activityId = Number(route.params.idAtividade)
const deliveryId = Number(route.params.idEntrega)
const entrega = ref<Entrega | null>(null)
const nota = ref<number | null>(null)
const divulgada = ref(false)
const privada = ref('')
const comentario = ref('')
const salvando = ref(false)
const sucesso = ref('')
const loading = ref(true)
const errorMessage = ref('')
const fileLoading = ref<number | null>(null)
const navigationTrail = computed(() => entrega.value ? [
  { title: `Sala ${entrega.value.turma}`, to: `/centraldecomando/salas/${classId}` },
  { title: entrega.value.atividadeTitulo, to: `/centraldecomando/salas/${classId}/atividades/${activityId}` },
  { title: 'Entrega', to: route.fullPath, current: true },
] : [])

function formatDate(value: string | null) {
  if (!value) return '—'
  return new Intl.DateTimeFormat('pt-BR', { dateStyle: 'short', timeStyle: 'short' }).format(new Date(value.replace(' ', 'T')))
}
function formatSize(value: number | null) {
  if (value === null) return ''
  return value < 1024 * 1024 ? `${Math.ceil(value / 1024)} KB` : `${(value / (1024 * 1024)).toFixed(1)} MB`
}
function statusLabel() {
  if (!entrega.value?.entregue) return 'Não entregue'
  return entrega.value.atrasada ? 'Entregue com atraso' : 'Entregue'
}
function statusColor() { return !entrega.value?.entregue ? 'error' : entrega.value.atrasada ? 'warning' : 'success' }
async function carregarEntrega() {
  loading.value = true; errorMessage.value = ''
  try {
    const response = await api.get<Entrega>(`/api/professor/salas/${classId}/atividades/${activityId}/entregas/${deliveryId}`)
    entrega.value = response.data
    nota.value = response.data.nota
    divulgada.value = !!response.data.notaDivulgada
    privada.value = response.data.anotacaoPrivada || ''
    comentario.value = response.data.comentarioProfessor || ''
  } catch (error: any) { errorMessage.value = error.response?.data?.detail || 'Não foi possível carregar a entrega.' }
  finally { loading.value = false }
}
async function acessarArquivo(arquivo: Arquivo, download: boolean) {
  fileLoading.value = arquivo.id
  try {
    const response = await api.get(`/api/professor/salas/${classId}/atividades/${activityId}/entregas/${deliveryId}/arquivos/${arquivo.id}`, { params: { download }, responseType: 'blob' })
    const url = URL.createObjectURL(response.data)
    if (download) {
      const anchor = document.createElement('a'); anchor.href = url; anchor.download = arquivo.nome || 'arquivo'; anchor.click()
      URL.revokeObjectURL(url)
    } else {
      window.open(url, '_blank', 'noopener,noreferrer')
      window.setTimeout(() => URL.revokeObjectURL(url), 60_000)
    }
  } catch (error: any) { errorMessage.value = error.response?.data?.detail || 'Não foi possível acessar o arquivo.' }
  finally { fileLoading.value = null }
}
async function salvarAvaliacao() {
  salvando.value = true; errorMessage.value = ''; sucesso.value = ''
  try {
    await api.put(`/api/professor/salas/${classId}/atividades/${activityId}/entregas/${deliveryId}/avaliacao`, { nota: nota.value === null || String(nota.value) === '' ? null : Number(nota.value), divulgada: divulgada.value, anotacaoPrivada: privada.value, comentarioProfessor: comentario.value })
    sucesso.value = 'Avaliação salva.'
  } catch (error: any) { errorMessage.value = error.response?.data?.detail || 'Não foi possível salvar a avaliação.' }
  finally { salvando.value = false }
}
onMounted(carregarEntrega)
</script>

<template>
  <ProfessorDesign :title="entrega ? `Entrega: ${entrega.alunoNome}` : 'Detalhes da entrega'" eyebrow="DETALHES DA ENTREGA" :description="entrega ? `Atividade #${entrega.atividadeId} · ${entrega.atividadeTitulo}` : 'Carregando detalhes da entrega.'" active="central" :navigation-trail="navigationTrail">
    <v-alert v-if="errorMessage" type="error" variant="tonal" class="mb-5">{{ errorMessage }}<template #append><v-btn variant="text" color="error" @click="carregarEntrega">Tentar novamente</v-btn></template></v-alert>
    <div v-if="loading" class="state-card"><v-progress-circular indeterminate color="#c7192d" /><span>Carregando entrega...</span></div>
    <template v-else-if="entrega">
      <section class="details-panel">
        <div class="student-profile"><StudentAvatar :student-id="entrega.alunoId" :name="entrega.alunoNome" :size="88" /><div><p class="section-kicker">ALUNO</p><h2>{{ entrega.alunoNome }}</h2><p>{{ entrega.materia || 'Matéria não informada' }}</p></div></div>
        <div><v-chip :color="statusColor()" variant="tonal">{{ statusLabel() }}</v-chip> <MensagemCoordenacao :aluno-id="entrega.alunoId" :aluno-nome="entrega.alunoNome" :entrega-id="entrega.idEntrega" /></div>
      </section>
      <section class="details-panel metadata"><div><span>ID DA ATIVIDADE/ENTREGA</span><strong>#{{ entrega.atividadeId }} / #{{ entrega.idEntrega }}</strong></div><div><span>SITUAÇÃO</span><strong>{{ statusLabel() }}</strong></div><div><span>DATA DE ENTREGA</span><strong>{{ formatDate(entrega.dataEntrega) }}</strong></div><div><span>ARQUIVO OBRIGATÓRIO</span><strong>{{ entrega.arquivoObrigatorio ? 'Sim' : 'Não' }}</strong></div></section>
      <section class="content-panel"><p class="section-kicker">AVALIAÇÃO</p><h2>Nota e acompanhamento</h2><p class="mb-4">A nota vai de 0 a 10. A anotação do professor é visível para a coordenação e não é exibida ao aluno.</p><v-text-field v-model="nota" type="number" min="0" max="10" step="0.01" label="Nota" variant="outlined" :disabled="!entrega.entregue" /><v-switch v-model="divulgada" color="error" label="Divulgar nota e comentário ao aluno" :disabled="!entrega.entregue" /><v-textarea v-model="comentario" label="Comentário para o aluno" variant="outlined" :disabled="!entrega.entregue" /><v-textarea v-model="privada" label="Anotação do professor (visível à coordenação)" variant="outlined" :disabled="!entrega.entregue" /><v-alert v-if="sucesso" type="success" class="mb-3">{{ sucesso }}</v-alert><v-btn color="error" :loading="salvando" :disabled="!entrega.entregue" @click="salvarAvaliacao">Salvar avaliação</v-btn></section>
      <section class="content-panel"><p class="section-kicker">MENSAGEM ENVIADA PELO ALUNO</p><p class="student-message">{{ entrega.mensagem || 'O aluno não enviou uma mensagem.' }}</p></section>
      <section class="content-panel"><div class="files-heading"><div><p class="section-kicker">ARQUIVOS ENVIADOS</p><h2>Documentos da entrega</h2></div><v-btn variant="text" prepend-icon="mdi-arrow-left" @click="router.push({ name: 'visualizar-tarefa', params: { idSala: classId, idAtividade: activityId } })">Voltar à tarefa</v-btn></div>
        <div v-if="!entrega.arquivos.length" class="empty-files"><v-icon icon="mdi-file-hidden-outline" size="30" color="#c7192d" /><span>Nenhum arquivo foi enviado.</span></div>
        <article v-for="arquivo in entrega.arquivos" :key="arquivo.id" class="file-row"><v-icon icon="mdi-file-document-outline" color="#c7192d" size="26" /><div class="file-name"><strong>{{ arquivo.nome }}</strong><span>{{ arquivo.tipo || 'Arquivo' }} {{ formatSize(arquivo.tamanho) ? `· ${formatSize(arquivo.tamanho)}` : '' }}</span></div><div class="file-actions"><v-btn variant="outlined" size="small" :loading="fileLoading === arquivo.id" @click="acessarArquivo(arquivo, false)">Visualizar online</v-btn><v-btn color="#c7192d" variant="flat" size="small" :loading="fileLoading === arquivo.id" @click="acessarArquivo(arquivo, true)">Baixar</v-btn></div></article>
      </section>
    </template>
  </ProfessorDesign>
</template>

<style scoped>
.details-panel, .content-panel { max-width: 1040px; margin: 0 auto 18px; padding: 22px; background: #fff; border: 1px solid #e4dfda; box-shadow: 0 18px 50px rgba(42,31,28,.04); }.details-panel { display: flex; align-items: center; justify-content: space-between; gap: 18px; }.student-profile { display: flex; align-items: center; gap: 18px; }.section-kicker { margin: 0 0 6px; color: #c7192d; font-size: 10px; font-weight: 800; letter-spacing: .13em; }h2 { margin: 0; color: #302c29; font: 500 25px Georgia, 'Times New Roman', serif; }.student-profile p:not(.section-kicker) { margin: 5px 0 0; color: #67615c; font-size: 14px; }.metadata { align-items: stretch; justify-content: flex-start; flex-wrap: wrap; }.metadata div { min-width: 190px; display: grid; gap: 6px; }.metadata span { color: #c7192d; font-size: 10px; font-weight: 800; letter-spacing: .1em; }.metadata strong { color: #403a36; font-size: 14px; }.student-message { max-width: 720px; margin: 0; color: #514c48; white-space: pre-wrap; line-height: 1.6; }.files-heading { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; margin-bottom: 16px; }.file-row { display: flex; align-items: center; gap: 14px; padding: 14px 0; border-top: 1px solid #e9e4df; }.file-name { flex: 1; display: grid; gap: 3px; }.file-name strong { color: #403a36; font-size: 14px; }.file-name span, .empty-files { color: #77716c; font-size: 12px; }.file-actions { display: flex; gap: 8px; }.empty-files { min-height: 90px; display: flex; align-items: center; justify-content: center; gap: 10px; background: #f7f5f2; }.state-card { min-height: 180px; display: flex; align-items: center; justify-content: center; gap: 14px; color: #67615c; background: #f7f5f2; border: 1px dashed #cfc7c1; }
:global(.theme-dark) .details-panel, :global(.theme-dark) .content-panel { background: #1d1d20; border-color: #333336; box-shadow: none; }:global(.theme-dark) h2, :global(.theme-dark) .metadata strong, :global(.theme-dark) .file-name strong { color: #f5f2ef; }:global(.theme-dark) .student-message, :global(.theme-dark) .student-profile p:not(.section-kicker), :global(.theme-dark) .file-name span { color: #bbb5b1; }:global(.theme-dark) .file-row { border-color: #3a3a3d; }:global(.theme-dark) .empty-files, :global(.theme-dark) .state-card { background: #252528; }
@media (max-width: 700px) { .details-panel, .files-heading, .file-row { align-items: flex-start; flex-direction: column; }.file-actions { width: 100%; }.file-actions .v-btn { flex: 1; }.metadata div { min-width: 145px; } }
</style>
