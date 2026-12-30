// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createPinia } from 'pinia'
import { cleanup, fireEvent, render, screen } from '@testing-library/vue'
import { AxiosError } from 'axios'
import { api } from '@/services/api'
import SignalementForm from '../SignalementForm.vue'

async function ouvrir() {
  render(SignalementForm, { global: { plugins: [createPinia()] } })
  await fireEvent.click(screen.getByRole('button', { name: 'Vous ne trouvez pas votre abaque ?' }))
}

afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
})

describe('SignalementForm', () => {
  it.each(['', '   '])("demande un message en français, sans appeler l'API, quand il est vide (%j)", async (texte) => {
    const post = vi.spyOn(api, 'post')
    await ouvrir()
    await fireEvent.update(screen.getByLabelText('Quel abaque manque-t-il ?'), texte)

    await fireEvent.click(screen.getByRole('button', { name: 'Envoyer' }))

    const champ = screen.getByLabelText('Quel abaque manque-t-il ?')
    expect(screen.getByRole('alert').textContent).toBe("Décris l'abaque qui manque.")
    expect(champ.getAttribute('aria-invalid')).toBe('true')
    expect(document.activeElement).toBe(champ)
    expect(post).not.toHaveBeenCalled()
  })

  it("retire le message dès que l'utilisateur écrit", async () => {
    await ouvrir()
    await fireEvent.click(screen.getByRole('button', { name: 'Envoyer' }))

    await fireEvent.update(screen.getByLabelText('Quel abaque manque-t-il ?'), 'Abaque de Caquot')

    expect(screen.queryByRole('alert')).toBeNull()
  })

  it('envoie le message saisi', async () => {
    const post = vi.spyOn(api, 'post').mockResolvedValue({ data: {} })
    await ouvrir()
    await fireEvent.update(screen.getByLabelText('Quel abaque manque-t-il ?'), 'Abaque de Caquot')

    await fireEvent.click(screen.getByRole('button', { name: 'Envoyer' }))

    expect(post).toHaveBeenCalledWith('/signalements/', { message: 'Abaque de Caquot' })
    expect(await screen.findByText('Merci, votre signalement a été transmis.')).toBeTruthy()
  })

  it("n'affiche que le message du champ quand une erreur de l'API précédait", async () => {
    vi.spyOn(api, 'post').mockRejectedValueOnce(new AxiosError('Bad Request', '400', undefined, null, { status: 400, data: { error: { code: 'validation', message: 'Refusé par l\'API.', details: {} } } } as never))
    await ouvrir()
    await fireEvent.update(screen.getByLabelText('Quel abaque manque-t-il ?'), 'Abaque de Caquot')
    await fireEvent.click(screen.getByRole('button', { name: 'Envoyer' }))
    expect((await screen.findByRole('alert')).textContent).toBe("Refusé par l'API.")

    await fireEvent.update(screen.getByLabelText('Quel abaque manque-t-il ?'), '')
    await fireEvent.click(screen.getByRole('button', { name: 'Envoyer' }))

    expect(screen.getAllByRole('alert').map((a) => a.textContent)).toEqual(["Décris l'abaque qui manque."])
  })
})
