<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { jwtDecode } from 'jwt-decode'
import api from '@/services/api'
import SigaLogo from '@/components/SigaLogo.vue'

type UserRole = 'Aluno' | 'Professor' | 'Coordenador'

type School = {
  id: number
  nome: string
}

type LoginPayload = {
  password: string
  tipoUser: string
  escolaId: number
  emailUser?: string
  cpfUser?: string
  rm?: string
}

type TokenPayload = {
  tipoUser: 'ALUNO' | 'PROFESSOR' | 'COORDENADOR'
}

type ApiError = {
  message?: string
  response?: {
    status?: number
    data?: {
      detail?: string
    }
  }
}

const router = useRouter()
const coordinatorLogin = useRoute().path === '/coordenacao/login'

const form = ref({
  login: '',
  senha: '',
  escola: null as number | null,
  tipoUser: (coordinatorLogin ? 'Coordenador' : 'Aluno') as UserRole,
})

const cargos: UserRole[] = ['Aluno', 'Professor']
const loading = ref(false)
const showPassword = ref(false)
const escolas = ref<School[]>([])

const errors = ref({
  login: '',
  senha: '',
  escola: '',
  geral: '',
})

const loginPlaceholder = computed(() =>
  form.value.tipoUser === 'Aluno' ? 'RM / Email / CPF' : 'Email / CPF',
)

const isFormValid = computed(() =>
  Boolean(form.value.login && form.value.senha && form.value.escola && form.value.tipoUser),
)

function isEmail(value: string) {
  return /\S+@\S+\.\S+/.test(value)
}

function isCPF(value: string) {
  const cpf = value.replace(/[^\d]+/g, '')
  return cpf.length === 11 && !/^(\d)\1+$/.test(cpf)
}

function isRM(value: string) {
  return /^\d{1,8}$/.test(value)
}

function parseLogin(login: string): Pick<LoginPayload, 'emailUser' | 'cpfUser' | 'rm'> {
  if (isEmail(login)) return { emailUser: login }
  if (isCPF(login)) return { cpfUser: login }
  if (form.value.tipoUser === 'Aluno' && isRM(login)) return { rm: login }

  throw new Error(
    form.value.tipoUser === 'Aluno'
      ? 'Digite um Email, CPF ou RM válido'
      : 'Digite um Email ou CPF válido',
  )
}

function resetErrors() {
  errors.value = {
    login: '',
    senha: '',
    escola: '',
    geral: '',
  }
}

function onCargoChange() {
  errors.value.login = ''
}

function goToRecover() {
  errors.value.geral = 'Recuperação de senha ainda não disponível'
}

watch(() => form.value.login, () => { errors.value.login = '' })
watch(() => form.value.senha, () => { errors.value.senha = '' })
watch(() => form.value.escola, () => { errors.value.escola = '' })

onMounted(async () => {
  try {
    const response = await api.get<School[]>('/escolas')
    escolas.value = response.data
  } catch (error) {
    console.error(error)
    errors.value.geral = 'Não foi possível carregar as escolas. Atualize a página para tentar novamente.'
  }
})

async function submit() {
  if (loading.value) return
  resetErrors()

  if (!form.value.login) {
    errors.value.login = 'Digite o login'
    return
  }

  if (!form.value.senha) {
    errors.value.senha = 'Digite a senha'
    return
  }

  if (!form.value.escola) {
    errors.value.escola = 'Selecione a escola'
    return
  }

  try {
    const payload: LoginPayload = {
      password: form.value.senha,
      tipoUser: form.value.tipoUser.toUpperCase(),
      escolaId: form.value.escola,
      ...parseLogin(form.value.login.trim()),
    }
    loading.value = true
    const response = await api.post<{ token: string }>('/auth/login', payload)
    const decoded = jwtDecode<TokenPayload>(response.data.token)
    const tipoUser = decoded.tipoUser

    localStorage.setItem('token', response.data.token)
    localStorage.setItem('tipoUser', tipoUser)

    if (tipoUser === 'ALUNO') {
      router.push('/aluno')
    } else if (tipoUser === 'PROFESSOR') {
      router.push('/professor')
    } else if (tipoUser === 'COORDENADOR') {
      router.push('/coordenacao')
    } else {
      router.push('/')
    }
  } catch (error) {
    const apiError = error as ApiError

    if (apiError.message && !apiError.response) {
      errors.value.login = apiError.message
      return
    }

    if (apiError.response?.status === 401 || apiError.response?.status === 400) {
      errors.value.geral = 'Usuário ou senha incorretos'
      return
    }

    errors.value.geral = apiError.response?.data?.detail || 'Erro ao fazer login'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="login-page">
    <section class="login-intro" :class="{ coordintro: coordinatorLogin }" aria-label="Bem-vindo ao SIGA SESI">
      <SigaLogo light />
      <div v-if="!coordinatorLogin" class="intro-copy">
        <span class="intro-pill"><span /> SEU ESPAÇO DE APRENDIZAGEM</span>
        <h1>A escola acontece <em>junto.</em></h1>
        <p>Um só lugar para acompanhar atividades, compartilhar avisos e manter todo mundo conectado.</p>
        <div class="intro-features">
          <div><v-icon icon="mdi-bell-ring-outline" /><span>Avisos em dia</span></div>
          <div><v-icon icon="mdi-book-open-variant-outline" /><span>Atividades por perto</span></div>
        </div>
      </div>
      <div v-else class="intro-copy"><span class="intro-pill">ÁREA DA COORDENAÇÃO</span><h1>Visão que <em>conecta.</em></h1></div><div class="intro-footer"><span>SIGA SESI</span><span>Educação que conecta.</span></div>
      <div class="intro-orbit orbit-one" aria-hidden="true" /><div class="intro-orbit orbit-two" aria-hidden="true" />
    </section>
    <section class="login-content">
      <div class="mobile-brand"><SigaLogo /></div>
      <form class="login-form" @submit.prevent="submit">
        <div class="form-heading"><span class="welcome-icon"><v-icon icon="mdi-hand-wave-outline" /></span><span>OLÁ, QUE BOM TER VOCÊ AQUI</span></div>
        <h2>Bem-vindo de volta<span>.</span></h2>
        <p class="form-description">Acesse sua conta para continuar sua jornada.</p>
        <label class="field-label" for="login-id">Seu acesso</label>
        <v-text-field id="login-id" v-model="form.login" :placeholder="loginPlaceholder" :error-messages="errors.login" prepend-inner-icon="mdi-account-outline" variant="outlined" density="comfortable" autocomplete="username" class="login-field" />
        <div class="label-row"><label class="field-label" for="login-password">Senha</label><button type="button" class="forgot" @click="goToRecover">Esqueceu a senha?</button></div>
        <v-text-field id="login-password" v-model="form.senha" placeholder="Digite sua senha" :type="showPassword ? 'text' : 'password'" :error-messages="errors.senha" prepend-inner-icon="mdi-lock-outline" :append-inner-icon="showPassword ? 'mdi-eye-off-outline' : 'mdi-eye-outline'" :aria-label="showPassword ? 'Senha visível' : 'Senha'" autocomplete="current-password" variant="outlined" density="comfortable" class="login-field" @click:append-inner="showPassword = !showPassword" />
        <div class="select-grid">
          <div><label class="field-label" for="login-school">Escola</label><v-select id="login-school" v-model="form.escola" :items="escolas" item-title="nome" item-value="id" placeholder="Selecione" :error-messages="errors.escola" variant="outlined" density="comfortable" /></div>
          <div v-if="!coordinatorLogin"><label class="field-label" for="login-role">Perfil</label><v-select id="login-role" v-model="form.tipoUser" :items="cargos" variant="outlined" density="comfortable" @update:model-value="onCargoChange" /></div>
        </div>
        <div v-if="errors.geral" class="login-error" role="alert"><v-icon icon="mdi-alert-circle-outline" size="19" /> {{ errors.geral }}</div>
        <v-btn type="submit" block size="large" class="btn-login" :loading="loading" :disabled="!isFormValid" append-icon="mdi-arrow-right">Entrar na plataforma</v-btn>
        <p class="form-footnote"><a v-if="!coordinatorLogin" href="/coordenacao/login">Acesso da coordenação</a><a v-else href="/">Voltar ao acesso principal</a></p><p class="form-footnote"><v-icon icon="mdi-shield-check-outline" size="17" /> Um espaço feito para aprender com segurança.</p>
      </form>
      <div class="login-bottom">SIGA SESI <span>·</span> Feito para conectar a educação</div>
    </section>
  </main>
</template>

<style scoped>
.login-page { min-height: 100vh; display: grid; grid-template-columns: minmax(420px, 1fr) minmax(480px, 1fr); background: #fff; color: #292329; font-family: Inter, system-ui, sans-serif; }
.coordintro { background: linear-gradient(145deg, #1d2947, #3b567e) !important; }
.login-intro { min-height: 100vh; position: relative; isolation: isolate; overflow: hidden; display: flex; flex-direction: column; padding: 44px clamp(36px, 5.5vw, 90px); background: linear-gradient(150deg, #b5132b 0%, #d51e35 54%, #ed4051 100%); color: white; }
.intro-copy { margin: auto 0; max-width: 570px; position: relative; z-index: 1; padding: 70px 0; }
.intro-pill { display: inline-flex; align-items: center; gap: 9px; padding: 9px 13px; border: 1px solid #ffffff45; border-radius: 50px; font-size: 10px; font-weight: 800; letter-spacing: .14em; background: #ffffff14; }
.intro-pill span { width: 7px; height: 7px; background: #ffd1d5; border-radius: 50%; }
.intro-copy h1 { margin: 28px 0 20px; font-size: clamp(48px, 5.1vw, 78px); letter-spacing: -.065em; line-height: 1.02; font-weight: 800; }
.intro-copy h1 em { color: #ffd4d7; font-style: normal; }
.intro-copy > p { max-width: 410px; color: #fffdfde0; font-size: 17px; line-height: 1.7; }
.intro-features { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 42px; }
.intro-features div { display: flex; align-items: center; gap: 10px; padding: 13px 16px; border: 1px solid #ffffff38; border-radius: 15px; background: #ffffff14; font-size: 13px; font-weight: 700; }
.intro-footer { display: flex; justify-content: space-between; gap: 16px; color: #ffffffb8; font-size: 11px; font-weight: 700; letter-spacing: .08em; }
.intro-orbit { position: absolute; border: 1px solid #ffffff24; border-radius: 50%; pointer-events: none; z-index: -1; }
.orbit-one { width: 570px; height: 570px; right: -290px; top: -130px; box-shadow: 0 0 0 85px #ffffff09, 0 0 0 170px #ffffff09; }
.orbit-two { width: 310px; height: 310px; left: -210px; bottom: -120px; box-shadow: 0 0 0 60px #ffffff09; }
.login-content { min-height: 100vh; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 48px; background: #fffdfd; }
.login-form { width: min(100%, 430px); margin: auto; }
.form-heading { display: flex; align-items: center; gap: 10px; color: #c51d32; font-size: 10px; font-weight: 800; letter-spacing: .12em; }
.welcome-icon { width: 38px; height: 38px; display: grid; place-items: center; border-radius: 12px; background: #fff0f1; }
.login-form h2 { margin-top: 25px; font-size: clamp(33px, 3vw, 45px); line-height: 1.1; font-weight: 800; letter-spacing: -.05em; }
.login-form h2 span { color: #d51e35; }
.form-description { color: #81787d; margin: 12px 0 32px; font-size: 15px; }
.field-label { display: block; margin: 0 0 8px; font-size: 12px; font-weight: 800; color: #4f454b; }
.label-row { display: flex; justify-content: space-between; gap: 10px; }
.forgot { color: #c7192d; font-size: 12px; font-weight: 700; cursor: pointer; }
.forgot:hover { text-decoration: underline; }
.select-grid { display: grid; grid-template-columns: 1.35fr 1fr; gap: 14px; }
.login-form :deep(.v-field) { border-radius: 12px; background: #fff; }
.login-form :deep(.v-field__outline) { color: #d6ced0; }
.login-form :deep(.v-field--focused .v-field__outline) { color: #c7192d; }
.login-error { display: flex; gap: 8px; align-items: center; margin: 3px 0 15px; padding: 12px; border-radius: 12px; background: #fff0f1; color: #a8142b; font-size: 13px; }
.btn-login { height: 54px !important; margin-top: 10px; border-radius: 13px !important; background: #c7192d !important; color: white !important; font-weight: 800; letter-spacing: 0; text-transform: none; box-shadow: 0 10px 24px #c7192d36; }
.form-footnote { display: flex; align-items: center; justify-content: center; gap: 7px; margin-top: 22px; color: #968d91; font-size: 12px; }
.login-bottom { color: #a99fa3; font-size: 11px; font-weight: 600; }.login-bottom span { color: #d51e35; padding: 0 5px; }
.mobile-brand { display: none; }
@media (max-width: 900px) { .login-page { display: block; }.coordintro { background: linear-gradient(145deg, #1d2947, #3b567e) !important; }
.login-intro { display: none; }.login-content { min-height: 100vh; padding: 30px 24px; }.mobile-brand { display: block; align-self: flex-start; }.login-form { padding: 50px 0; } }
@media (max-width: 400px) { .select-grid { grid-template-columns: 1fr; gap: 0; } }
</style>
