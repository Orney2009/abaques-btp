// @vitest-environment jsdom
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { erreurHttp, simulerApi } from '@/services/__tests__/simulerApi'
import InscriptionView from '../InscriptionView.vue'

const appels = vi.fn()

function afficher() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', component: { template: '<p>Accueil</p>' } },
      { path: '/connexion', component: { template: '<p>Connexion</p>' } },
    ],
  })
  return render(InscriptionView, { global: { plugins: [createPinia(), router] } })
}

async function remplir(email: string, motDePasse: string, confirmation: string) {
  await fireEvent.update(screen.getByLabelText('Email'), email)
  await fireEvent.update(screen.getByLabelText('Mot de passe'), motDePasse)
  await fireEvent.update(screen.getByLabelText('Confirmer le mot de passe'), confirmation)
}

async function envoyer() {
  await fireEvent.click(screen.getByRole('button', { name: 'Créer mon compte' }))
}

function messages() {
  return screen.queryAllByRole('alert').map((alerte) => alerte.textContent?.trim())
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

describe('InscriptionView', () => {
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
    await remplir('toi@exemple', 'secret', 'secret')

    await envoyer()

    expect(messages()).toEqual(['Saisis une adresse email valide, par exemple toi@exemple.com.'])
  })

  it('demande le mot de passe puis sa confirmation', async () => {
    afficher()
    await remplir('toi@exemple.com', '', '')
    await envoyer()
    expect(messages()).toEqual(['Choisis un mot de passe.'])
    expect(document.activeElement).toBe(screen.getByLabelText('Mot de passe'))

    await fireEvent.update(screen.getByLabelText('Mot de passe'), 'secret')
    await envoyer()
    expect(messages()).toEqual(['Confirme ton mot de passe.'])
    expect(document.activeElement).toBe(screen.getByLabelText('Confirmer le mot de passe'))
  })

  it('signale sous la confirmation des mots de passe différents', async () => {
    afficher()
    await remplir('toi@exemple.com', 'secret', 'autre')

    await envoyer()

    const champ = screen.getByLabelText('Confirmer le mot de passe')
    expect(messages()).toEqual(['Les mots de passe ne correspondent pas.'])
    expect(champ.getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(champ)
    expect(appels).not.toHaveBeenCalled()
  })

  it("retire l'écart de confirmation dès que le mot de passe est corrigé", async () => {
    afficher()
    await remplir('toi@exemple.com', 'secret', 'autre')
    await envoyer()

    await fireEvent.update(screen.getByLabelText('Mot de passe'), 'autre')

    expect(messages()).toEqual([])
  })

  it("n'affiche que le message du champ quand un refus de l'API précédait", async () => {
    simulerApi((config) => {
      throw erreurHttp(config, 400, { error: { code: 'validation', message: 'Cet email est déjà utilisé.', details: {} } })
    })
    afficher()
    await remplir('toi@exemple.com', 'secret', 'secret')
    await envoyer()
    expect(await screen.findByText('Cet email est déjà utilisé.')).toBeTruthy()

    await fireEvent.update(screen.getByLabelText('Email'), '')
    await envoyer()

    expect(messages()).toEqual(['Renseigne ton email.'])
  })

  it("n'affiche qu'un message à la fois quand un autre champ devient invalide", async () => {
    afficher()
    await remplir('toi@exemple.com', 'secret', '')
    await envoyer()

    await fireEvent.update(screen.getByLabelText('Email'), '')
    await envoyer()

    expect(messages()).toEqual(['Renseigne ton email.'])
    expect(screen.getByLabelText('Confirmer le mot de passe').getAttribute('aria-invalid')).toBeNull()
  })

  it('crée le compte quand les champs sont valides', async () => {
    afficher()
    await remplir('toi@exemple.com', 'secret', 'secret')

    await envoyer()

    expect(appels).toHaveBeenCalledWith('/auth/register/')
  })
})
