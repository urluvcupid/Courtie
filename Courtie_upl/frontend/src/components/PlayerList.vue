<script setup>
import { formatLabel } from '../utils/format'

defineProps({
  players: {
    type: Array,
    required: true,
  },
})

function formatDate(value) {
  if (!value) {
    return ''
  }

  return new Date(value).toLocaleString()
}

function displayName(player) {
  return player.display_name || player.username
}
</script>

<template>
  <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100">
    <div class="flex items-center justify-between gap-4">
      <div>
        <p class="text-sm font-black uppercase tracking-wide text-blue-700">Live activity</p>
        <h2 class="text-xl font-black text-slate-950">Players at this venue</h2>
      </div>
      <span class="rounded-full bg-blue-50 px-4 py-2 text-sm font-black text-blue-700 ring-1 ring-blue-100">
        {{ players.length }}
      </span>
    </div>

    <p v-if="players.length === 0" class="mt-4 text-sm text-slate-600">
      No players are connected to this venue yet.
    </p>

    <div v-else class="mt-5 grid gap-3">
      <article
        v-for="player in players"
        :key="player.id"
        class="flex flex-col gap-3 rounded-3xl border border-slate-100 bg-gradient-to-r from-white to-blue-50/70 p-4 shadow-sm sm:flex-row sm:items-center sm:justify-between"
      >
        <div class="flex items-center gap-3">
          <span class="activity-pulse flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-950 text-sm font-black uppercase text-white shadow-md">
            {{ displayName(player).slice(0, 2) }}
          </span>
          <div>
            <RouterLink
              :to="`/users/${player.username}`"
              class="font-black text-slate-950 hover:text-blue-700"
            >
              {{ displayName(player) }}
            </RouterLink>
            <p class="text-xs font-bold text-slate-500">@{{ player.username }}</p>
            <p class="text-xs font-semibold text-slate-500">{{ formatDate(player.created_at) }}</p>
          </div>
        </div>

        <div class="flex flex-wrap gap-2">
          <span class="rounded-full bg-emerald-100 px-3 py-1 text-xs font-black tracking-wide text-emerald-800">
            {{ formatLabel(player.status) }}
          </span>
          <span class="rounded-full bg-blue-100 px-3 py-1 text-xs font-black tracking-wide text-blue-800">
            {{ formatLabel(player.skill) }}
          </span>
          <span class="rounded-full bg-orange-100 px-3 py-1 text-xs font-black tracking-wide text-orange-800">
            {{ formatLabel(player.age_group) }}
          </span>
        </div>
      </article>
    </div>
  </section>
</template>
