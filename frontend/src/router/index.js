import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', name: 'Home', component: () => import('../views/Home.vue') },
  { path: '/game', name: 'Game', component: () => import('../views/Game.vue') },
  { path: '/records', name: 'Records', component: () => import('../views/Records.vue') },
  { path: '/questions', name: 'Questions', component: () => import('../views/QuestionBank.vue') },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
