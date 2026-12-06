<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import api from '@/services/api'
import ProfessorDesign from './design.vue'
import StudentAvatar from '@/components/StudentAvatar.vue'
import MensagemCoordenacao from '@/components/MensagemCoordenacao.vue'

type Sala = { id: number; nome: string; anoLetivo: number }
type Aluno = { id: number; nome: string }
type Registro = { atividadeId: number; atividade: string; data: string; prazo: string | null; alunoId: number; aluno: string; idEntrega: number; entregue: boolean; atrasada: boolean; dataEnvio: string | null; nota: number | null; notaDivulgada: boolean; anotacaoPrivada: string | null; comentarioProfessor: string | null }
const salas = ref<Sala[]>([]), salaId = ref<number | null>(null), alunoId = ref<number | null>(null)
const alunos = ref<Aluno[]>([]), registros = ref<Registro[]>([]), periodo = ref('ano'), mes = ref(new Date().getMonth()+1), quadrimestre = ref(1)
const loading = ref(false), erro = ref(''), secao = ref('resumo')
const alunoSelecionado = computed(() => alunos.value.find(a => a.id === alunoId.value))
const filtered = computed(() => registros.value.filter(r => {
  const date = new Date(r.data); const m = date.getMonth()+1
  return date.getFullYear() === salas.value.find(x => x.id === salaId.value)?.anoLetivo && (!alunoId.value || r.alunoId === alunoId.value) && (periodo.value === 'ano' || (periodo.value === 'mes' ? m === mes.value : Math.ceil(m / 4) === quadrimestre.value))
}))
const notas = computed(() => filtered.value.filter(r => r.nota !== null))
const media = computed(() => notas.value.length ? (notas.value.reduce((sum,r) => sum + Number(r.nota),0)/notas.value.length).toFixed(2) : '—')
const atividades = computed(() => new Set(filtered.value.map(r => r.atividadeId)).size)
const entregues = computed(() => filtered.value.filter(r => r.entregue).length)
const alunosEntregaram = computed(() => new Set(filtered.value.filter(r => r.entregue).map(r => r.alunoId)).size)
const pendentes = computed(() => filtered.value.filter(r => !r.entregue).length)
const atrasadas = computed(() => filtered.value.filter(r => r.entregue && r.atrasada).length)
const porMes = computed(() => Array.from({length:12}, (_,i) => ({ nome: new Intl.DateTimeFormat('pt-BR',{month:'short'}).format(new Date(2024,i,1)), total: filtered.value.filter(r => r.entregue && r.dataEnvio && new Date(r.dataEnvio.replace(' ','T')).getMonth()===i).length })))
const max = computed(() => Math.max(1,...porMes.value.map(x=>x.total)))
const porAluno = computed(() => alunos.value.map(a => { const rows = filtered.value.filter(r => r.alunoId === a.id); const grades = rows.filter(r => r.nota !== null); return { ...a, media: grades.length ? (grades.reduce((sum, r) => sum + Number(r.nota), 0) / grades.length).toFixed(2) : '—', entregues: rows.filter(r => r.entregue).length, total: rows.length } }))
const porAtividade = computed(() => [...new Set(filtered.value.map(r=>r.atividadeId))].map(id => { const rows=filtered.value.filter(r=>r.atividadeId===id), grades=rows.filter(r=>r.nota!==null); return {id,nome:rows[0]?.atividade || '', entregues: rows.filter(r=>r.entregue).length, pendentes: rows.filter(r=>!r.entregue).length, atrasadas: rows.filter(r=>r.entregue && r.atrasada).length, total:rows.length, media:grades.length ? (grades.reduce((s,r)=>s+Number(r.nota),0)/grades.length).toFixed(2) : '—'} }))
async function carregar() { if (!salaId.value) return; loading.value=true; erro.value=''; try { const {data}=await api.get(`/api/professor/salas/${salaId.value}/visao-geral`); alunos.value=data.alunos; registros.value=data.registros } catch { erro.value='Não foi possível carregar os dados da sala.' } finally { loading.value=false } }
watch(salaId,()=>{ alunoId.value=null; carregar() })
onMounted(async()=>{ try { const {data}=await api.get('/api/professor/salas'); salas.value=data; salaId.value=data[0]?.id || null } catch { erro.value='Não foi possível carregar as salas.' } })
async function exportar() {
 if (!salaId.value) return
 try {
  const { data } = await api.get(`/api/professor/salas/${salaId.value}/relatorio.pdf`, { params: { periodo: periodo.value, mes: mes.value, quadrimestre: quadrimestre.value, ...(alunoId.value ? { aluno_id: alunoId.value } : {}) }, responseType: 'blob' })
  const url = URL.createObjectURL(data); const a = document.createElement('a'); a.href = url; a.download = 'relatorio-siga-sesi.pdf'; a.click(); window.setTimeout(() => URL.revokeObjectURL(url), 60000)
 } catch { erro.value = 'Não foi possível gerar o relatório em PDF.' }
}
</script>
<template>
<ProfessorDesign title="Visão Geral" eyebrow="ACOMPANHAMENTO" description="Acompanhe as atividades, entregas e notas das suas turmas." active="overview">
 <v-alert v-if="erro" type="error" class="mb-4">{{ erro }}</v-alert>
 <section class="overview-panel"><div class="filters"><v-select v-model="salaId" :items="salas" item-title="nome" item-value="id" label="Turma" variant="outlined" hide-details /><v-select v-model="alunoId" :items="[{id:null,nome:'Todos os alunos'},...alunos]" item-title="nome" item-value="id" label="Aluno" variant="outlined" hide-details /><v-select v-model="periodo" :items="[{title:'Ano letivo',value:'ano'},{title:'Quadrimestre',value:'quadrimestre'},{title:'Mês',value:'mes'}]" label="Período" variant="outlined" hide-details /><v-select v-if="periodo==='mes'" v-model="mes" :items="Array.from({length:12},(_,i)=>({title:String(i+1),value:i+1}))" label="Mês" variant="outlined" hide-details /><v-select v-if="periodo==='quadrimestre'" v-model="quadrimestre" :items="[{title:'1º quadrimestre',value:1},{title:'2º quadrimestre',value:2},{title:'3º quadrimestre',value:3}]" label="Quadrimestre" variant="outlined" hide-details /><v-btn color="error" prepend-icon="mdi-download" @click="exportar">Baixar relatório PDF</v-btn></div><p class="hint">Período baseado na data da atividade. Médias consideram apenas notas lançadas; entregas contam atividades atribuídas.</p></section>
 <v-tabs v-model="secao" color="error" class="overview-tabs"><v-tab value="resumo">Resumo</v-tab><v-tab value="alunos">Alunos</v-tab><v-tab value="atividades">Atividades</v-tab></v-tabs>
 <section v-if="alunoSelecionado" class="overview-panel student-focus"><StudentAvatar :student-id="alunoSelecionado.id" :name="alunoSelecionado.nome" :size="60" /><div><p class="hint">ACOMPANHAMENTO INDIVIDUAL</p><h2>{{ alunoSelecionado.nome }}</h2><p class="hint">{{ entregues }} entregas · {{ pendentes }} pendentes · média {{ media }}</p></div><v-spacer/><v-btn variant="text" @click="alunoId=null">Ver turma</v-btn></section>
 <v-progress-linear v-if="loading" indeterminate color="error" />
 <div class="stats"><div v-for="stat in [{label:'Atividades',value:atividades},{label:'Entregas',value:entregues},{label:'Alunos que entregaram',value:alunosEntregaram},{label:'Pendentes',value:pendentes},{label:'Com atraso',value:atrasadas},{label:'Média das notas',value:media}]" :key="stat.label"><span>{{ stat.label }}</span><strong>{{ stat.value }}</strong></div></div>
 <section v-if="secao==='resumo'" class="overview-panel"><h2>Entregas por mês</h2><p class="hint">Quantidade de entregas realizadas em cada mês, entre as atividades filtradas.</p><div class="chart"><div v-for="m in porMes" :key="m.nome" class="bar-column"><span>{{ m.total }}</span><div class="bar" :style="{height: `${Math.max(3,m.total/max*120)}px`}" /><small>{{ m.nome }}</small></div></div></section>
 <section v-if="alunoId && porAtividade.length && secao==='resumo'" class="overview-panel"><h2>Rendimento nas atividades</h2><p class="hint">Nota em cada atividade, de 0 a 10.</p><div class="chart"><div v-for="a in porAtividade" :key="a.id" class="bar-column"><span>{{ a.media }}</span><div class="bar" :style="{ height: `${a.media === '—' ? 3 : Math.max(3, Number(a.media) * 12)}px` }" /><small>{{ a.nome }}</small></div></div></section>
 <section v-if="secao==='alunos' && !alunoId" class="overview-panel"><h2>Média por aluno</h2><div class="table-wrap"><v-table><thead><tr><th>Aluno</th><th>Entregas</th><th>Média</th><th>Mensagem</th><th></th></tr></thead><tbody><tr v-for="a in porAluno" :key="a.id"><td><div class="name"><StudentAvatar :student-id="a.id" :name="a.nome" />{{ a.nome }}</div></td><td>{{ a.entregues }} / {{ a.total }}</td><td>{{ a.media }}</td><td><MensagemCoordenacao :aluno-id="a.id" :aluno-nome="a.nome" /></td><td><v-btn size="small" variant="tonal" @click="alunoId=a.id;secao='alunos'">Ver aluno</v-btn></td></tr></tbody></v-table></div></section>
 <section v-if="secao==='atividades'" class="overview-panel"><h2>Atividades e médias</h2><div class="table-wrap"><v-table><thead><tr><th>Atividade</th><th>Entregas</th><th>Pendentes</th><th>Atrasadas</th><th>Média</th></tr></thead><tbody><tr v-for="a in porAtividade" :key="a.id"><td>{{ a.nome }}</td><td>{{ a.entregues }} / {{ a.total }}</td><td>{{ a.pendentes }}</td><td>{{ a.atrasadas }}</td><td>{{ a.media }}</td></tr><tr v-if="!porAtividade.length"><td colspan="5">Nenhuma atividade neste período.</td></tr></tbody></v-table></div></section>
 <section v-if="secao==='atividades' || (secao==='alunos' && alunoId)" class="overview-panel"><h2>{{ alunoId ? 'Atividades do aluno' : 'Detalhes por aluno' }}</h2><div class="table-wrap"><v-table><thead><tr><th>Aluno</th><th>Atividade</th><th>Situação</th><th>Nota</th><th>Divulgada</th><th>Anotação à coordenação</th><th></th></tr></thead><tbody><tr v-for="r in filtered" :key="r.idEntrega"><td><div class="name"><StudentAvatar :student-id="r.alunoId" :name="r.aluno" />{{ r.aluno }}</div></td><td>{{ r.atividade }}</td><td>{{ r.entregue ? (r.atrasada ? 'Atrasada' : 'Entregue') : 'Pendente' }}</td><td>{{ r.nota ?? '—' }}</td><td>{{ r.notaDivulgada ? 'Sim' : 'Não' }}</td><td>{{ r.anotacaoPrivada || '—' }}</td><td><v-btn size="small" variant="tonal" color="error" :to="`/centraldecomando/salas/${salaId}/atividades/${r.atividadeId}/entregas/${r.idEntrega}`">Abrir</v-btn></td></tr></tbody></v-table></div></section>
</ProfessorDesign>
</template>
<style scoped>
.overview-tabs {max-width:1440px;margin:0 auto 18px}.student-focus{display:flex;align-items:center;gap:16px}.overview-panel { max-width:1440px; margin:0 auto 18px; padding:24px; border-radius:20px; background:white; border:1px solid #eee6e8; }.filters { display:flex; flex-wrap:wrap; gap:12px; align-items:center; }.filters > * { min-width:150px; flex:1; }.hint { color:#857a7d; font-size:13px; margin:12px 0; }.stats { max-width:1440px; margin:0 auto 18px; display:grid; grid-template-columns:repeat(auto-fit,minmax(145px,1fr)); gap:12px; }.stats div { background:white; border-radius:18px; padding:20px; border:1px solid #eee6e8; }.stats span,.stats strong { display:block; }.stats span { color:#857a7d; font-size:12px; }.stats strong { font-size:28px; color:#c7192d; }.chart { display:flex; align-items:end; gap:12px; min-height:165px; overflow-x:auto; }.bar-column { flex:1; min-width:30px; display:flex; flex-direction:column; align-items:center; gap:6px; font-size:11px; }.bar { width:24px; border-radius:8px 8px 3px 3px; background:#cf2639; }.table-wrap { overflow-x:auto; }.name { display:flex; align-items:center; gap:8px; }.overview-panel h2 { font-size:20px; margin-bottom:14px; }:global(.theme-dark) .overview-panel,:global(.theme-dark) .stats div { background:#242125; border-color:#40383c; }
</style>
