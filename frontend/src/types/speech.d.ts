// BhimaVaani — Web Speech API TypeScript declarations
// The Web Speech API is a browser-native API that is NOT fully covered by
// TypeScript's bundled DOM lib.  These declarations add the missing types so
// that strict TypeScript compilation succeeds without resorting to `any`.
//
// References:
//   https://wicg.github.io/speech-api/
//   https://developer.mozilla.org/en-US/docs/Web/API/Web_Speech_API

// ─── SpeechRecognitionAlternative ────────────────────────────────────────────

interface SpeechRecognitionAlternative {
  readonly transcript: string
  readonly confidence: number
}

// ─── SpeechRecognitionResult ─────────────────────────────────────────────────

interface SpeechRecognitionResult {
  readonly isFinal: boolean
  readonly length: number
  item(index: number): SpeechRecognitionAlternative
  [index: number]: SpeechRecognitionAlternative
}

// ─── SpeechRecognitionResultList ─────────────────────────────────────────────

interface SpeechRecognitionResultList {
  readonly length: number
  item(index: number): SpeechRecognitionResult
  [index: number]: SpeechRecognitionResult
}

// ─── SpeechRecognitionEvent ───────────────────────────────────────────────────

interface SpeechRecognitionEvent extends Event {
  readonly resultIndex: number
  readonly results: SpeechRecognitionResultList
}

// ─── SpeechRecognitionErrorCode ──────────────────────────────────────────────

type SpeechRecognitionErrorCode =
  | 'aborted'
  | 'audio-capture'
  | 'bad-grammar'
  | 'language-not-supported'
  | 'network'
  | 'no-speech'
  | 'not-allowed'
  | 'permission-denied'
  | 'service-not-allowed'
  | 'service-unavailable'

// ─── SpeechRecognitionErrorEvent ─────────────────────────────────────────────

interface SpeechRecognitionErrorEvent extends Event {
  readonly error: SpeechRecognitionErrorCode
  readonly message: string
}

// ─── SpeechRecognition (instance type) ───────────────────────────────────────

interface SpeechRecognition extends EventTarget {
  // Configuration properties
  lang: string
  continuous: boolean
  interimResults: boolean
  maxAlternatives: number
  grammars: SpeechGrammarList

  // Control methods
  start(): void
  stop(): void
  abort(): void

  // Event handlers
  onaudioend: ((this: SpeechRecognition, ev: Event) => void) | null
  onaudiostart: ((this: SpeechRecognition, ev: Event) => void) | null
  onend: ((this: SpeechRecognition, ev: Event) => void) | null
  onerror: ((this: SpeechRecognition, ev: SpeechRecognitionErrorEvent) => void) | null
  onnomatch: ((this: SpeechRecognition, ev: SpeechRecognitionEvent) => void) | null
  onresult: ((this: SpeechRecognition, ev: SpeechRecognitionEvent) => void) | null
  onsoundend: ((this: SpeechRecognition, ev: Event) => void) | null
  onsoundstart: ((this: SpeechRecognition, ev: Event) => void) | null
  onspeechend: ((this: SpeechRecognition, ev: Event) => void) | null
  onspeechstart: ((this: SpeechRecognition, ev: Event) => void) | null
  onstart: ((this: SpeechRecognition, ev: Event) => void) | null
}

// ─── SpeechRecognition (constructor type) ────────────────────────────────────

interface SpeechRecognitionConstructor {
  new (): SpeechRecognition
  readonly prototype: SpeechRecognition
}

// ─── SpeechGrammar ───────────────────────────────────────────────────────────

interface SpeechGrammar {
  src: string
  weight: number
}

interface SpeechGrammarList {
  readonly length: number
  item(index: number): SpeechGrammar
  addFromString(string: string, weight?: number): void
  addFromURI(src: string, weight?: number): void
  [index: number]: SpeechGrammar
}

// ─── Window augmentation ──────────────────────────────────────────────────────
// Extends the global Window interface so that
//   window.SpeechRecognition  (standard)
//   window.webkitSpeechRecognition  (Chrome/Safari prefix)
// are both typed without requiring `as any`.

interface Window {
  SpeechRecognition: SpeechRecognitionConstructor | undefined
  webkitSpeechRecognition: SpeechRecognitionConstructor | undefined
}
