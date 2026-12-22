import type { PropertyMedia } from '../../types/api'

export default function MediaPreview({ media, active, onSelect }: { media: PropertyMedia; active?: boolean; onSelect?: () => void }) {
  if (media.media_type === 'image') {
    return <button type="button" onClick={onSelect} className={`overflow-hidden rounded border ${active ? 'ring-2 ring-teal-600' : ''}`}>
      <img src={media.file_url} alt={media.original_file_name} className="h-16 w-full object-cover" />
    </button>
  }
  return <button type="button" onClick={onSelect} className={`h-16 w-full rounded bg-slate-200 text-xs ${active ? 'ring-2 ring-teal-600' : ''}`}>Video</button>
}
