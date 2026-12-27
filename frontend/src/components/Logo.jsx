import { Compass } from 'lucide-react'

export function Logo({ size = 'md' }) {
  const iconBox =
    size === 'sm'
      ? 'h-8 w-8 rounded-lg'
      : size === 'lg'
        ? 'h-11 w-11 rounded-2xl'
        : 'h-9 w-9 rounded-xl'
  const textSize = size === 'sm' ? 'text-base' : size === 'lg' ? 'text-2xl' : 'text-lg'

  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <div
        className={`${iconBox} flex items-center justify-center bg-gradient-to-br from-brand-600 to-accent-600 text-white shadow-sm`}
      >
        <Compass className={size === 'sm' ? 'h-4 w-4' : 'h-5 w-5'} strokeWidth={2.2} />
      </div>
      <span className={`${textSize} font-display font-bold tracking-tight text-slate-900 dark:text-white`}>
        SkillPath{' '}
        <span className="bg-gradient-to-r from-brand-600 to-accent-600 bg-clip-text text-transparent">
          AI
        </span>
      </span>
    </div>
  )
}
