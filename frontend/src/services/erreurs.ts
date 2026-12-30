import { isAxiosError } from 'axios'

/** Enveloppe d'erreur de l'API, DTS §6.1. */
export interface ErreurApi {
  code: string
  message: string
  details: Record<string, unknown>
}

function lireEnveloppe(erreur: unknown): ErreurApi | null {
  if (!isAxiosError(erreur)) return null
  const enveloppe = (erreur.response?.data as { error?: ErreurApi } | null | undefined)?.error
  return enveloppe && typeof enveloppe.message === 'string' ? enveloppe : null
}

/** Message de l'erreur API à afficher, ou `repli` si la réponse n'en porte pas. */
export function messageErreurApi(erreur: unknown, repli: string): string {
  return lireEnveloppe(erreur)?.message || repli
}

/**
 * Pour une erreur de validation, un message par erreur de champ ; sinon le
 * message de l'erreur seul, ou `repli` si la réponse n'en porte pas.
 */
export function messagesErreurApi(erreur: unknown, repli: string): string[] {
  const enveloppe = lireEnveloppe(erreur)
  if (!enveloppe) return [repli]
  if (enveloppe.code === 'validation_error') {
    const messages = Object.values(enveloppe.details)
      .flat()
      .filter((message): message is string => typeof message === 'string')
    if (messages.length) return messages
  }
  return [enveloppe.message || repli]
}
