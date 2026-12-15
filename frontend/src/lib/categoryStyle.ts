export interface CategoryStyle {
  tileBg: string
  iconColor: string
  badgeBg: string
  badgeText: string
  icon: string
}

const STYLES: Record<string, CategoryStyle> = {
  'beton-arme': {
    tileBg: 'var(--color-primary-soft)',
    iconColor: 'var(--color-primary)',
    badgeBg: 'var(--color-primary-soft)',
    badgeText: 'var(--color-primary-soft-text)',
    icon: 'grid',
  },
  acier: {
    tileBg: 'var(--color-acier-bg)',
    iconColor: 'var(--color-acier)',
    badgeBg: 'var(--color-acier-badge-bg)',
    badgeText: 'var(--color-acier)',
    icon: 'beam',
  },
  bois: {
    tileBg: 'var(--color-bois-bg)',
    iconColor: 'var(--color-bois)',
    badgeBg: 'var(--color-bois-bg)',
    badgeText: 'var(--color-bois)',
    icon: 'roof',
  },
  sols: {
    tileBg: 'var(--color-sols-bg)',
    iconColor: 'var(--color-sols)',
    badgeBg: 'var(--color-sols-badge-bg)',
    badgeText: 'var(--color-sols)',
    icon: 'waves',
  },
}

const FALLBACK: CategoryStyle = {
  tileBg: 'var(--color-surface-soft)',
  iconColor: 'var(--color-text-muted-2)',
  badgeBg: 'var(--color-surface-soft)',
  badgeText: 'var(--color-text-muted-2)',
  icon: 'layers',
}

export function getCategoryStyle(slug?: string | null): CategoryStyle {
  return (slug && STYLES[slug]) || FALLBACK
}
