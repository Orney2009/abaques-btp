// @vitest-environment jsdom
import { createPinia } from 'pinia'
import { cleanup, render, screen, within } from '@testing-library/vue'
import { afterEach, describe, expect, it } from 'vitest'
import App from '@/App.vue'
import router from '../index'

describe('routeur', () => {
  afterEach(async () => {
    cleanup()
    await router.push('/')
  })

  it('affiche une page introuvable pour une adresse inconnue', async () => {
    await router.push('/page-inconnue')
    render(App, { global: { plugins: [createPinia(), router] } })

    const page = await screen.findByRole('main')
    within(page).getByRole('heading', { name: 'Page introuvable' })
    expect(within(page).getByRole('link', { name: /accueil/i }).getAttribute('href')).toBe('/')
    expect(within(page).getByRole('link', { name: /catalogue/i }).getAttribute('href')).toBe('/abaques')
  })
})
