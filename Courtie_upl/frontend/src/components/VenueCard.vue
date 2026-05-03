<script setup>
import { formatLabel } from '../utils/format'

defineProps({
  venue: {
    type: Object,
    required: true,
  },
})

function sportBadgeClass(sportType) {
  const sport = sportType?.toLowerCase() || ''

  if (sport.includes('football')) {
    return 'bg-emerald-100 text-emerald-800 ring-emerald-200'
  }
  if (sport.includes('basketball')) {
    return 'bg-orange-100 text-orange-800 ring-orange-200'
  }
  if (sport.includes('tennis')) {
    return 'bg-lime-100 text-lime-800 ring-lime-200'
  }
  if (sport.includes('ice') || sport.includes('skating') || sport.includes('hockey')) {
    return 'bg-sky-100 text-sky-800 ring-sky-200'
  }
  if (sport.includes('ski')) {
    return 'bg-blue-100 text-blue-800 ring-blue-200'
  }

  return 'bg-violet-100 text-violet-800 ring-violet-200'
}

function sportGlyph(sportType) {
  const sport = sportType?.toLowerCase() || ''

  if (sport.includes('football')) {
    return 'FB'
  }
  if (sport.includes('basketball')) {
    return 'BB'
  }
  if (sport.includes('tennis')) {
    return 'TN'
  }
  if (sport.includes('ice') || sport.includes('skating') || sport.includes('hockey')) {
    return 'ICE'
  }
  if (sport.includes('ski')) {
    return 'SKI'
  }

  return 'GO'
}
</script>

<template>
  <RouterLink
    :to="`/venues/${venue.id}`"
    class="group block overflow-hidden rounded-[1.75rem] border border-white bg-white shadow-lg shadow-slate-200/70 ring-1 ring-slate-100 transition duration-200 hover:-translate-y-1 hover:shadow-2xl hover:shadow-emerald-100"
  >
    <div class="h-2 bg-gradient-to-r from-emerald-400 via-blue-500 to-orange-400"></div>
    <div class="p-5">
      <div class="flex items-start justify-between gap-3">
        <div class="flex min-w-0 gap-3">
          <span class="diagonal-stripes flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-slate-950 text-[11px] font-black text-white shadow-md">
            {{ sportGlyph(venue.sport_type) }}
          </span>
          <div class="min-w-0">
            <span
              class="inline-flex rounded-full px-3 py-1 text-xs font-black tracking-wide ring-1"
              :class="sportBadgeClass(venue.sport_type)"
            >
              {{ formatLabel(venue.sport_type) }}
            </span>
            <h2 class="mt-2 text-lg font-black leading-snug text-slate-950">{{ venue.name }}</h2>
          </div>
        </div>
        <span class="shrink-0 rounded-full bg-slate-100 px-3 py-1 text-xs font-bold text-slate-700 ring-1 ring-slate-200">
          {{ formatLabel(venue.condition) }}
        </span>
      </div>

      <div class="mt-5 grid grid-cols-2 gap-3 text-sm">
        <div class="rounded-2xl bg-emerald-50 p-3 ring-1 ring-emerald-100">
          <p class="font-black uppercase tracking-wide text-emerald-700">Playing</p>
          <p class="mt-1 text-2xl font-black text-emerald-950">{{ venue.current_player_count }}</p>
        </div>
        <div class="rounded-2xl bg-orange-50 p-3 ring-1 ring-orange-100">
          <p class="font-black uppercase tracking-wide text-orange-700">Joining</p>
          <p class="mt-1 text-2xl font-black text-orange-950">{{ venue.joining_count }}</p>
        </div>
      </div>

      <div class="mt-5 flex items-center justify-between gap-3">
        <span class="text-sm font-bold text-slate-500">Open venue board</span>
        <span class="rounded-full bg-slate-950 px-4 py-2 text-sm font-black text-white shadow-sm group-hover:bg-emerald-600">
          View details
        </span>
      </div>
    </div>
  </RouterLink>
</template>
