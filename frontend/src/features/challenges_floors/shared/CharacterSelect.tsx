import { useEffect, useRef, useState } from 'react'
import { loadProfiles } from './api'
import { useFocusWhenLost } from './focus'
import { Portrait } from './Portrait'
import type { CharacterId, Profile } from './types'

interface Props {
  busy: boolean
  error: string | null
  onChoose: (who: CharacterId) => void
}

/** Écran d'accueil : quatre inconnus, un seul choix. */
export function CharacterSelect({ busy, error, onChoose }: Props) {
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
      <header>
        <h1>AXIOME</h1>
        <p>Quatre personnes. Une porte. Quelqu’un doit la tenir.</p>
      </header>
      {(error ?? failure) && <p className="error" role="alert">{error ?? failure}</p>}
      <div className="cast">
        {profiles.map((profile, index) => (
          <button key={profile.id} ref={index === 0 ? first : undefined} disabled={busy} onClick={() => onChoose(profile.id)}>
            <Portrait who={profile.id} />
            <strong>{profile.name}</strong>
            <em>{profile.role}</em>
            <span>{profile.pitch}</span>
            <small>{profile.power}</small>
          </button>
        ))}
      </div>
    </main>
  )
}
