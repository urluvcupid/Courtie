<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { getErrorMessage, getPublicUserProfile } from '../api/api'
import { formatLabel } from '../utils/format'

const route = useRoute()
const profile = ref(null)
const isLoading = ref(false)
const errorMessage = ref('')

const username = computed(() => route.params.username)

function formatDate(value) {
  if (!value) {
    return ''
  }

  return new Date(value).toLocaleDateString()
}

async function loadProfile() {
  isLoading.value = true
  errorMessage.value = ''
  profile.value = null

  try {
    profile.value = await getPublicUserProfile(username.value)
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not load this player profile.')
  } finally {
    isLoading.value = false
  }
}

onMounted(loadProfile)
watch(username, loadProfile)
</script>

<template>
  <section class="space-y-6">
    <RouterLink
      to="/"
      class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-bold text-emerald-700 shadow-sm ring-1 ring-emerald-100 hover:-translate-y-0.5 hover:bg-emerald-50 hover:text-emerald-900"
    >
      Back to venues
    </RouterLink>

    <div v-if="isLoading" class="rounded-3xl border border-slate-200 bg-white p-6 text-slate-600 shadow-xl shadow-slate-200/70">
      Loading player profile...
    </div>

    <div v-else-if="errorMessage" class="rounded-3xl border border-red-200 bg-red-50 p-5 text-sm text-red-700 shadow-sm">
      {{ errorMessage }}
    </div>

    <template v-else-if="profile">
      <section class="court-surface rounded-[2rem] border border-white p-6 shadow-2xl shadow-slate-200/70 ring-1 ring-blue-100 sm:p-8">
        <div class="relative grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px] lg:items-end">
          <div>
            <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black uppercase tracking-wide text-blue-700 shadow-sm ring-1 ring-blue-100">
              Courtie player
            </p>
            <h1 class="mt-4 text-4xl font-black leading-tight text-slate-950 sm:text-5xl">
              {{ profile.display_name || profile.username }}
            </h1>
            <p class="mt-3 text-lg font-semibold text-slate-700">@{{ profile.username }}</p>
            <p class="mt-5 max-w-2xl text-sm leading-6 text-slate-700">
              Courtie only shows limited public coordination information.
            </p>
          </div>

          <div class="grid grid-cols-2 gap-3">
            <div class="rounded-3xl bg-white/90 p-4 shadow-sm ring-1 ring-emerald-100">
              <p class="text-xs font-black uppercase tracking-wide text-emerald-700">Skill</p>
              <p class="mt-1 font-black text-slate-950">{{ formatLabel(profile.default_skill) }}</p>
            </div>
            <div class="rounded-3xl bg-white/90 p-4 shadow-sm ring-1 ring-orange-100">
              <p class="text-xs font-black uppercase tracking-wide text-orange-700">Sport</p>
              <p class="mt-1 font-black text-slate-950">{{ formatLabel(profile.favorite_sport, 'Not set') }}</p>
            </div>
            <div class="rounded-3xl bg-white/90 p-4 shadow-sm ring-1 ring-blue-100">
              <p class="text-xs font-black uppercase tracking-wide text-blue-700">Age group</p>
              <p class="mt-1 font-black text-slate-950">{{ formatLabel(profile.age_group) }}</p>
            </div>
            <div class="rounded-3xl bg-white/90 p-4 shadow-sm ring-1 ring-slate-100">
              <p class="text-xs font-black uppercase tracking-wide text-slate-500">Joined</p>
              <p class="mt-1 font-black text-slate-950">{{ formatDate(profile.created_at) }}</p>
            </div>
          </div>
        </div>
      </section>

      <section class="grid gap-4 sm:grid-cols-3">
        <article class="rounded-[2rem] border border-white bg-white p-5 shadow-xl shadow-slate-200/70 ring-1 ring-emerald-100">
          <p class="text-sm font-black uppercase tracking-wide text-emerald-700">Created games</p>
          <p class="mt-2 text-4xl font-black text-slate-950">{{ profile.stats.created_games_count }}</p>
        </article>
        <article class="rounded-[2rem] border border-white bg-white p-5 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100">
          <p class="text-sm font-black uppercase tracking-wide text-blue-700">Joined games</p>
          <p class="mt-2 text-4xl font-black text-slate-950">{{ profile.stats.joined_games_count }}</p>
        </article>
        <article class="rounded-[2rem] border border-white bg-white p-5 shadow-xl shadow-slate-200/70 ring-1 ring-orange-100">
          <p class="text-sm font-black uppercase tracking-wide text-orange-700">Messages</p>
          <p class="mt-2 text-4xl font-black text-slate-950">{{ profile.stats.messages_count }}</p>
        </article>
      </section>
    </template>
  </section>
</template>
