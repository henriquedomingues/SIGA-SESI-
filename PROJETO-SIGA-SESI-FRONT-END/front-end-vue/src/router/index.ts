import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { jwtDecode } from 'jwt-decode'

type UserRole = 'ALUNO' | 'PROFESSOR' | 'COORDENADOR'

type TokenPayload = {
  exp?: number
}

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: () => import('../views/LoginView.vue')
  },
  { path: '/coordenacao/login', component: () => import('../views/LoginView.vue') },
  { path: '/coordenacao', component: () => import('../views/viewsCoordenacao/CoordenacaoView.vue'), meta: { requiresAuth: true, role: 'COORDENADOR' } },
  {
    path: '/aluno',
    component: () => import('../views/viewsAlunos/NotificacoesView.vue'),
    meta: { requiresAuth: true, role: 'ALUNO' }
  },
  { path: '/aluno/rendimento', component: () => import('../views/viewsAlunos/RendimentoView.vue'), meta: { requiresAuth: true, role: 'ALUNO' } },
  {
    path: '/professor',
    component: () => import('../views/ProfessorView.vue'),
    meta: { requiresAuth: true, role: 'PROFESSOR' }
  },
  { path: '/professor/mensagens', component: () => import('../views/viewsProfessores/MensagensView.vue'), meta: { requiresAuth: true, role: 'PROFESSOR' } },
  { path: '/visao-geral', component: () => import('../views/viewsProfessores/VisaoGeral.vue'), meta: { requiresAuth: true, role: 'PROFESSOR' } },
  {
    path: '/centraldecomando',
    component: () => import('../views/viewsProfessores/CentralDeComando.vue'),
    meta: { requiresAuth: true, role: 'PROFESSOR' }
  },
  {
    path: '/centraldecomando/salas/:idSala',
    name: 'sala-de-aula',
    component: () => import('../views/viewsProfessores/SalaDeAula.vue'),
    meta: { requiresAuth: true, role: 'PROFESSOR' }
  },
  {
    path: '/centraldecomando/salas/:idSala/atividades/:idAtividade',
    name: 'visualizar-tarefa',
    component: () => import('../views/viewsProfessores/VisualizarTarefa.vue'),
    meta: { requiresAuth: true, role: 'PROFESSOR' }
  },
  {
    path: '/centraldecomando/salas/:idSala/notificacoes/:idNotificacao',
    name: 'visualizar-notificacao',
    component: () => import('../views/viewsProfessores/VisualizarNotificacao.vue'),
    meta: { requiresAuth: true, role: 'PROFESSOR' }
  },
  {
    path: '/centraldecomando/salas/:idSala/atividades/:idAtividade/entregas/:idEntrega',
    name: 'detalhes-entrega',
    component: () => import('../views/viewsProfessores/DetalhesEntrega.vue'),
    meta: { requiresAuth: true, role: 'PROFESSOR' }
  }

]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const tipoUser = localStorage.getItem('tipoUser') as UserRole | null

  if (to.meta.requiresAuth) {
    if (!token) return next('/')

    try {
      const decoded = jwtDecode<TokenPayload>(token)
      const now = Math.floor(Date.now() / 1000)

      if (decoded.exp && decoded.exp < now) {
        localStorage.removeItem('token')
        localStorage.removeItem('tipoUser')
        return next('/')
      }

      if (to.meta.role && to.meta.role !== tipoUser) {
        return next('/')
      }
    } catch (err) {
      localStorage.removeItem('token')
      localStorage.removeItem('tipoUser')
      return next('/')
    }
  }

  next()
})

export default router
