// @vitest-environment jsdom
import { AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { cleanup, render, screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'
import { api } from '@/services/api'
import ListeAbaquesView from '../ListeAbaquesView.vue'

const adapterOrigine = api.defaults.adapter

describe('ListeAbaquesView', () => {
  beforeEach(() => localStorage.clear())
  afterEach(() => {
    cleanup()
    api.defaults.adapter = adapterOrigine
  })

  it('affiche un message quand les catégories ne se chargent pas', async () => {
    api.defaults.adapter = async (config: InternalAxiosRequestConfig) => {
      if (config.url === '/categories/') throw new AxiosError('Network Error', AxiosError.ERR_NETWORK, config)
      return { data: [], status: 200, statusText: 'OK', headers: {}, config }
    }
    const router = createRouter({
      history: createMemoryHistory(),
      routes: [{ path: '/abaques', name: 'abaques', component: ListeAbaquesView }],
    })
    await router.push('/abaques')

    render(ListeAbaquesView, { global: { plugins: [createPinia(), router] } })

    expect(await screen.findByText('Impossible de charger les catégories pour le moment.')).toBeTruthy()
  })
})
