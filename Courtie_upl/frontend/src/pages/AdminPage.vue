<script setup>
import { onMounted, reactive, ref } from 'vue'
import {
  cancelGame,
  createVenue,
  deleteGameAsAdmin,
  deleteMessageAsAdmin,
  deleteVenue,
  getAdminReports,
  getErrorMessage,
  getVenueGames,
  getVenues,
  resolveReport,
  updateVenue,
} from '../api/api'
import { authState } from '../auth/auth'
import { formatLabel } from '../utils/format'

const venues = ref([])
const editingVenueId = ref(null)
const isLoading = ref(false)
const isSaving = ref(false)
const successMessage = ref('')
const errorMessage = ref('')
const reports = ref([])
const reportsLoading = ref(false)
const reportSuccessMessage = ref('')
const reportErrorMessage = ref('')
const games = ref([])
const gamesLoading = ref(false)
const gameSuccessMessage = ref('')
const gameErrorMessage = ref('')

const emptyForm = {
  name: '',
  sport_type: '',
  description: '',
  address: '',
  latitude: '',
  longitude: '',
  condition: 'good',
}

const form = reactive({ ...emptyForm })

function resetForm() {
  Object.assign(form, emptyForm)
  editingVenueId.value = null
}

function fillForm(venue) {
  editingVenueId.value = venue.id
  form.name = venue.name
  form.sport_type = venue.sport_type
  form.description = venue.description
  form.address = venue.address
  form.latitude = venue.latitude
  form.longitude = venue.longitude
  form.condition = venue.condition
}

function venuePayload() {
  return {
    name: form.name.trim(),
    sport_type: form.sport_type.trim(),
    description: form.description.trim(),
    address: form.address.trim(),
    latitude: Number(form.latitude),
    longitude: Number(form.longitude),
    condition: form.condition,
  }
}

async function loadVenues() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    venues.value = await getVenues()
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not load venues.')
  } finally {
    isLoading.value = false
  }
}

async function loadAdminGames(sourceVenues = venues.value) {
  gamesLoading.value = true
  gameErrorMessage.value = ''

  try {
    const gameLists = await Promise.all(
      sourceVenues.map(async (venue) => {
        const venueGames = await getVenueGames(venue.id)
        return venueGames.map((game) => ({
          ...game,
          venue,
        }))
      }),
    )
    games.value = gameLists.flat().sort((first, second) => {
      return new Date(first.scheduled_at) - new Date(second.scheduled_at)
    })
  } catch (error) {
    gameErrorMessage.value = getErrorMessage(error, 'Could not load games.')
  } finally {
    gamesLoading.value = false
  }
}

async function loadReports() {
  reportsLoading.value = true
  reportErrorMessage.value = ''

  try {
    const result = await getAdminReports()
    reports.value = result.reports || []
  } catch (error) {
    reportErrorMessage.value = getErrorMessage(error, 'Could not load reports.')
  } finally {
    reportsLoading.value = false
  }
}

async function submitVenue() {
  successMessage.value = ''
  errorMessage.value = ''

  if (!form.name.trim() || !form.sport_type.trim() || !form.address.trim()) {
    errorMessage.value = 'Name, sport type, and address are required.'
    return
  }

  if (Number.isNaN(Number(form.latitude)) || Number.isNaN(Number(form.longitude))) {
    errorMessage.value = 'Latitude and longitude must be valid numbers.'
    return
  }

  isSaving.value = true

  try {
    const result = editingVenueId.value
      ? await updateVenue(editingVenueId.value, venuePayload())
      : await createVenue(venuePayload())

    successMessage.value = result.message
    resetForm()
    await loadVenues()
    await loadAdminGames()
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not save venue.')
  } finally {
    isSaving.value = false
  }
}

async function removeVenue(venue) {
  successMessage.value = ''
  errorMessage.value = ''

  if (!window.confirm(`Delete ${venue.name}?`)) {
    return
  }

  try {
    const result = await deleteVenue(venue.id)
    successMessage.value = result.message
    if (editingVenueId.value === venue.id) {
      resetForm()
    }
    await loadVenues()
    await loadAdminGames()
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not delete venue.')
  }
}

async function cancelAdminGame(game) {
  gameSuccessMessage.value = ''
  gameErrorMessage.value = ''

  if (!window.confirm('Cancel this game?')) {
    return
  }

  try {
    const result = await cancelGame(game.id)
    gameSuccessMessage.value = result.message
    await loadAdminGames()
  } catch (error) {
    gameErrorMessage.value = getErrorMessage(error, 'Could not cancel this game.')
  }
}

async function removeAdminGame(game) {
  gameSuccessMessage.value = ''
  gameErrorMessage.value = ''

  if (!window.confirm('Delete this game? This action cannot be undone.')) {
    return
  }

  try {
    const result = await deleteGameAsAdmin(game.id)
    gameSuccessMessage.value = result.message
    await loadAdminGames()
  } catch (error) {
    gameErrorMessage.value = getErrorMessage(error, 'Could not delete this game.')
  }
}

async function resolveReported(report) {
  reportSuccessMessage.value = ''
  reportErrorMessage.value = ''

  try {
    const result = await resolveReport(report.id)
    reportSuccessMessage.value = result.message
    await loadReports()
  } catch (error) {
    reportErrorMessage.value = getErrorMessage(error, 'Could not resolve report.')
  }
}

async function removeReportedMessage(report) {
  reportSuccessMessage.value = ''
  reportErrorMessage.value = ''

  if (!window.confirm('Delete this reported message?')) {
    return
  }

  try {
    const result = await deleteMessageAsAdmin(report.message_id)
    reportSuccessMessage.value = result.message
    await loadReports()
  } catch (error) {
    reportErrorMessage.value = getErrorMessage(error, 'Could not delete reported message.')
  }
}

function formatDate(value) {
  if (!value) {
    return ''
  }

  return new Date(value).toLocaleString()
}

function gameStatusClass(status) {
  if (status === 'cancelled') {
    return 'bg-red-600 text-white ring-2 ring-red-200 shadow-sm'
  }

  if (status === 'completed') {
    return 'bg-slate-200 text-slate-700 ring-1 ring-slate-300'
  }

  return 'bg-emerald-500 text-white ring-2 ring-emerald-100 shadow-sm'
}

onMounted(() => {
  if (authState.user?.role === 'admin') {
    loadVenues().then(() => loadAdminGames())
    loadReports()
  }
})
</script>

<template>
  <section class="space-y-6">
    <div
      v-if="!authState.token"
      class="court-surface rounded-[2rem] border border-white p-6 shadow-2xl shadow-slate-200/70 ring-1 ring-blue-100 sm:p-8"
    >
      <div class="relative max-w-2xl">
        <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black uppercase tracking-wide text-blue-700 shadow-sm ring-1 ring-blue-100">
          Admin panel
        </p>
        <h1 class="mt-4 text-4xl font-black text-slate-950">Log in as admin to access this page.</h1>
        <RouterLink
          to="/login"
          class="mt-6 inline-flex rounded-full bg-blue-600 px-6 py-3 text-sm font-black text-white shadow-lg shadow-blue-100 hover:-translate-y-0.5 hover:bg-blue-700"
        >
          Log in
        </RouterLink>
      </div>
    </div>

    <div
      v-else-if="authState.user?.role !== 'admin'"
      class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-red-100"
    >
      <p class="text-sm font-black uppercase tracking-wide text-red-700">Access restricted</p>
      <h1 class="mt-2 text-3xl font-black text-slate-950">
        You do not have permission to access the admin panel.
      </h1>
    </div>

    <template v-else>
      <div class="court-surface rounded-[2rem] border border-white p-6 shadow-2xl shadow-slate-200/70 ring-1 ring-emerald-100 sm:p-8">
        <div class="relative flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black uppercase tracking-wide text-emerald-700 shadow-sm ring-1 ring-emerald-100">
              Admin venue control
            </p>
            <h1 class="mt-4 text-4xl font-black leading-tight text-slate-950 sm:text-5xl">
              Manage Courtie venues.
            </h1>
            <p class="mt-3 max-w-2xl text-slate-700">
              Add, update, and remove public sports venues that appear on the map and venue boards.
            </p>
          </div>
          <span class="rounded-full bg-slate-950 px-5 py-3 text-sm font-black text-white shadow-lg shadow-slate-200">
            {{ venues.length }} venues
          </span>
        </div>
      </div>

      <div v-if="successMessage" class="rounded-2xl bg-green-50 p-4 text-sm font-semibold text-green-700 ring-1 ring-green-100">
        {{ successMessage }}
      </div>
      <div v-if="errorMessage" class="rounded-2xl bg-red-50 p-4 text-sm font-semibold text-red-700 ring-1 ring-red-100">
        {{ errorMessage }}
      </div>

      <div class="grid gap-5 lg:grid-cols-[420px_minmax(0,1fr)]">
        <form class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-emerald-100" @submit.prevent="submitVenue">
          <p class="text-sm font-black uppercase tracking-wide text-emerald-700">
            {{ editingVenueId ? 'Edit venue' : 'Create venue' }}
          </p>
          <h2 class="mt-1 text-2xl font-black text-slate-950">
            {{ editingVenueId ? 'Update sports spot' : 'New sports spot' }}
          </h2>

          <div class="mt-5 space-y-4">
            <div>
              <label class="block text-sm font-bold text-slate-700" for="admin-name">Name</label>
              <input id="admin-name" v-model="form.name" class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100" type="text" />
            </div>

            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                <label class="block text-sm font-bold text-slate-700" for="admin-sport">Sport type</label>
                <input id="admin-sport" v-model="form.sport_type" class="mt-2 w-full rounded-2xl border border-slate-200 bg-blue-50/70 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100" type="text" />
              </div>
              <div>
                <label class="block text-sm font-bold text-slate-700" for="admin-condition">Condition</label>
                <select id="admin-condition" v-model="form.condition" class="mt-2 w-full rounded-2xl border border-slate-200 bg-orange-50/70 px-4 py-3 text-sm font-semibold focus:border-orange-500 focus:outline-none focus:ring-4 focus:ring-orange-100">
                  <option value="excellent">{{ formatLabel('excellent') }}</option>
                  <option value="good">{{ formatLabel('good') }}</option>
                  <option value="average">{{ formatLabel('average') }}</option>
                  <option value="needs repair">{{ formatLabel('needs repair') }}</option>
                </select>
              </div>
            </div>

            <div>
              <label class="block text-sm font-bold text-slate-700" for="admin-description">Description</label>
              <textarea id="admin-description" v-model="form.description" class="mt-2 min-h-24 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"></textarea>
            </div>

            <div>
              <label class="block text-sm font-bold text-slate-700" for="admin-address">Address</label>
              <input id="admin-address" v-model="form.address" class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100" type="text" />
            </div>

            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                <label class="block text-sm font-bold text-slate-700" for="admin-latitude">Latitude</label>
                <input id="admin-latitude" v-model="form.latitude" class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100" type="number" step="any" />
              </div>
              <div>
                <label class="block text-sm font-bold text-slate-700" for="admin-longitude">Longitude</label>
                <input id="admin-longitude" v-model="form.longitude" class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100" type="number" step="any" />
              </div>
            </div>
          </div>

          <div class="mt-5 flex flex-wrap gap-3">
            <button class="rounded-2xl bg-emerald-500 px-5 py-3 text-sm font-black text-white shadow-lg shadow-emerald-100 hover:-translate-y-0.5 hover:bg-emerald-600 disabled:cursor-not-allowed disabled:bg-slate-400" type="submit" :disabled="isSaving">
              {{ isSaving ? 'Saving...' : editingVenueId ? 'Save changes' : 'Create venue' }}
            </button>
            <button v-if="editingVenueId" class="rounded-2xl bg-slate-100 px-5 py-3 text-sm font-black text-slate-700 hover:bg-slate-200" type="button" @click="resetForm">
              Cancel edit
            </button>
          </div>
        </form>

        <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100">
          <div class="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p class="text-sm font-black uppercase tracking-wide text-blue-700">Venue list</p>
              <h2 class="mt-1 text-2xl font-black text-slate-950">Public sports spots</h2>
            </div>
            <button class="rounded-full bg-blue-50 px-4 py-2 text-sm font-black text-blue-700 ring-1 ring-blue-100 hover:bg-blue-100" type="button" @click="loadVenues">
              Refresh
            </button>
          </div>

          <p v-if="isLoading" class="mt-5 rounded-3xl bg-slate-50 p-4 text-sm text-slate-600 ring-1 ring-slate-100">
            Loading venues...
          </p>

          <div v-else class="mt-5 grid gap-3">
            <article
              v-for="venue in venues"
              :key="venue.id"
              class="rounded-3xl border border-slate-100 bg-gradient-to-r from-white to-blue-50/60 p-4 shadow-sm"
            >
              <div class="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <div class="flex flex-wrap items-center gap-2">
                    <span class="rounded-full bg-emerald-100 px-3 py-1 text-xs font-black tracking-wide text-emerald-800">
                      {{ formatLabel(venue.sport_type) }}
                    </span>
                    <span class="rounded-full bg-orange-100 px-3 py-1 text-xs font-black tracking-wide text-orange-800">
                      {{ formatLabel(venue.condition) }}
                    </span>
                  </div>
                  <h3 class="mt-3 text-lg font-black text-slate-950">{{ venue.name }}</h3>
                  <p class="mt-1 text-sm text-slate-600">{{ venue.address }}</p>
                  <p class="mt-3 text-xs font-semibold text-slate-500">
                    {{ venue.current_player_count }} playing · {{ venue.joining_count }} joining
                  </p>
                </div>

                <div class="flex shrink-0 flex-wrap gap-2">
                  <button class="rounded-full bg-white px-4 py-2 text-xs font-black text-blue-700 ring-1 ring-blue-100 hover:bg-blue-50" type="button" @click="fillForm(venue)">
                    Edit
                  </button>
                  <button class="rounded-full bg-red-50 px-4 py-2 text-xs font-black text-red-700 ring-1 ring-red-100 hover:bg-red-100" type="button" @click="removeVenue(venue)">
                    Delete
                  </button>
                </div>
              </div>
            </article>
          </div>
        </section>
      </div>

      <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-emerald-100">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p class="text-sm font-black uppercase tracking-wide text-emerald-700">Game control</p>
            <h2 class="mt-1 text-2xl font-black text-slate-950">Recent and upcoming games</h2>
            <p class="mt-2 max-w-2xl text-sm text-slate-600">
              Cancel or delete relevant scheduled activities without changing user profiles or venue data.
            </p>
          </div>
          <button
            class="rounded-full bg-emerald-50 px-4 py-2 text-sm font-black text-emerald-700 ring-1 ring-emerald-100 hover:bg-emerald-100"
            type="button"
            @click="loadAdminGames"
          >
            Refresh
          </button>
        </div>

        <div v-if="gameSuccessMessage" class="mt-4 rounded-2xl bg-green-50 p-4 text-sm font-semibold text-green-700 ring-1 ring-green-100">
          {{ gameSuccessMessage }}
        </div>
        <div v-if="gameErrorMessage" class="mt-4 rounded-2xl bg-red-50 p-4 text-sm font-semibold text-red-700 ring-1 ring-red-100">
          {{ gameErrorMessage }}
        </div>

        <p v-if="gamesLoading" class="mt-5 rounded-3xl bg-slate-50 p-4 text-sm text-slate-600 ring-1 ring-slate-100">
          Loading games...
        </p>

        <p v-else-if="games.length === 0" class="mt-5 rounded-3xl bg-slate-50 p-4 text-sm text-slate-700 ring-1 ring-slate-100">
          No relevant scheduled games right now.
        </p>

        <div v-else class="mt-5 grid gap-4 lg:grid-cols-2">
          <article
            v-for="game in games"
            :key="game.id"
            class="rounded-3xl border border-slate-100 bg-gradient-to-r from-white to-emerald-50/60 p-5 shadow-sm"
          >
            <div class="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
              <div class="min-w-0">
                <div class="flex flex-wrap items-center gap-2">
                  <span class="rounded-full bg-blue-100 px-3 py-1 text-xs font-black tracking-wide text-blue-800">
                    {{ formatLabel(game.sport_type) }}
                  </span>
                  <span
                    class="rounded-full px-3 py-1 text-xs font-black tracking-wide"
                    :class="gameStatusClass(game.status)"
                  >
                    {{ formatLabel(game.status) }}
                  </span>
                  <span class="rounded-full bg-orange-100 px-3 py-1 text-xs font-black tracking-wide text-orange-800">
                    {{ game.participants_count }} / {{ game.max_players }}
                  </span>
                </div>

                <h3 class="mt-3 text-lg font-black text-slate-950">{{ game.title }}</h3>
                <p class="mt-1 text-sm font-semibold text-slate-600">{{ formatDate(game.scheduled_at) }}</p>
                <p class="mt-2 text-xs font-semibold text-slate-500">
                  Created by @{{ game.created_by_username }}
                </p>
                <RouterLink
                  :to="`/venues/${game.venue.id}`"
                  class="mt-3 inline-flex rounded-full bg-white px-3 py-1 text-xs font-black text-blue-700 ring-1 ring-blue-100 hover:bg-blue-50"
                >
                  {{ game.venue.name }}
                </RouterLink>
              </div>

              <div class="flex shrink-0 flex-wrap gap-2">
                <button
                  v-if="game.status === 'open'"
                  class="rounded-full bg-orange-50 px-4 py-2 text-xs font-black text-orange-700 ring-1 ring-orange-100 hover:bg-orange-100"
                  type="button"
                  @click="cancelAdminGame(game)"
                >
                  Cancel
                </button>
                <button
                  class="rounded-full bg-red-50 px-4 py-2 text-xs font-black text-red-700 ring-1 ring-red-100 hover:bg-red-100"
                  type="button"
                  @click="removeAdminGame(game)"
                >
                  Delete
                </button>
              </div>
            </div>
          </article>
        </div>
      </section>

      <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-orange-100">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p class="text-sm font-black uppercase tracking-wide text-orange-700">Moderation</p>
            <h2 class="mt-1 text-2xl font-black text-slate-950">Open message reports</h2>
            <p class="mt-2 max-w-2xl text-sm text-slate-600">
              Review reports from players and take action on messages that make Courtie less safe.
            </p>
          </div>
          <button
            class="rounded-full bg-orange-50 px-4 py-2 text-sm font-black text-orange-700 ring-1 ring-orange-100 hover:bg-orange-100"
            type="button"
            @click="loadReports"
          >
            Refresh
          </button>
        </div>

        <div v-if="reportSuccessMessage" class="mt-4 rounded-2xl bg-green-50 p-4 text-sm font-semibold text-green-700 ring-1 ring-green-100">
          {{ reportSuccessMessage }}
        </div>
        <div v-if="reportErrorMessage" class="mt-4 rounded-2xl bg-red-50 p-4 text-sm font-semibold text-red-700 ring-1 ring-red-100">
          {{ reportErrorMessage }}
        </div>

        <p v-if="reportsLoading" class="mt-5 rounded-3xl bg-slate-50 p-4 text-sm text-slate-600 ring-1 ring-slate-100">
          Loading reports...
        </p>

        <p v-else-if="reports.length === 0" class="mt-5 rounded-3xl bg-emerald-50 p-4 text-sm font-semibold text-emerald-700 ring-1 ring-emerald-100">
          No open reports right now.
        </p>

        <div v-else class="mt-5 grid gap-4">
          <article
            v-for="report in reports"
            :key="report.id"
            class="rounded-3xl border border-orange-100 bg-gradient-to-r from-white to-orange-50/70 p-5 shadow-sm"
          >
            <div class="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div class="min-w-0">
                <div class="flex flex-wrap items-center gap-2">
                  <span class="rounded-full bg-orange-100 px-3 py-1 text-xs font-black tracking-wide text-orange-800">
                    {{ formatLabel(report.reason) }}
                  </span>
                  <span class="rounded-full bg-white px-3 py-1 text-xs font-black tracking-wide text-slate-600 ring-1 ring-slate-200">
                    {{ formatLabel(report.status) }}
                  </span>
                  <time class="text-xs font-semibold text-slate-500">
                    {{ formatDate(report.created_at) }}
                  </time>
                </div>

                <blockquote class="mt-4 rounded-2xl bg-white p-4 text-sm leading-6 text-slate-700 ring-1 ring-slate-100">
                  {{ report.message_text }}
                </blockquote>

                <div class="mt-4 grid gap-3 text-sm text-slate-600 sm:grid-cols-2 lg:grid-cols-4">
                  <p>
                    <span class="block text-xs font-black uppercase tracking-wide text-slate-400">Reporter</span>
                    @{{ report.reporter_username }}
                  </p>
                  <p>
                    <span class="block text-xs font-black uppercase tracking-wide text-slate-400">Author</span>
                    @{{ report.message_author_username }}
                  </p>
                  <p>
                    <span class="block text-xs font-black uppercase tracking-wide text-slate-400">Venue</span>
                    <RouterLink class="font-bold text-blue-700 hover:text-blue-800" :to="`/venues/${report.venue_id}`">
                      {{ report.venue_name }}
                    </RouterLink>
                  </p>
                  <p v-if="report.comment">
                    <span class="block text-xs font-black uppercase tracking-wide text-slate-400">Comment</span>
                    {{ report.comment }}
                  </p>
                </div>
              </div>

              <div class="flex shrink-0 flex-wrap gap-2">
                <button
                  class="rounded-full bg-emerald-500 px-4 py-2 text-xs font-black text-white shadow-sm hover:bg-emerald-600"
                  type="button"
                  @click="resolveReported(report)"
                >
                  Resolve
                </button>
                <button
                  class="rounded-full bg-red-50 px-4 py-2 text-xs font-black text-red-700 ring-1 ring-red-100 hover:bg-red-100"
                  type="button"
                  @click="removeReportedMessage(report)"
                >
                  Delete message
                </button>
              </div>
            </div>
          </article>
        </div>
      </section>
    </template>
  </section>
</template>
