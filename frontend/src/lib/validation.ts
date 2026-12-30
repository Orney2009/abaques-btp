// Plus strict que `type="email"` du navigateur, qui accepte « toi@exemple » : l'EmailValidator de Django
// le refuserait, faute de point dans le domaine. Seul `localhost`, qu'il accepte aussi, est refusé ici à tort :
// sans usage pour une inscription réelle.
const FORME_EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

/** Message à afficher sous un champ email, ou `''` si la saisie est acceptable. */
export function messageEmail(email: string) {
  const saisie = email.trim()
  if (!saisie) return 'Renseigne ton email.'
  if (!FORME_EMAIL.test(saisie)) return 'Saisis une adresse email valide, par exemple toi@exemple.com.'
  return ''
}
