/** Gestion du clavier : le focus suit la partie sans jamais être volé au joueur. */

import { useEffect, useRef, type KeyboardEvent as KeyPress, type RefObject } from 'react'

/**
 * Donne le focus à un élément qui apparaît, seulement si rien d'autre ne l'a. Au tout premier
 * affichage, le joueur n'a encore rien touché : aucun choix ne doit paraître présélectionné.
 */
export function useFocusWhenLost(target: RefObject<HTMLElement | null>, ready = true): void {
  useEffect(() => {
    const nobody = !document.activeElement || document.activeElement === document.body
    if (ready && nobody && navigator.userActivation.hasBeenActive) target.current?.focus({ preventScroll: true })
  }, [ready, target])
}

/** Vrai si la touche s'adresse à un autre bouton ou lien que `own` : on la lui laisse. */
export function isForAnotherControl(event: KeyboardEvent, own: HTMLElement | null = null): boolean {
  const control = event.target instanceof Element
    ? event.target.closest('button, a, input, summary') : null
  return control !== null && control !== own
}

const QUIET = 700 // millisecondes sans Espace ni Entrée avant qu'un choix au clavier compte

/**
 * Protège un choix contre les touches de lecture. Celui qui martèle Espace, ou le garde enfoncé,
 * pour passer un dialogue ne doit jamais jouer un tour : Espace et Entrée ne comptent qu'après un
 * court silence, ou dès que le joueur s'est déplacé avec Tab ou les flèches.
 * Retourne un gestionnaire `onKeyDown` à poser sur le groupe de boutons.
 */
export function useDeliberateKeys(): (event: KeyPress) => void {
  const lastPress = useRef(0)
  const armed = useRef(false)

  useEffect(() => {
    lastPress.current = performance.now()
    const navigate = (event: KeyboardEvent) => {
      if (event.key === 'Tab' || event.key.startsWith('Arrow')) armed.current = true
    }
    window.addEventListener('keydown', navigate)
    return () => window.removeEventListener('keydown', navigate)
  }, [])

  return (event) => {
    if (event.key !== ' ' && event.key !== 'Enter') return
    const isDeliberate = !event.repeat && (armed.current || event.timeStamp - lastPress.current > QUIET)
    lastPress.current = event.timeStamp
    if (!isDeliberate) event.preventDefault()
  }
}
