import React, { useState } from 'react'

// Source and licence are recorded in project_docs/decisions/2026-11-29_image_attribution.md.
export const FARMER_PHOTO_URL =
  'https://ccafs.cgiar.org/sites/default/files/styles/social_share/public/blog/pictures/Farmer_with_Plantix_Phone.jpg?itok=FfONMhqD'

export function FarmerAvatar({ size = 'md' }: { size?: 'sm' | 'md' | 'lg' }) {
  const [failed, setFailed] = useState(false)
  return (
    <span className={`farmer-avatar farmer-avatar-${size}`} aria-hidden="true">
      {!failed ? (
        <img src={FARMER_PHOTO_URL} alt="" loading="lazy" onError={() => setFailed(true)} />
      ) : (
        <span className="farmer-avatar-fallback">B</span>
      )}
    </span>
  )
}
