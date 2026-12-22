import type { PropertyMedia } from '../../types/api'

export default function VideoPlayer({ media }: { media: PropertyMedia }) {
  return <video src={media.file_url} controls preload="metadata" className="h-80 w-full rounded bg-black" />
}
