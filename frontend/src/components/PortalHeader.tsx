import React from 'react'
import { BhimaVaaniLogo } from './BhimaVaaniLogo'
import { SUPPORTED_LANGUAGES } from '../i18n/languages'

interface PortalHeaderProps {
  selectedLang: string
  onSelectLang?: (code: string) => void
  sessionActive: boolean
  sessionId?: string
}

export function PortalHeader({
  selectedLang,
  onSelectLang,
  sessionActive,
  sessionId,
}: PortalHeaderProps) {
  const subtitle =
    selectedLang === 'hi'
      ? 'आवाज़-आधारित फसल नुकसान रिपोर्टिंग'
      : selectedLang === 'te'
      ? 'వాయిస్ ఆధారిత పంట నష్టం నివేదిక సేవ'
      : 'Voice-based Crop Loss Reporting'

  return (
    <header className="bg-white border-b-2 border-[#1b365d] sticky top-0 z-30">
      {/* Top public-service accent bar */}
      <div className="h-1 w-full bg-[#1f6e43]" aria-hidden="true" />

      <div className="max-w-5xl mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
        {/* Left: Logo + Application Name + Short Description */}
        <BhimaVaaniLogo size={40} showText subtitle={subtitle} className="min-w-0" />

        {/* Right: Non-interactive notice + Language Selection / Session Badge */}
        <div className="flex items-center gap-3 flex-wrap">
          <span
            className="text-[11px] text-gray-500 border border-gray-200 bg-gray-50 px-2 py-0.5 rounded select-none"
            aria-label="More languages coming soon"
          >
            More languages coming soon
          </span>

          {!sessionActive && onSelectLang ? (
            <div
              className="inline-flex rounded border border-gray-300 bg-gray-50 p-0.5"
              role="group"
              aria-label="Language selection"
            >
              {SUPPORTED_LANGUAGES.map((lang) => {
                const active = selectedLang === lang.code
                return (
                  <button
                    key={lang.code}
                    type="button"
                    onClick={() => onSelectLang(lang.code)}
                    aria-pressed={active}
                    lang={lang.code}
                    className={`px-3 py-1 text-xs sm:text-sm font-semibold rounded transition-colors ${
                      active
                        ? 'bg-[#1b365d] text-white'
                        : 'text-gray-700 hover:bg-gray-200'
                    }`}
                  >
                    {lang.nativeName}
                  </button>
                )
              })}
            </div>
          ) : (
            <div className="flex items-center gap-2 text-xs">
              <span
                className="bg-[#eaf4ee] text-[#1f6e43] border border-[#b7dfc6] px-2.5 py-0.5 rounded font-semibold"
                lang={selectedLang || undefined}
              >
                {selectedLang === 'hi' ? 'हिंदी' : 'తెలుగు'}
              </span>
              {sessionId && (
                <span className="text-gray-500 font-mono text-[11px]">
                  #{sessionId.slice(0, 8)}
                </span>
              )}
            </div>
          )}
        </div>
      </div>
    </header>
  )
}
