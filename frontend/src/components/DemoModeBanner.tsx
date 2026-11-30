// BhimaVaani — DemoModeBanner component
// Always visible when is_demo = true. Never hidden.

import React from 'react'
import te from '../i18n/te'

export function DemoModeBanner({ isDemo }: { isDemo: boolean }) {
  if (!isDemo) return null
  return (
    <div className="bg-blue-50 border-b border-blue-200 px-4 py-2 text-center">
      <span className="text-blue-700 text-sm font-medium telugu-text">{te.demoBanner}</span>
    </div>
  )
}
