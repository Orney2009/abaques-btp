import { ref, useTemplateRef, watch, type WatchSource } from 'vue'

/**
 * Message de validation d'un champ, remplaçant la bulle native du navigateur (en anglais selon sa langue).
 * `signaler` affiche le message et place le focus sur l'élément `ref="<cleRef>"` ; le message s'efface dès
 * qu'une des sources de `saisie` change, ou par `effacer` (à appeler sur chaque champ avant de revalider un
 * formulaire qui en a plusieurs). Le formulaire doit porter `novalidate`.
 */
export function useErreurChamp(saisie: WatchSource | WatchSource[], cleRef: string) {
  const erreur = ref('')
  const champ = useTemplateRef<HTMLElement>(cleRef)

  watch(saisie, () => (erreur.value = ''))

  function signaler(message: string) {
    erreur.value = message
    champ.value?.focus()
  }

  function effacer() {
    erreur.value = ''
  }

  return { erreur, signaler, effacer }
}
