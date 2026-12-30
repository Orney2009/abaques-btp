import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean
  }
}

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
      meta: { requiresAuth: true },
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'introuvable',
      component: () => import('../views/PageIntrouvableView.vue'),
    },
  ],
})

// Vue Historique protégée (DTS section 7.1) — redirige vers la connexion
// si l'utilisateur n'a pas de session.
router.beforeEach((to) => {
  if (to.meta.requiresAuth && !useAuthStore().estConnecte) {
    return { name: 'connexion' }
  }
})

export default router
