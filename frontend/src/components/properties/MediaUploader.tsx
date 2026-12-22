import { useMemo, useRef, useState } from 'react'
import { mediaService } from '../../services/mediaService'

type Props = {
  propertyId?: number
  onUploaded?: () => void
  onFilesChange?: (files: File[]) => void
}

export default function MediaUploader({ propertyId, onUploaded, onFilesChange }: Props) {
  const input = useRef<HTMLInputElement>(null)
  const [files, setFiles] = useState<File[]>([])
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState('')
  const previews = useMemo(() => files.map(file => ({ file, url: URL.createObjectURL(file) })), [files])

  const add = (incoming: FileList | null) => {
    setError('')
    if (!incoming) return
    setFiles(current => {
      const next = [...current, ...Array.from(incoming)].slice(0, 18)
      onFilesChange?.(next)
      return next
    })
  }
  const remove = (index: number) => {
    setFiles(current => {
      const next = current.filter((_, i) => i !== index)
      onFilesChange?.(next)
      return next
    })
  }
  const upload = async () => {
    if (!propertyId || !files.length) return
    try {
      await mediaService.upload(propertyId, files, setProgress)
      setFiles([])
      setProgress(0)
      onUploaded?.()
    } catch (e) {
      setError((e as Error).message)
    }
  }
  return <section className="space-y-3">
    <h3 className="text-sm font-semibold text-slate-700">PROPERTY MEDIA</h3>
    <div onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); add(e.dataTransfer.files) }}
      className="rounded-lg border-2 border-dashed border-slate-300 p-5 text-center text-sm text-slate-500">
      <p>Drop images/videos here</p>
      <button type="button" onClick={() => input.current?.click()} className="btn-secondary mt-3">Add photos/videos</button>
      <input ref={input} className="hidden" multiple accept=".jpg,.jpeg,.png,.webp,.mp4,.webm,.mov,image/jpeg,image/png,image/webp,video/mp4,video/webm,video/quicktime" type="file" onChange={e => add(e.target.files)} />
    </div>
    {previews.length > 0 && <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      {previews.map((item, index) => <div key={`${item.file.name}-${index}`} className="relative rounded border p-2">
        {item.file.type.startsWith('image/') ? <img src={item.url} className="h-28 w-full rounded object-cover" /> : <video src={item.url} className="h-28 w-full rounded object-cover" controls />}
        <p className="truncate text-xs">{item.file.name}</p>
        <button type="button" onClick={() => remove(index)} className="absolute right-3 top-3 rounded bg-white px-2 text-xs shadow">Remove</button>
      </div>)}
    </div>}
    {progress > 0 && <div className="h-2 rounded bg-slate-100"><div className="h-2 rounded bg-teal-600" style={{ width: `${progress}%` }} /></div>}
    {error && <p className="text-xs text-red-600">{error}</p>}
    {propertyId && <button type="button" disabled={!files.length} onClick={upload} className="btn-primary">Upload media</button>}
  </section>
}
