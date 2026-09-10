<script setup lang="ts">
withDefaults(
  defineProps<{
    name: string
    size?: number
    strokeWidth?: number
  }>(),
  { size: 18, strokeWidth: 2 },
)
</script>

<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    :stroke-width="strokeWidth"
    stroke-linecap="round"
    stroke-linejoin="round"
  >
    <template v-if="name === 'logo' || name === 'roof'">
      <path d="M4 20 L4 8 L12 3 L20 8 L20 20" />
    </template>
    <template v-else-if="name === 'grid'">
      <rect x="4" y="4" width="16" height="16" rx="2" />
      <path d="M4 10 L20 10 M10 4 L10 20" />
    </template>
    <template v-else-if="name === 'beam'">
      <path d="M6 20 L6 4 L18 4 L18 20" />
      <path d="M6 12 L18 12" />
    </template>
    <template v-else-if="name === 'waves'">
      <path d="M3 18 Q 7 13 11 18 T 21 18" />
      <path d="M3 12 Q 7 7 11 12 T 21 12" />
    </template>
    <template v-else-if="name === 'layers'">
      <path d="M12 3 L21 8 L12 13 L3 8 Z" />
      <path d="M3 14 L12 19 L21 14" />
    </template>
    <template v-else-if="name === 'search'">
      <circle cx="11" cy="11" r="7" />
      <path d="M21 21 L16.5 16.5" />
    </template>
    <template v-else-if="name === 'chevron-right'">
      <path d="M9 6 L15 12 L9 18" />
    </template>
    <template v-else-if="name === 'chevron-left'">
      <path d="M15 6 L9 12 L15 18" />
    </template>
    <template v-else-if="name === 'chevron-down'">
      <path d="M6 9 L12 15 L18 9" />
    </template>
    <template v-else-if="name === 'close'">
      <path d="M6 6 L18 18 M18 6 L6 18" />
    </template>
    <template v-else-if="name === 'copy'">
      <rect x="8" y="8" width="12" height="12" rx="2" />
      <path d="M4 16 L4 4 L16 4" />
    </template>
    <template v-else-if="name === 'check'">
      <path d="M5 12 L10 17 L19 7" />
    </template>
    <template v-else-if="name === 'user'">
      <circle cx="12" cy="8" r="4" />
      <path d="M4 20 C4 15.5 7.5 13 12 13 C16.5 13 20 15.5 20 20" />
    </template>
  </svg>
</template>
