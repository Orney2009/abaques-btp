// @vitest-environment jsdom
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { erreurHttp, simulerApi } from '@/services/__tests__/simulerApi'
import ConnexionView from '../ConnexionView.vue'

const appels = vi.fn()

function afficher() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', component: { template: '<p>Accueil</p>' } },
      { path: '/inscription', component: { template: '<p>Inscription</p>' } },
    ],
  })
  return render(ConnexionView, { global: { plugins: [createPinia(), router] } })
}

async function remplir(email: string, motDePasse: string) {
  await fireEvent.update(screen.getByLabelText('Email'), email)
  await fireEvent.update(screen.getByLabelText('Mot de passe'), motDePasse)
}

async function envoyer() {
  await fireEvent.click(screen.getByRole('button', { name: 'Se connecter' }))
}

function messages() {
  return screen.queryAllByRole('alert').map((alerte) => alerte.textContent)
}

beforeEach(() => {
  localStorage.clear()
  appels.mockReset()
  simulerApi((config) => {
    appels(config.url)
    return { access: 'a', refresh: 'r' }
  })
})

afterEach(cleanup)

describe('ConnexionView', () => {
  it('laisse la validation au formulaire plutôt qu’au navigateur', () => {
    const { container } = afficher()

    expect(container.querySelector('form')?.noValidate).toBe(true)
  })

  it("demande l'email en français, sous le champ, sans appeler l'API", async () => {
    afficher()

    await envoyer()

    const champ = screen.getByLabelText('Email')
    expect(messages()).toEqual(['Renseigne ton email.'])
    expect(champ.getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(champ)
    expect(appels).not.toHaveBeenCalled()
  })

  it('refuse un email mal formé', async () => {
    afficher()
    await remplir('orlando', 'secret')

    await envoyer()

    expect(messages()).toEqual(['Saisis une adresse email valide, par exemple toi@exemple.com.'])
    expect(appels).not.toHaveBeenCalled()
  })

  it('demande le mot de passe quand seul l’email est rempli', async () => {
    afficher()
    await remplir('toi@exemple.com', '')

    await envoyer()

    expect(messages()).toEqual(['Renseigne ton mot de passe.'])
    expect(document.activeElement).toBe(screen.getByLabelText('Mot de passe'))
  })

  it("retire le message dès que l'email change", async () => {
    afficher()
    await envoyer()

    await fireEvent.update(screen.getByLabelText('Email'), 't')

    expect(messages()).toEqual([])
    expect(screen.getByLabelText('Email').getAttribute('aria-invalid')).toBeNull()
  })

  it("n'affiche que le message du champ quand un refus de l'API précédait", async () => {
    simulerApi((config) => {
      throw erreurHttp(config, 401)
    })
    afficher()
    await remplir('toi@exemple.com', 'faux')
    await envoyer()
    expect(await screen.findByText('Email ou mot de passe incorrect.')).toBeTruthy()

    await remplir('', 'faux')
    await envoyer()

    expect(messages()).toEqual(['Renseigne ton email.'])
  })

  it("n'affiche qu'un message à la fois quand un autre champ devient invalide", async () => {
    afficher()
    await remplir('toi@exemple.com', '')
    await envoyer()

    await fireEvent.update(screen.getByLabelText('Email'), '')
    await envoyer()

    expect(messages()).toEqual(['Renseigne ton email.'])
    expect(screen.getByLabelText('Mot de passe').getAttribute('aria-invalid')).toBeNull()
  })

  it('se connecte quand les champs sont valides', async () => {
    afficher()
    await remplir('toi@exemple.com', 'secret')

    await envoyer()

    expect(appels).toHaveBeenCalledWith('/auth/token/')
  })
})
