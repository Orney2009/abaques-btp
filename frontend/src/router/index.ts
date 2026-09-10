import { createRouter, createWebHistory } from 'vue-router'

// Routes frontend — voir DTS section 7.1
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'accueil',
      component: () => import('../views/AccueilView.vue'),
    },
    {
      path: '/abaques',
      name: 'abaques',
      component: () => import('../views/ListeAbaquesView.vue'),
    },
    {
      path: '/abaques/:slug',
      name: 'abaque-detail',
      component: () => import('../views/DetailAbaqueView.vue'),
    },
    {
      path: '/connexion',
      name: 'connexion',
      component: () => import('../views/ConnexionView.vue'),
    },
    {
      path: '/inscription',
      name: 'inscription',
      component: () => import('../views/InscriptionView.vue'),
    },
    {
      path: '/historique',
      name: 'historique',
      component: () => import('../views/HistoriqueView.vue'),
    },
  ],
})

export default router
