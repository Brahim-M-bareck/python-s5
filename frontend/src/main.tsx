/** Point d'entrée de la page : affiche le jeu. */

import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { Game } from './features/challenges_floors/Game'
import { applyLanguage } from './features/challenges_floors/shared/language'

applyLanguage()
createRoot(document.getElementById('root')!).render(<StrictMode><Game /></StrictMode>)
