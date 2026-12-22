import { useState } from 'react'
import type { PropertyMedia } from '../../types/api'
import MediaPreview from './MediaPreview'
import VideoPlayer from './VideoPlayer'

export default function PropertyGallery({ media }: { media: PropertyMedia[] }) {
  const [active, setActive] = useState(media[0] || null)
  if (!media.length) return <div className="grid h-64 place-items-center rounded-lg bg-slate-100 text-slate-400">Property media unavailable</div>
  return <div>
    <div className="overflow-hidden rounded-lg bg-slate-100">
      {active?.media_type === 'image' ? <img src={active.file_url} alt={active.original_file_name} className="h-80 w-full object-contain" /> : active ? <VideoPlayer media={active} /> : null}
    </div>
    <div className="mt-3 grid grid-cols-5 gap-2">{media.map(item => <MediaPreview key={item.id} media={item} active={active?.id === item.id} onSelect={() => setActive(item)} />)}</div>
  </div>
}
