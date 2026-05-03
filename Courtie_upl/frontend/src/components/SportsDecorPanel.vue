<script setup>
const cultureTiles = [
  {
    kicker: 'Play local',
    title: 'City courts. Real players.',
    text: 'A quick read on nearby activity before you lace up.',
    tone: 'from-emerald-500 to-blue-600 text-white',
    motif: 'court',
  },
  {
    kicker: 'Street energy',
    title: 'Drop in. Team up. Play.',
    text: 'Built for spontaneous games, not complicated club signups.',
    tone: 'from-orange-400 to-amber-500 text-slate-950',
    motif: 'ball',
  },
  {
    kicker: 'Fair play',
    title: 'Coordinate with less noise.',
    text: 'Public boards, simple messages, and safety reporting stay close to the venue.',
    tone: 'from-white to-blue-50 text-slate-950',
    motif: 'route',
  },
  {
    kicker: 'Bring your game',
    title: 'Know the vibe before arrival.',
    text: 'Skill level, age group, and planned games help people find the right match.',
    tone: 'from-slate-950 to-slate-800 text-white',
    motif: 'stick',
  },
]
</script>

<template>
  <aside class="sports-culture-panel rounded-[2rem] border border-white p-5 shadow-2xl shadow-slate-200/80 ring-1 ring-emerald-100 sm:p-6">
    <div class="relative flex flex-wrap items-end justify-between gap-4">
      <div>
        <p class="text-sm font-black uppercase tracking-[0.22em] text-blue-700">Court culture</p>
        <h3 class="mt-2 max-w-md text-3xl font-black leading-none text-slate-950 sm:text-4xl">
          Public play has a pulse.
        </h3>
      </div>
      <span class="rounded-full bg-white/82 px-4 py-2 text-xs font-black uppercase tracking-wide text-emerald-700 shadow-sm ring-1 ring-emerald-100">
        Almaty sports wall
      </span>
    </div>

    <div class="relative mt-5 grid gap-4 md:grid-cols-2">
      <article
        v-for="tile in cultureTiles"
        :key="tile.title"
        class="culture-tile group relative min-h-48 overflow-hidden rounded-[1.65rem] bg-gradient-to-br p-5 shadow-lg shadow-slate-200/60 ring-1 ring-white/70 transition hover:-translate-y-0.5 hover:shadow-xl"
        :class="tile.tone"
      >
        <svg
          v-if="tile.motif === 'court'"
          class="absolute -right-8 -top-8 h-40 w-40 text-white/20"
          fill="none"
          viewBox="0 0 160 160"
          aria-hidden="true"
        >
          <rect x="28" y="20" width="104" height="120" rx="18" stroke="currentColor" stroke-width="7" />
          <path d="M28 80h104M80 20v120" stroke="currentColor" stroke-width="6" stroke-linecap="round" />
          <circle cx="80" cy="80" r="25" stroke="currentColor" stroke-width="6" />
        </svg>

        <svg
          v-else-if="tile.motif === 'ball'"
          class="absolute -right-6 bottom-0 h-36 w-36 text-slate-950/20"
          fill="none"
          viewBox="0 0 150 150"
          aria-hidden="true"
        >
          <circle cx="75" cy="75" r="56" stroke="currentColor" stroke-width="9" />
          <path d="M20 75h110M75 20v110M36 36c28 20 50 20 78 0M36 114c28-20 50-20 78 0" stroke="currentColor" stroke-width="5" stroke-linecap="round" />
        </svg>

        <svg
          v-else-if="tile.motif === 'route'"
          class="absolute right-3 top-4 h-36 w-36 text-blue-500/20"
          fill="none"
          viewBox="0 0 150 150"
          aria-hidden="true"
        >
          <path d="M25 105C38 42 77 122 93 56c7-28 24-31 37-24" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-dasharray="12 12" />
          <circle cx="25" cy="105" r="8" fill="currentColor" />
          <circle cx="130" cy="32" r="8" fill="currentColor" />
        </svg>

        <svg
          v-else
          class="absolute -right-5 top-6 h-36 w-36 text-emerald-300/20"
          fill="none"
          viewBox="0 0 150 150"
          aria-hidden="true"
        >
          <path d="M36 118 108 32" stroke="currentColor" stroke-width="10" stroke-linecap="round" />
          <path d="M97 32h30M97 48h24" stroke="currentColor" stroke-width="8" stroke-linecap="round" />
          <circle cx="38" cy="120" r="9" fill="currentColor" />
          <path d="M27 104h36" stroke="currentColor" stroke-width="6" stroke-linecap="round" />
        </svg>

        <div class="relative flex h-full flex-col justify-between">
          <div>
            <p class="text-xs font-black uppercase tracking-[0.22em] opacity-75">{{ tile.kicker }}</p>
            <h4 class="mt-3 max-w-[13rem] text-2xl font-black leading-tight">{{ tile.title }}</h4>
          </div>
          <p class="mt-8 max-w-[16rem] text-sm font-semibold leading-6 opacity-80">
            {{ tile.text }}
          </p>
        </div>
      </article>
    </div>

    <div class="relative mt-5 overflow-hidden rounded-[1.65rem] bg-white/82 p-5 shadow-sm ring-1 ring-white/80 backdrop-blur">
      <div class="absolute right-4 top-4 grid grid-cols-4 gap-1 opacity-30" aria-hidden="true">
        <span v-for="dot in 24" :key="dot" class="h-1.5 w-1.5 rounded-full bg-slate-500"></span>
      </div>
      <div class="relative grid gap-4 sm:grid-cols-[1fr_auto] sm:items-center">
        <div>
          <p class="text-sm font-black uppercase tracking-wide text-orange-700">From map to match</p>
          <p class="mt-2 max-w-xl text-sm font-semibold leading-6 text-slate-600">
            Courtie keeps the social layer close to the court: enough context to coordinate, not enough clutter to slow the game down.
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <span class="rounded-full bg-emerald-50 px-3 py-1 text-xs font-black text-emerald-700 ring-1 ring-emerald-100">Find</span>
          <span class="rounded-full bg-blue-50 px-3 py-1 text-xs font-black text-blue-700 ring-1 ring-blue-100">Signal</span>
          <span class="rounded-full bg-orange-50 px-3 py-1 text-xs font-black text-orange-700 ring-1 ring-orange-100">Play</span>
        </div>
      </div>
    </div>
  </aside>
</template>
