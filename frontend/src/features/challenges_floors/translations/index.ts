/**
 * Versions anglaise et arabe des phrases écrites dans la page.
 *
 * Chaque ligne donne la phrase française, exactement comme dans le code, puis l'anglais et
 * l'arabe. Les phrases du serveur ont leurs propres fichiers, dans le dossier `translations`
 * du serveur. Pour ajouter un étage, on ajoute son fichier ici.
 */

import { COMMON } from './common'
import { FLOOR_ONE } from './floor_01'
import { FLOOR_TWO } from './floor_02'
import { FLOOR_FIVE } from './floor_05'
import { FLOOR_SIX } from './floor_06'
import { FLOOR_SEVEN } from './floor_07'
import { FLOOR_EIGHT } from './floor_08'
import { SOCIAL } from './social'

export const DICTIONARIES = [COMMON, FLOOR_ONE, FLOOR_TWO, FLOOR_FIVE, FLOOR_SIX, FLOOR_SEVEN, FLOOR_EIGHT, SOCIAL]
