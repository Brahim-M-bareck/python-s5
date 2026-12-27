import { LANGUAGES, setLanguage, useLanguage } from './language'

/** Boutons de langue, en haut de tous les écrans. Chaque langue porte son propre nom. */
export function LanguageSwitch() {
  const chosen = useLanguage()
  return (
    <div className="languages" role="group" aria-label="العربية, Français, English">
      {LANGUAGES.map(({ id, name, short }) => (
        <button
          key={id} lang={id} title={name} aria-label={name} aria-pressed={id === chosen}
          onClick={(event) => {
            setLanguage(id)
            // Après un clic de souris, Espace doit continuer le dialogue, pas rappuyer ici.
            if (event.detail > 0) event.currentTarget.blur()
          }}
        >
          <span className="long">{name}</span><span className="short">{short}</span>
        </button>
      ))}
    </div>
  )
}
