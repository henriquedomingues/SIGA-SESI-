<script setup lang="ts">
import { ref, watch, onBeforeUnmount } from 'vue'
import api from '@/services/api'

type Profile = { nome: string; cpf: string; email: string; perfil: string; escola: string | null; turma: string | null; rm: string | null; anoLetivo: number | null; telefone: string | null; endereco: string | null; temFoto: boolean }
const props = defineProps<{ modelValue: boolean; isDark: boolean }>()
const emit = defineEmits<{ 'update:modelValue': [boolean]; 'photo-change': [string]; logout: [] }>()
const profile = ref<Profile | null>(null)
const telefone = ref('')
const endereco = ref('')
const photoUrl = ref('')
const busy = ref(false)
const loading = ref(false)
const message = ref('')
const error = ref('')
const input = ref<HTMLInputElement | null>(null)
const senhaAtual = ref(''), novaSenha = ref(''), confirmarSenha = ref('')

async function loadPhoto() {
  try {
    const response = await api.get('/api/perfil/foto', { responseType: 'blob' })
    if (photoUrl.value) URL.revokeObjectURL(photoUrl.value)
    photoUrl.value = URL.createObjectURL(response.data)
    emit('photo-change', photoUrl.value)
  } catch { /* Sem foto cadastrada. */ }
}
async function loadProfile() {
  loading.value = true
  error.value = ''
  message.value = ''
  try {
    const response = await api.get<Profile>('/api/perfil')
    profile.value = response.data
    telefone.value = response.data.telefone || ''
    endereco.value = response.data.endereco || ''
    if (response.data.temFoto) await loadPhoto()
  } catch { error.value = 'Não foi possível carregar seu perfil. Tente novamente.' }
  finally { loading.value = false }
}
watch(() => props.modelValue, open => { if (open) loadProfile() })
onBeforeUnmount(() => { if (photoUrl.value) URL.revokeObjectURL(photoUrl.value) })
async function save() {
  busy.value = true
  error.value = ''
  message.value = ''
  try {
    const response = await api.put<Profile>('/api/perfil', { telefone: telefone.value, endereco: endereco.value })
    profile.value = response.data
    message.value = 'Informações atualizadas com sucesso.'
  } catch { error.value = 'Não foi possível salvar as informações. Tente novamente.' }
  finally { busy.value = false }
}
async function savePassword() {
 error.value=''; message.value=''
 if (novaSenha.value.length < 8 || novaSenha.value !== confirmarSenha.value) { error.value='A nova senha precisa ter pelo menos 8 caracteres e coincidir com a confirmação.'; return }
 busy.value=true
 try { await api.put('/api/perfil/senha',{atual:senhaAtual.value,nova:novaSenha.value}); senhaAtual.value='';novaSenha.value='';confirmarSenha.value='';message.value='Senha atualizada com sucesso.' }
 catch (e:any) { error.value=e.response?.data?.detail || 'Não foi possível atualizar a senha.' }
 finally { busy.value=false }
}
async function changePhoto(event: Event) {
  const element = event.target as HTMLInputElement
  const file = element.files?.[0]
  if (!file) return
  error.value = ''
  message.value = ''
  if (!['image/jpeg', 'image/png', 'image/webp'].includes(file.type) || file.size > 2 * 1024 * 1024) {
    error.value = 'Escolha uma imagem JPG, PNG ou WebP de até 2 MB.'
    element.value = ''
    return
  }
  busy.value = true
  try {
    const data = new FormData()
    data.append('arquivo', file)
    await api.put('/api/perfil/foto', data)
    await loadPhoto()
    message.value = 'Foto atualizada com sucesso.'
  } catch { error.value = 'Não foi possível atualizar a foto. Tente novamente.' }
  finally { busy.value = false; element.value = '' }
}
</script>

<template>
  <v-dialog :model-value="modelValue" max-width="700" scrollable @update:model-value="emit('update:modelValue', $event)">
    <v-card class="profile-dialog" :class="{ 'profile-dialog--dark': isDark }" rounded="xl">
      <div class="profile-header">
        <div><span class="profile-kicker">MINHA CONTA</span><h2>Meu perfil<span>.</span></h2><p>Suas informações em um só lugar.</p></div>
        <v-btn icon="mdi-close" variant="text" aria-label="Fechar perfil" @click="emit('update:modelValue', false)" />
      </div>
      <v-card-text class="profile-body">
        <div v-if="loading" class="profile-loading"><v-progress-circular indeterminate color="error" size="28" /> Carregando perfil...</div>
        <template v-else-if="profile">
          <div class="profile-person">
            <v-avatar size="76" color="error"><v-img v-if="photoUrl" :src="photoUrl" alt="Sua foto de perfil" /><v-icon v-else icon="mdi-account-outline" size="40" /></v-avatar>
            <div class="profile-person-info"><strong>{{ profile.nome }}</strong><span>{{ profile.turma || (profile.perfil === 'PROFESSOR' ? 'Professor' : profile.perfil === 'COORDENADOR' ? 'Coordenação' : 'Aluno') }} · {{ profile.escola || 'Escola não informada' }}</span><button type="button" class="photo-button" :disabled="busy" @click="input?.click()"><v-icon icon="mdi-camera-outline" size="16" /> Alterar foto</button><input ref="input" type="file" accept="image/png,image/jpeg,image/webp" hidden @change="changePhoto"></div>
          </div>
          <p class="profile-section">DADOS CADASTRAIS <span>· Somente leitura</span></p>
          <div class="profile-grid profile-readonly">
            <v-text-field :model-value="profile.nome" label="Nome completo" variant="outlined" readonly hide-details />
            <v-text-field :model-value="profile.cpf" label="CPF" variant="outlined" readonly hide-details />
            <v-text-field :model-value="profile.email" label="E-mail" variant="outlined" readonly hide-details />
            <v-text-field :model-value="profile.perfil" label="Perfil" variant="outlined" readonly hide-details />
            <v-text-field :model-value="profile.escola || '—'" label="Escola" variant="outlined" readonly hide-details />
            <v-text-field :model-value="profile.turma || '—'" label="Turma" variant="outlined" readonly hide-details />
            <v-text-field :model-value="profile.rm || '—'" label="Matrícula (RM)" variant="outlined" readonly hide-details />
            <v-text-field :model-value="profile.anoLetivo || '—'" label="Ano letivo" variant="outlined" readonly hide-details />
          </div>
          <p class="profile-section">CONTATO <span>· Você pode editar</span></p>
          <div class="profile-grid"><v-text-field v-model="telefone" label="Telefone" placeholder="(00) 00000-0000" maxlength="20" variant="outlined" hide-details /><v-text-field v-model="endereco" label="Endereço" placeholder="Rua, número, bairro e cidade" maxlength="255" variant="outlined" hide-details /></div>
          <p class="profile-section">SEGURANÇA <span>· Alterar senha</span></p>
          <div class="profile-grid"><v-text-field v-model="senhaAtual" label="Senha atual" type="password" autocomplete="current-password" variant="outlined" hide-details /><v-text-field v-model="novaSenha" label="Nova senha" type="password" autocomplete="new-password" variant="outlined" hide-details /><v-text-field v-model="confirmarSenha" label="Confirmar nova senha" type="password" autocomplete="new-password" variant="outlined" hide-details /><v-btn variant="tonal" :loading="busy" @click="savePassword">Atualizar senha</v-btn></div>
        </template>
        <v-alert v-if="error" type="error" variant="tonal" class="mt-4" density="compact">{{ error }}<template v-if="!profile" #append><v-btn variant="text" @click="loadProfile">Tentar novamente</v-btn></template></v-alert>
        <v-alert v-if="message" type="success" variant="tonal" class="mt-4" density="compact">{{ message }}</v-alert>
      </v-card-text>
      <div class="profile-actions"><v-btn variant="text" prepend-icon="mdi-logout" @click="emit('logout')">Sair da conta</v-btn><v-spacer /><v-btn variant="text" @click="emit('update:modelValue', false)">Fechar</v-btn><v-btn color="error" variant="flat" :loading="busy" :disabled="!profile || loading" @click="save">Salvar alterações</v-btn></div>
    </v-card>
  </v-dialog>
</template>

<style scoped>
.profile-dialog { background: #fff; color: #292329; }.profile-dialog--dark { background: #242125; color: #f5eff1; }
.profile-header { display:flex; justify-content:space-between; align-items:flex-start; padding:28px 30px 18px; }.profile-kicker,.profile-section { color:#c7192d; font-size:10px; font-weight:800; letter-spacing:.13em; }.profile-header h2 { font-size:29px; font-weight:800; letter-spacing:-.04em; }.profile-header h2 span { color:#c7192d; }.profile-header p { color:#8a7f83; font-size:13px; }.profile-body { padding: 0 30px 25px !important; }.profile-loading { display:flex; align-items:center; gap:12px; padding:30px 0; }.profile-person { display:flex; align-items:center; gap:18px; padding:18px; background:#fff4f5; border-radius:18px; }.profile-dialog--dark .profile-person { background:#34262b; }.profile-person-info { display:flex; flex-direction:column; gap:3px; min-width:0; }.profile-person-info strong { font-size:17px; }.profile-person-info span { color:#8a7f83; font-size:12px; }.photo-button { background: transparent; display:flex; align-items:center; gap:5px; color:#c7192d; font-size:12px; font-weight:700; text-align:left; margin-top:5px; }.profile-dialog--dark .photo-button { color:#ff9baa; }.profile-section { margin:23px 0 12px; }.profile-section span { color:#9c9296; font-weight:600; letter-spacing:0; }.profile-grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; }.profile-grid :deep(.v-field) { border-radius:12px; }.profile-readonly :deep(.v-field) { background: #eeeeef !important; color: #5f6063; }.profile-dialog--dark .profile-readonly :deep(.v-field) { background: #39373b !important; color: #e1dade; }.profile-actions { display:flex; gap:8px; align-items:center; padding:16px 25px; border-top:1px solid #c3b8bc55; }.profile-actions :deep(.v-btn) { border-radius:10px; text-transform:none; letter-spacing:0; }.profile-dialog--dark .profile-header p,.profile-dialog--dark .profile-person-info span { color:#c0afb5; }
@media(max-width:600px) { .profile-header { padding:20px; }.profile-body { padding:0 20px 20px !important; }.profile-grid { grid-template-columns:1fr; }.profile-actions { padding:12px; gap:0; }.profile-actions :deep(.v-btn) { font-size:11px; padding-inline:8px; } }
</style>
