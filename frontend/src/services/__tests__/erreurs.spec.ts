import { AxiosError, AxiosHeaders } from 'axios'
import { describe, expect, it } from 'vitest'
import { messageErreurApi, messagesErreurApi } from '../erreurs'

function erreurApi(status: number, data: unknown) {
  const config = { headers: new AxiosHeaders() }
  return new AxiosError('Request failed', 'ERR_BAD_REQUEST', config, null, {
    status,
    statusText: '',
    headers: {},
    config,
    data,
  })
}

const REPLI = 'Une erreur est survenue.'

describe('messageErreurApi', () => {
  it("renvoie le message de l'enveloppe d'erreur", () => {
    const erreur = erreurApi(400, {
      error: { code: 'calcul_impossible', message: "φ' doit être compris entre 0° et 90° (exclu).", details: {} },
    })

    expect(messageErreurApi(erreur, REPLI)).toBe("φ' doit être compris entre 0° et 90° (exclu).")
  })

  it("renvoie le repli quand la réponse n'a pas d'enveloppe", () => {
    expect(messageErreurApi(erreurApi(502, '<html>Bad gateway</html>'), REPLI)).toBe(REPLI)
  })

  it("renvoie le repli pour une erreur sans réponse (réseau)", () => {
    expect(messageErreurApi(new AxiosError('Network Error', 'ERR_NETWORK'), REPLI)).toBe(REPLI)
    expect(messageErreurApi(new Error('boom'), REPLI)).toBe(REPLI)
  })
})

describe('messagesErreurApi', () => {
  it('liste les erreurs de chaque champ pour une erreur de validation', () => {
    const erreur = erreurApi(400, {
      error: {
        code: 'validation_error',
        message: 'Les données envoyées sont invalides.',
        details: {
          email: ['Saisissez une adresse e-mail valide.'],
          password: ['Ce champ est obligatoire.'],
        },
      },
    })

    expect(messagesErreurApi(erreur, REPLI)).toEqual([
      'Saisissez une adresse e-mail valide.',
      'Ce champ est obligatoire.',
    ])
  })

  it("se limite au message hors validation, même si details n'est pas vide", () => {
    const erreur = erreurApi(401, {
      error: {
        code: 'token_not_valid',
        message: 'Le jeton est invalide.',
        details: { messages: [{ token_class: 'AccessToken' }] },
      },
    })

    expect(messagesErreurApi(erreur, REPLI)).toEqual(['Le jeton est invalide.'])
  })

  it('renvoie le repli quand la réponse est inexploitable', () => {
    expect(messagesErreurApi(erreurApi(500, null), REPLI)).toEqual([REPLI])
  })
})
