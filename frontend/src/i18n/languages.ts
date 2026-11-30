export const SUPPORTED_LANGUAGES = [
  { code: 'hi', nativeName: 'हिंदी', continueLabel: 'हिन्दी में आगे बढ़ें' },
  { code: 'te', nativeName: 'తెలుగు', continueLabel: 'తెలుగులో కొనసాగించండి' },
] as const

export const PLANNED_LANGUAGES = [
  'বাংলা',
  'मराठी',
  'தமிழ்',
  'ಕನ್ನಡ',
  'ગુજરાતી',
  'ਪੰਜਾਬੀ',
  'ଓଡ଼ିଆ',
  'മലയാളം',
  'অসমীয়া',
  'اردو',
] as const

export type SupportedLanguageCode = (typeof SUPPORTED_LANGUAGES)[number]['code']

export function isSupportedLanguage(code: string): code is SupportedLanguageCode {
  return SUPPORTED_LANGUAGES.some((language) => language.code === code)
}
