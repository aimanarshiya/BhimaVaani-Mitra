import React from 'react'

interface LogoProps {
  size?: number
  className?: string
  showText?: boolean
  subtitle?: string
}

export function BhimaVaaniLogo({
  size = 44,
  className = '',
  showText = false,
  subtitle = 'Voice-based Crop Loss Reporting',
}: LogoProps) {
  return (
    <div className={`inline-flex items-center gap-2.5 ${className}`}>
      <img
        src="/images/bhimavaani-icon.jpg"
        alt="BhimaVaani Mitra"
        width={size}
        height={size}
        style={{ width: size, height: size }}
        className="rounded-md object-cover object-top border border-gray-200 flex-shrink-0"
      />

      {showText && (
        <div className="min-w-0">
          <div className="text-base sm:text-lg font-bold leading-tight tracking-tight">
            <span className="text-[#1B365D]">BhimaVaani</span>{' '}
            <span className="text-[#1F6E43]">Mitra</span>
          </div>
          {subtitle && (
            <div className="text-xs text-gray-600 truncate">{subtitle}</div>
          )}
        </div>
      )}
    </div>
  )
}
