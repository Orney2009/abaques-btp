import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import * as Sentry from '@sentry/vue'

import App from './App.vue'
import router from './router'

const app = createApp(App)

// Sentry — capture des erreurs frontend, best effort (DTS section 8.1).
// Désactivé si aucun DSN n'est fourni (ex. développement local).
if (import.meta.env.VITE_SENTRY_DSN) {
  Sentry.init({
    app,
    dsn: import.meta.env.VITE_SENTRY_DSN,
    integrations: [Sentry.browserTracingIntegration({ router })],
    tracesSampleRate: 0,
  })
}

app.use(createPinia())
app.use(router)

app.mount('#app')
