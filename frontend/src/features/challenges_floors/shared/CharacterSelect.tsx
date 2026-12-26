import { useEffect, useRef, useState } from 'react'
import { loadProfiles } from './api'
import { useFocusWhenLost } from './focus'
import { LanguageSwitch } from './LanguageSwitch'
import { useSay } from './language'
import { Portrait } from './Portrait'
import type { CharacterId, Profile } from './types'

interface Props {
  busy: boolean
  error: string | null
  onChoose: (who: CharacterId) => void
}

/** Écran d'accueil : quatre inconnus, un seul choix. */
export function CharacterSelect({ busy, error, onChoose }: Props) {
  const say = useSay()
  const [profiles, setProfiles] = useState<Profile[]>([])
  const [failure, setFailure] = useState<string | null>(null)
  const first = useRef<HTMLButtonElement>(null)
  useFocusWhenLost(first, profiles.length > 0)

  useEffect(() => {
    let active = true
    loadProfiles()
      .then((list) => { if (active) setProfiles(list) })
      .catch((reason: Error) => { if (active) setFailure(reason.message) })
    return () => { active = false }
  }, [])

  return (
    <main className="select">
      <div className="tools"><LanguageSwitch /></div>
      <header>
        <h1>AXIOME</h1>
        <p>{say('Quatre personnes. Une porte. Quelqu’un doit la tenir.')}</p>
      </header>
      {(error ?? failure) && <p className="error" role="alert">{say(error ?? failure ?? '')}</p>}
      <div className="cast">
        {profiles.map((profile, index) => (
          <button key={profile.id} ref={index === 0 ? first : undefined} disabled={busy} onClick={() => onChoose(profile.id)}>
            <Portrait who={profile.id} />
            <strong>{say(profile.name)}</strong>
            <em>{say(profile.role)}</em>
            <span>{say(profile.pitch)}</span>
            <small>{say(profile.power)}</small>
          </button>
        ))}
      </div>
    </main>
  )
}
