/**
 * Sons fabriqués en direct par le navigateur (Web Audio) : aucun fichier, aucune licence.
 * Le son démarre au premier clic, comme l'exigent les navigateurs.
 */

let context: AudioContext | null = null
let master: GainNode | null = null
let drone: GainNode | null = null
let clock: number | undefined
let muted = false

/** Prépare le son et lance l'ambiance : bourdon grave et horloge arrêtée qui bat. */
export function startAudio(): void {
  if (context) {
    void context.resume()
    return
  }
  context = new AudioContext()
  master = context.createGain()
  master.gain.value = muted ? 0 : 0.55
  master.connect(context.destination)

  drone = context.createGain()
  drone.gain.value = 0.05
  const filter = context.createBiquadFilter()
  filter.type = 'lowpass'
  filter.frequency.value = 190
  drone.connect(filter).connect(master)
  for (const frequency of [55, 55.4, 82.5]) {
    const oscillator = context.createOscillator()
    oscillator.type = 'sawtooth'
    oscillator.frequency.value = frequency
    oscillator.connect(drone)
    oscillator.start()
  }
  setClock(false)
}

export function setMuted(value: boolean): void {
  muted = value
  if (master && context) master.gain.setTargetAtTime(value ? 0 : 0.55, context.currentTime, 0.05)
}

export const isMuted = () => muted

/** Dans le noir, le bourdon se tait et l'horloge devient plus présente. */
export function setClock(dark: boolean): void {
  if (!context || !drone) return
  drone.gain.setTargetAtTime(dark ? 0.012 : 0.05, context.currentTime, 0.4)
  window.clearInterval(clock)
  let high = false
  clock = window.setInterval(() => {
    high = !high
    tone(high ? 1500 : 1150, 0.03, dark ? 0.16 : 0.025, 'square')
  }, 1000)
}

/** Arrête l'horloge quand on quitte la partie. */
export function stopAudio(): void {
  window.clearInterval(clock)
  void context?.close()
  context = master = drone = null
}

function tone(
  frequency: number, duration: number, volume: number,
  type: OscillatorType = 'sine', delay = 0, end = frequency,
): void {
  if (!context || !master) return
  const at = context.currentTime + delay
  const oscillator = context.createOscillator()
  const gain = context.createGain()
  oscillator.type = type
  oscillator.frequency.setValueAtTime(frequency, at)
  oscillator.frequency.exponentialRampToValueAtTime(end, at + duration)
  gain.gain.setValueAtTime(volume, at)
  gain.gain.exponentialRampToValueAtTime(0.0001, at + duration)
  oscillator.connect(gain).connect(master)
  oscillator.start(at)
  oscillator.stop(at + duration)
}

function noise(duration: number, volume: number, cutoff: number, delay = 0): void {
  if (!context || !master) return
  const at = context.currentTime + delay
  const buffer = context.createBuffer(1, context.sampleRate * duration, context.sampleRate)
  const samples = buffer.getChannelData(0)
  for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1
  const source = context.createBufferSource()
  source.buffer = buffer
  const filter = context.createBiquadFilter()
  filter.type = 'lowpass'
  filter.frequency.value = cutoff
  const gain = context.createGain()
  gain.gain.setValueAtTime(volume, at)
  gain.gain.exponentialRampToValueAtTime(0.0001, at + duration)
  source.connect(filter).connect(gain).connect(master)
  source.start(at)
}

export const sounds = {
  step: () => noise(0.07, 0.1, 520),
  letter: () => tone(420, 0.025, 0.018, 'triangle'),
  click: () => tone(640, 0.05, 0.07, 'triangle'),
  gain: () => { tone(660, 0.16, 0.12); tone(990, 0.28, 0.1, 'sine', 0.09) },
  loss: () => { tone(240, 0.24, 0.14, 'triangle', 0, 130) },
  whisper: () => { noise(0.35, 0.07, 3200); noise(0.4, 0.06, 2600, 0.4) },
  locker: () => { noise(0.09, 0.3, 1400); tone(190, 0.25, 0.12, 'square', 0.05, 90) },
  smash: () => { noise(0.4, 0.55, 900); tone(80, 0.4, 0.4, 'sine', 0, 35) },
  insert: () => { tone(880, 0.09, 0.09, 'square'); tone(320, 0.2, 0.12, 'square', 0.08) },
  reject: () => { tone(170, 0.16, 0.14, 'square'); tone(150, 0.26, 0.14, 'square', 0.18) },
  lever: () => { noise(0.14, 0.4, 1100); tone(120, 0.3, 0.2, 'sawtooth', 0.04, 60) },
  door: () => { noise(1.1, 0.34, 260); tone(52, 1.1, 0.3, 'sine', 0, 40) },
  slam: () => { noise(0.6, 0.8, 420); tone(62, 0.8, 0.6, 'sine', 0, 28) },
  knock: () => [0, 0.45, 0.9].forEach((delay) => {
    tone(150, 0.14, 0.4, 'triangle', delay, 80)
    noise(0.05, 0.22, 1500, delay)
  }),
  dark: () => tone(300, 1.4, 0.2, 'sine', 0, 42),
  light: () => { noise(0.5, 0.08, 2400); tone(330, 0.8, 0.07, 'sine', 0.1, 440) },
  paper: () => { noise(0.12, 0.12, 4200); noise(0.1, 0.08, 3000, 0.1) },
  shred: () => { for (let i = 0; i < 9; i++) noise(0.12, 0.3, 1200 + (i % 3) * 500, i * 0.1) },
  descent: () => { tone(140, 3, 0.25, 'sawtooth', 0, 36); noise(2.8, 0.2, 200) },
  reveal: () => [220, 330, 415, 660].forEach((f, i) => tone(f, 2.4, 0.06, 'sine', i * 0.16)),
  /** Mêmes pas, que quelqu'un revienne ou non : le son ne doit rien révéler. */
  footstepsBehindDoor: () => {
    for (let i = 0; i < 6; i++) noise(0.09, 0.05 + i * 0.022, 340, i * 0.42)
  },
}
