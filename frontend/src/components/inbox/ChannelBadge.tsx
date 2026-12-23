import type { InboxChannel } from '../../types/inbox'

const labels: Record<InboxChannel, string> = {
  instagram: 'Instagram',
  whatsapp: 'WhatsApp',
  facebook: 'Facebook',
  website: 'Website',
  manual: 'Manual',
  other: 'Other',
}

export default function ChannelBadge({ channel }: { channel: InboxChannel }) {
  const styles: Record<InboxChannel, string> = {
    instagram: 'bg-gradient-to-r from-purple-500 to-pink-500 text-white',
    whatsapp: 'bg-green-500 text-white',
    facebook: 'bg-blue-600 text-white',
    website: 'bg-teal-600 text-white',
    manual: 'bg-slate-600 text-white',
    other: 'bg-slate-500 text-white',
  }
  return (
    <span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${styles[channel]}`}>
      {labels[channel]}
    </span>
  )
}
