<script setup>
import { computed, onMounted, ref } from 'vue'
import { getErrorMessage, getVenues } from '../api/api'
import FilterBar from '../components/FilterBar.vue'
import MapView from '../components/MapView.vue'
import SportsDecorPanel from '../components/SportsDecorPanel.vue'
import VenueCard from '../components/VenueCard.vue'

const venues = ref([])
const selectedSport = ref('all')
const isLoading = ref(true)
const errorMessage = ref('')

const sportTypes = computed(() => {
  return [...new Set(venues.value.map((venue) => venue.sport_type))].sort()
})

const filteredVenues = computed(() => {
  if (selectedSport.value === 'all') {
    return venues.value
  }

  return venues.value.filter((venue) => venue.sport_type === selectedSport.value)
})

async function loadVenues() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    venues.value = await getVenues()
  } catch (error) {
    errorMessage.value = getErrorMessage(
      error,
      'Could not load venues. Check that the FastAPI backend is running.',
    )
  } finally {
    isLoading.value = false
  }
}

onMounted(loadVenues)
</script>

<template>
  <section class="space-y-8">
    <div class="court-surface rounded-[2rem] border border-white p-5 shadow-2xl shadow-emerald-100/70 ring-1 ring-emerald-100 sm:p-8 lg:p-10">
      <div class="relative grid gap-8 lg:grid-cols-[minmax(0,1fr)_360px] lg:items-center">
        <div class="max-w-3xl">
          <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black uppercase tracking-wide text-emerald-700 shadow-sm ring-1 ring-emerald-100">
            Almaty public sports network
          </p>
          <h1 class="mt-5 text-4xl font-black leading-[0.98] text-slate-950 sm:text-6xl lg:text-7xl">
            Find your court. Join the game.
          </h1>
          <p class="mt-5 max-w-2xl text-base leading-8 text-slate-700 sm:text-lg">
            Courtie helps users find public sports venues, check current activity, and join informal games.
          </p>
          <div class="mt-7 flex flex-wrap gap-3">
            <a
              href="#venues"
              class="inline-flex items-center justify-center rounded-full bg-emerald-500 px-6 py-3 text-sm font-black text-white shadow-lg shadow-emerald-200 hover:-translate-y-0.5 hover:bg-emerald-600"
            >
              Explore venues
            </a>
            <a
              href="#venues"
              class="inline-flex items-center justify-center rounded-full bg-white px-6 py-3 text-sm font-black text-blue-700 shadow-sm ring-1 ring-blue-100 hover:-translate-y-0.5 hover:bg-blue-50"
            >
              Find a game
            </a>
          </div>
        </div>
        <div class="relative rounded-[1.75rem] border border-white bg-white/88 p-5 shadow-xl shadow-slate-200/80 ring-1 ring-slate-100 backdrop-blur">
          <div class="absolute -right-8 -top-8 h-28 w-28 rounded-full border-[18px] border-orange-200/70"></div>
          <div class="relative space-y-4">
            <div class="rounded-3xl bg-slate-950 p-5 text-white">
              <p class="text-sm font-bold uppercase tracking-[0.2em] text-emerald-300">Live discovery</p>
              <p class="mt-3 text-3xl font-black">{{ venues.length }} venues</p>
              <p class="mt-1 text-sm text-slate-300">Map spots with real participation signals.</p>
            </div>
            <div class="grid grid-cols-2 gap-3 text-center">
              <div class="rounded-2xl bg-emerald-50 p-4 ring-1 ring-emerald-100">
                <p class="text-2xl font-black text-emerald-800">{{ sportTypes.length }}</p>
                <p class="text-xs font-black uppercase tracking-wide text-emerald-600">sports</p>
              </div>
              <div class="rounded-2xl bg-orange-50 p-4 ring-1 ring-orange-100">
                <p class="text-2xl font-black text-orange-800">
                  {{ venues.reduce((sum, venue) => sum + venue.current_player_count + venue.joining_count, 0) }}
                </p>
                <p class="text-xs font-black uppercase tracking-wide text-orange-600">signals</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="rounded-3xl border border-emerald-100 bg-white/90 p-4 text-sm leading-6 text-slate-700 shadow-sm">
      Courtie stores only minimal coordination data: username, skill level, age group, venue status, and venue messages.
      It does not store real names, emails, phone numbers, or exact location history.
    </div>

    <div v-if="errorMessage" class="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 shadow-sm">
      {{ errorMessage }}
    </div>

    <section id="venues" class="discovery-shell rounded-[2rem] border border-white p-4 shadow-2xl shadow-slate-200/70 ring-1 ring-slate-100 sm:p-5">
      <div class="mb-5 flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p class="text-sm font-black uppercase tracking-wide text-blue-700">Find a place to play</p>
          <h2 class="mt-1 text-3xl font-black text-slate-950">Venues and live activity</h2>
          <p class="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
            Filter by sport, scan who is active, then open a venue board to join or coordinate.
          </p>
        </div>
        <FilterBar v-model="selectedSport" :sport-types="sportTypes" />
      </div>

      <div class="grid gap-5 lg:grid-cols-[390px_minmax(0,1fr)]">
        <aside class="space-y-4">
          <div class="flex items-center justify-between rounded-3xl bg-slate-950 px-5 py-4 text-white">
            <div>
              <p class="text-sm font-bold text-slate-300">Showing now</p>
              <p class="text-2xl font-black">{{ filteredVenues.length }} venues</p>
            </div>
            <span class="activity-pulse rounded-full bg-emerald-400 px-4 py-2 text-sm font-black text-slate-950">
              Live
            </span>
          </div>
          <div class="space-y-3">
            <p v-if="isLoading" class="rounded-2xl border border-slate-200 bg-white p-4 text-sm text-slate-600 shadow-sm">
              Loading venues...
            </p>
            <p
              v-else-if="filteredVenues.length === 0"
              class="rounded-2xl border border-slate-200 bg-white p-4 text-sm text-slate-600 shadow-sm"
            >
              No venues match this sport type.
            </p>
            <VenueCard
              v-for="venue in filteredVenues"
              :key="venue.id"
              :venue="venue"
            />
          </div>
        </aside>

        <div class="space-y-5">
          <MapView :venues="filteredVenues" />
          <SportsDecorPanel />
        </div>
      </div>
    </section>
  </section>
</template>
