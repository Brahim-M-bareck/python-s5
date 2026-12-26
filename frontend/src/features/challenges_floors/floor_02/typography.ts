/** Typographie française des textes de l'étage 2 écrits dans le navigateur. */

const NO_BREAK = '\u00a0'

/**
 * Rend insécable l'espace avant « ? ! : ; » et à l'intérieur des guillemets : le signe ne
 * passe jamais seul à la ligne. Le serveur fait de même pour ses textes (`common/text.py`).
 */
export const typeset = (text: string): string =>
  text.replace(/ ([?!:;»])/g, `${NO_BREAK}$1`).replace(/« /g, `«${NO_BREAK}`)
