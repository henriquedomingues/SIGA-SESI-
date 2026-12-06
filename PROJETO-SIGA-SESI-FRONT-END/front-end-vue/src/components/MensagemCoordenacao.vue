<script setup lang="ts">
import { ref } from 'vue'
import api from '@/services/api'
const props=defineProps<{ alunoId:number; alunoNome:string; entregaId?:number }>()
const open=ref(false), assunto=ref(''), mensagem=ref(''), loading=ref(false), erro=ref(''), sucesso=ref('')
async function enviar(){
 erro.value=''; sucesso.value=''
 if (!assunto.value.trim() || !mensagem.value.trim()) { erro.value='Preencha o assunto e a mensagem.'; return }
 loading.value=true
 try { await api.post('/api/professor/coordenacao/mensagens',{alunoId:props.alunoId,entregaId:props.entregaId || null,assunto:assunto.value,mensagem:mensagem.value}); sucesso.value='Mensagem enviada à coordenação.'; assunto.value=''; mensagem.value='' }
 catch { erro.value='Não foi possível enviar a mensagem.' } finally { loading.value=false }
}
</script>
<template>
<v-btn size="small" variant="tonal" color="error" prepend-icon="mdi-email-outline" @click="open=true">Coordenação</v-btn>
<v-dialog v-model="open" max-width="580"><v-card rounded="xl" class="pa-5"><v-card-title>Enviar à coordenação</v-card-title><v-card-subtitle>{{ alunoNome }}{{ entregaId ? ' · Referente à entrega' : '' }}</v-card-subtitle><v-card-text><v-alert v-if="erro" type="error" class="mb-3">{{ erro }}</v-alert><v-alert v-if="sucesso" type="success" class="mb-3">{{ sucesso }}</v-alert><v-text-field v-model="assunto" label="Assunto" maxlength="150" variant="outlined" /><v-textarea v-model="mensagem" label="Mensagem" maxlength="4000" variant="outlined" /></v-card-text><v-card-actions><v-spacer/><v-btn @click="open=false">Fechar</v-btn><v-btn color="error" variant="flat" :loading="loading" @click="enviar">Enviar</v-btn></v-card-actions></v-card></v-dialog>
</template>
