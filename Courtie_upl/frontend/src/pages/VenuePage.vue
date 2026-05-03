<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import {
  cancelGame,
  createGame,
  deleteGame,
  getErrorMessage,
  getVenue,
  getVenueGames,
  joinGame,
  leaveGame,
  leaveVenueAsMe,
  updateGame,
} from '../api/api'
import { authState } from '../auth/auth'
import JoinForm from '../components/JoinForm.vue'
import MessageBoard from '../components/MessageBoard.vue'
import PlayerList from '../components/PlayerList.vue'
import { formatLabel } from '../utils/format'

const route = useRoute()
const venue = ref(null)
const isLoading = ref(true)
const errorMessage = ref('')
const leaveMessage = ref('')
const leaveError = ref('')
const isLeaving = ref(false)
const games = ref([])
const isGamesLoading = ref(false)
const isGameSaving = ref(false)
const isGameActionLoading = ref(false)
const gameMessage = ref('')
const gameError = ref('')
const editingGameId = ref(null)

const gameForm = reactive({
  title: '',
  description: '',
  scheduled_at: '',
  max_players: 10,
  required_skill: 'any',
})

const editGameForm = reactive({
  title: '',
  description: '',
  scheduled_at: '',
  max_players: 10,
  required_skill: 'any',
})

const venueId = computed(() => route.params.id)
const currentDateTimeLocal = computed(() => getLocalDateTimeInputValue())
const maxDateTimeLocal = computed(() => {
  return getLocalDateTimeInputValue(new Date(Date.now() + 14 * 24 * 60 * 60 * 1000))
})

async function loadVenue(showLoading = true) {
  const shouldShowLoading = showLoading || !venue.value

  if (shouldShowLoading) {
    isLoading.value = true
    errorMessage.value = ''
  }

  try {
    venue.value = await getVenue(venueId.value)
  } catch (error) {
    if (shouldShowLoading) {
      errorMessage.value = getErrorMessage(
        error,
        'Could not load this venue. Check that the backend is running.',
      )
    }
  } finally {
    if (shouldShowLoading) {
      isLoading.value = false
    }
  }
}

async function loadGames() {
  isGamesLoading.value = true
  gameError.value = ''

  try {
    games.value = await getVenueGames(venueId.value)
  } catch (error) {
    gameError.value = getErrorMessage(error, 'Could not load upcoming games.')
  } finally {
    isGamesLoading.value = false
  }
}

async function refreshVenue() {
  await loadVenue(false)
}

async function submitLeave() {
  leaveMessage.value = ''
  leaveError.value = ''

  if (!authState.token) {
    leaveError.value = 'Log in to leave this venue.'
    return
  }

  isLeaving.value = true

  try {
    const result = await leaveVenueAsMe(venueId.value)
    leaveMessage.value = result.message
    await refreshVenue()
  } catch (error) {
    leaveError.value = getErrorMessage(error, 'Could not leave this venue.')
  } finally {
    isLeaving.value = false
  }
}

function resetGameForm() {
  gameForm.title = ''
  gameForm.description = ''
  gameForm.scheduled_at = ''
  gameForm.max_players = 10
  gameForm.required_skill = 'any'
}

function validateScheduledTime(value) {
  const selectedDate = new Date(value)
  if (Number.isNaN(selectedDate.getTime())) {
    return false
  }

  const now = new Date()
  const latestAllowed = new Date(now.getTime() + 14 * 24 * 60 * 60 * 1000)
  return selectedDate >= now && selectedDate <= latestAllowed
}

async function submitGame() {
  gameMessage.value = ''
  gameError.value = ''

  if (!authState.token) {
    gameError.value = 'Log in to create a game.'
    return
  }

  if (!gameForm.title.trim() || !gameForm.scheduled_at) {
    gameError.value = 'Title and scheduled time are required.'
    return
  }

  if (!validateScheduledTime(gameForm.scheduled_at)) {
    gameError.value = 'Games can only be scheduled within the next 14 days.'
    return
  }

  const maxPlayers = Number(gameForm.max_players)
  if (!Number.isInteger(maxPlayers) || maxPlayers < 1) {
    gameError.value = 'Max players must be a positive number.'
    return
  }

  isGameSaving.value = true

  try {
    const result = await createGame(venueId.value, {
      title: gameForm.title.trim(),
      description: gameForm.description.trim() || null,
      scheduled_at: gameForm.scheduled_at,
      max_players: maxPlayers,
      required_skill: gameForm.required_skill,
    })
    gameMessage.value = result.message
    resetGameForm()
    await loadGames()
  } catch (error) {
    gameError.value = getErrorMessage(error, 'Could not create this game.')
  } finally {
    isGameSaving.value = false
  }
}

function startEditGame(game) {
  gameMessage.value = ''
  gameError.value = ''
  editingGameId.value = game.id
  editGameForm.title = game.title || ''
  editGameForm.description = game.description || ''
  editGameForm.scheduled_at = getLocalDateTimeInputValue(new Date(game.scheduled_at))
  editGameForm.max_players = game.max_players
  editGameForm.required_skill = game.required_skill || 'any'
}

function cancelEditGame() {
  editingGameId.value = null
  editGameForm.title = ''
  editGameForm.description = ''
  editGameForm.scheduled_at = ''
  editGameForm.max_players = 10
  editGameForm.required_skill = 'any'
}

async function submitGameUpdate(game) {
  gameMessage.value = ''
  gameError.value = ''

  if (!editGameForm.title.trim() || !editGameForm.scheduled_at) {
    gameError.value = 'Title and scheduled time are required.'
    return
  }

  if (!validateScheduledTime(editGameForm.scheduled_at)) {
    gameError.value = 'Games can only be scheduled within the next 14 days.'
    return
  }

  const maxPlayers = Number(editGameForm.max_players)
  if (!Number.isInteger(maxPlayers) || maxPlayers < 1) {
    gameError.value = 'Max players must be a positive number.'
    return
  }

  isGameActionLoading.value = true

  try {
    const result = await updateGame(game.id, {
      title: editGameForm.title.trim(),
      description: editGameForm.description.trim() || null,
      scheduled_at: editGameForm.scheduled_at,
      max_players: maxPlayers,
      required_skill: editGameForm.required_skill,
    })
    gameMessage.value = result.message
    cancelEditGame()
    await loadGames()
  } catch (error) {
    gameError.value = getErrorMessage(error, 'Could not update this game.')
  } finally {
    isGameActionLoading.value = false
  }
}

async function joinScheduledGame(game) {
  gameMessage.value = ''
  gameError.value = ''

  if (!authState.token) {
    gameError.value = 'Log in to join games.'
    return
  }

  isGameActionLoading.value = true

  try {
    const result = await joinGame(game.id)
    gameMessage.value = result.message
    await loadGames()
  } catch (error) {
    gameError.value = getErrorMessage(error, 'Could not join this game.')
  } finally {
    isGameActionLoading.value = false
  }
}

async function leaveScheduledGame(game) {
  gameMessage.value = ''
  gameError.value = ''
  isGameActionLoading.value = true

  try {
    const result = await leaveGame(game.id)
    gameMessage.value = result.message
    await loadGames()
  } catch (error) {
    gameError.value = getErrorMessage(error, 'Could not leave this game.')
  } finally {
    isGameActionLoading.value = false
  }
}

async function cancelScheduledGame(game) {
  gameMessage.value = ''
  gameError.value = ''

  if (!window.confirm('Cancel this game?')) {
    return
  }

  isGameActionLoading.value = true

  try {
    const result = await cancelGame(game.id)
    gameMessage.value = result.message
    await loadGames()
  } catch (error) {
    gameError.value = getErrorMessage(error, 'Could not cancel this game.')
  } finally {
    isGameActionLoading.value = false
  }
}

async function deleteScheduledGame(game) {
  gameMessage.value = ''
  gameError.value = ''

  if (!window.confirm('Delete this game? This action cannot be undone.')) {
    return
  }

  isGameActionLoading.value = true

  try {
    const result = await deleteGame(game.id)
    gameMessage.value = result.message
    if (editingGameId.value === game.id) {
      cancelEditGame()
    }
    await loadGames()
  } catch (error) {
    gameError.value = getErrorMessage(error, 'Could not delete this game.')
  } finally {
    isGameActionLoading.value = false
  }
}

function isParticipant(game) {
  return Boolean(
    authState.user?.username &&
      game.participants?.some((participant) => participant.username === authState.user.username),
  )
}

function canManageGame(game) {
  return Boolean(
    authState.user &&
      (game.created_by_username === authState.user.username || authState.user.role === 'admin'),
  )
}

function canEditGame(game) {
  return game.status === 'open' && canManageGame(game)
}

function canCancelGame(game) {
  return game.status === 'open' && canManageGame(game)
}

function canJoinGame(game) {
  return (
    game.status === 'open' &&
    !isParticipant(game) &&
    Number(game.participants_count) < Number(game.max_players)
  )
}

function getLocalDateTimeInputValue(date = new Date()) {
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60000)
  return localDate.toISOString().slice(0, 16)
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

function creatorDisplayName(game) {
  return game.created_by_display_name || game.created_by_username
}

function participantDisplayName(participant) {
  return participant.display_name || participant.username
}

onMounted(() => {
  loadVenue()
  loadGames()
})
watch(venueId, () => {
  gameMessage.value = ''
  gameError.value = ''
  resetGameForm()
  loadVenue()
  loadGames()
})
</script>

<template>
  <section class="space-y-7">
    <RouterLink to="/" class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-bold text-emerald-700 shadow-sm ring-1 ring-emerald-100 hover:-translate-y-0.5 hover:bg-emerald-50 hover:text-emerald-900">
      Back to venues
    </RouterLink>

    <div v-if="isLoading" class="rounded-3xl border border-slate-200 bg-white p-6 text-slate-600 shadow-xl shadow-slate-200/70">
      Loading venue...
    </div>

    <div v-else-if="errorMessage" class="rounded-3xl border border-red-200 bg-red-50 p-5 text-sm text-red-700 shadow-sm">
      {{ errorMessage }}
    </div>

    <template v-else-if="venue">
      <section class="grid gap-5 lg:grid-cols-[minmax(0,1fr)_340px]">
        <div class="court-surface rounded-[2rem] border border-white p-6 shadow-2xl shadow-slate-200/80 ring-1 ring-emerald-100 sm:p-8">
          <div class="relative">
            <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black tracking-wide text-emerald-700 shadow-sm ring-1 ring-emerald-100">
              {{ formatLabel(venue.sport_type) }}
            </p>
            <h1 class="mt-4 text-3xl font-black leading-tight text-slate-950 sm:text-5xl">{{ venue.name }}</h1>
            <p class="mt-4 max-w-3xl text-base leading-7 text-slate-700">{{ venue.description }}</p>
          </div>

          <dl class="relative mt-6 grid gap-3 text-sm sm:grid-cols-2">
            <div class="rounded-3xl bg-white/86 p-4 shadow-sm ring-1 ring-slate-100">
              <dt class="font-black uppercase tracking-wide text-slate-500">Address</dt>
              <dd class="mt-1 font-semibold text-slate-900">{{ venue.address }}</dd>
            </div>
            <div class="rounded-3xl bg-white/86 p-4 shadow-sm ring-1 ring-slate-100">
              <dt class="font-black uppercase tracking-wide text-slate-500">Condition</dt>
              <dd class="mt-1 font-semibold text-slate-900">{{ formatLabel(venue.condition) }}</dd>
            </div>
            <div class="activity-pulse rounded-3xl bg-emerald-500 p-4 text-white shadow-lg shadow-emerald-100">
              <dt class="font-black uppercase tracking-wide">Currently playing</dt>
              <dd class="mt-1 text-3xl font-black">{{ venue.current_player_count }}</dd>
            </div>
            <div class="rounded-3xl bg-orange-500 p-4 text-white shadow-lg shadow-orange-100">
              <dt class="font-black uppercase tracking-wide">Planning to join</dt>
              <dd class="mt-1 text-3xl font-black">{{ venue.joining_count }}</dd>
            </div>
          </dl>
        </div>

        <div class="rounded-[2rem] border border-white bg-white p-6 text-sm leading-6 text-slate-700 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100">
          <p class="text-sm font-black uppercase tracking-wide text-blue-700">Courtie safety</p>
          <p class="mt-1 text-xl font-black text-slate-950">Privacy-first coordination</p>
          <p class="mt-3">
            Courtie stores only minimal coordination data: username, skill level, age group, venue status, and venue messages.
            It does not store real names, emails, phone numbers, or exact location history.
          </p>
        </div>
      </section>

      <section class="grid gap-5 lg:grid-cols-[minmax(0,1fr)_380px]">
        <PlayerList :players="venue.players || []" />

        <div class="space-y-5">
          <JoinForm :venue-id="venue.id" @completed="refreshVenue" />

          <form class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-orange-100" @submit.prevent="submitLeave">
            <p class="text-sm font-black uppercase tracking-wide text-orange-700">Status control</p>
            <h2 class="mt-1 text-xl font-black text-slate-950">Leave venue</h2>
            <p class="mt-1 text-sm text-slate-600">
              Leave this venue as your logged-in Courtie account.
            </p>

            <div v-if="!authState.token" class="mt-4 rounded-3xl bg-orange-50 p-4 ring-1 ring-orange-100">
              <p class="text-sm font-bold text-orange-800">Log in to leave this venue.</p>
              <RouterLink
                to="/login"
                class="mt-3 inline-flex rounded-full bg-orange-500 px-5 py-2 text-sm font-black text-white shadow-sm hover:bg-orange-600"
              >
                Log in
              </RouterLink>
            </div>

            <button
              v-else
              class="mt-4 w-full rounded-2xl bg-orange-500 px-4 py-3 text-sm font-black text-white shadow-lg shadow-orange-100 transition hover:bg-orange-600 disabled:cursor-not-allowed disabled:bg-slate-400"
              type="submit"
              :disabled="isLeaving"
            >
              {{ isLeaving ? 'Leaving...' : 'Leave venue' }}
            </button>

            <p v-if="leaveMessage" class="mt-3 rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700">
              {{ leaveMessage }}
            </p>
            <p v-if="leaveError" class="mt-3 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
              {{ leaveError }}
            </p>
          </form>
        </div>
      </section>

      <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100">
        <div class="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p class="text-sm font-black uppercase tracking-wide text-blue-700">Planned games</p>
            <h2 class="mt-1 text-2xl font-black text-slate-950">Upcoming games</h2>
            <p class="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
              Create or join planned informal activities at this venue. This is separate from who is playing right now.
            </p>
          </div>
          <span class="rounded-full bg-blue-50 px-4 py-2 text-sm font-black text-blue-700 ring-1 ring-blue-100">
            {{ games.length }} upcoming
          </span>
        </div>

        <div class="mt-5 grid gap-5 lg:grid-cols-[380px_minmax(0,1fr)]">
          <div class="rounded-3xl bg-gradient-to-br from-emerald-50 to-blue-50 p-4 ring-1 ring-emerald-100">
            <p class="text-sm font-black uppercase tracking-wide text-emerald-700">Create game</p>
            <h3 class="mt-1 text-xl font-black text-slate-950">Plan a session</h3>
            <p class="mt-2 text-xs font-semibold leading-5 text-slate-600">
              You can create one active event at a time.
            </p>

            <div v-if="!authState.token" class="mt-4 rounded-3xl bg-white p-4 ring-1 ring-blue-100">
              <p class="text-sm font-bold text-blue-800">Log in to create a game.</p>
              <RouterLink
                to="/login"
                class="mt-3 inline-flex rounded-full bg-blue-600 px-5 py-2 text-sm font-black text-white shadow-sm hover:bg-blue-700"
              >
                Log in
              </RouterLink>
            </div>

            <form v-else class="mt-4 space-y-3" @submit.prevent="submitGame">
              <div>
                <label class="block text-sm font-bold text-slate-700" for="game-title">Title</label>
                <input
                  id="game-title"
                  v-model="gameForm.title"
                  class="mt-2 w-full rounded-2xl border border-white bg-white px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
                  maxlength="120"
                  type="text"
                  placeholder="Evening football match"
                />
              </div>

              <div class="grid gap-3 sm:grid-cols-2">
                <div class="rounded-2xl bg-white px-4 py-3 ring-1 ring-blue-100">
                  <p class="text-sm font-bold text-slate-700">Sport type</p>
                  <p class="mt-2 inline-flex rounded-full bg-blue-100 px-3 py-1 text-xs font-black tracking-wide text-blue-800">
                    {{ formatLabel(venue.sport_type) }}
                  </p>
                  <p class="mt-2 text-xs font-semibold leading-5 text-slate-500">
                    Games created here automatically use this venue's sport type.
                  </p>
                </div>
                <div>
                  <label class="block text-sm font-bold text-slate-700" for="game-max">Max players</label>
                  <input
                    id="game-max"
                    v-model="gameForm.max_players"
                    class="mt-2 w-full rounded-2xl border border-white bg-white px-4 py-3 text-sm focus:border-orange-500 focus:outline-none focus:ring-4 focus:ring-orange-100"
                    min="1"
                    max="100"
                    type="number"
                  />
                </div>
              </div>

              <div>
                <label class="block text-sm font-bold text-slate-700" for="game-time">Scheduled time</label>
                <input
                  id="game-time"
                  v-model="gameForm.scheduled_at"
                  class="mt-2 w-full rounded-2xl border border-white bg-white px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
                  :min="currentDateTimeLocal"
                  :max="maxDateTimeLocal"
                  type="datetime-local"
                />
                <p class="mt-2 text-xs font-semibold text-slate-500">
                  Games can be scheduled up to 14 days ahead.
                </p>
              </div>

              <div>
                <label class="block text-sm font-bold text-slate-700" for="game-skill">Required skill</label>
                <select
                  id="game-skill"
                  v-model="gameForm.required_skill"
                  class="mt-2 w-full rounded-2xl border border-white bg-white px-4 py-3 text-sm font-semibold focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
                >
                  <option value="any">{{ formatLabel('any') }}</option>
                  <option value="beginner">{{ formatLabel('beginner') }}</option>
                  <option value="intermediate">{{ formatLabel('intermediate') }}</option>
                  <option value="advanced">{{ formatLabel('advanced') }}</option>
                </select>
              </div>

              <div>
                <label class="block text-sm font-bold text-slate-700" for="game-description">Description</label>
                <textarea
                  id="game-description"
                  v-model="gameForm.description"
                  class="mt-2 min-h-24 w-full rounded-2xl border border-white bg-white px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
                  maxlength="500"
                  placeholder="Optional details: format, meeting point, or equipment"
                ></textarea>
              </div>

              <button
                class="w-full rounded-2xl bg-emerald-500 px-5 py-3 text-sm font-black text-white shadow-lg shadow-emerald-100 transition hover:-translate-y-0.5 hover:bg-emerald-600 disabled:cursor-not-allowed disabled:bg-slate-400"
                type="submit"
                :disabled="isGameSaving"
              >
                {{ isGameSaving ? 'Creating...' : 'Create game' }}
              </button>
            </form>
          </div>

          <div class="space-y-3">
            <div v-if="gameMessage" class="rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700 ring-1 ring-green-100">
              {{ gameMessage }}
            </div>
            <div v-if="gameError" class="rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700 ring-1 ring-red-100">
              {{ gameError }}
            </div>

            <p v-if="isGamesLoading" class="rounded-3xl bg-slate-50 p-4 text-sm text-slate-600 ring-1 ring-slate-100">
              Loading upcoming games...
            </p>

            <p v-else-if="games.length === 0" class="rounded-3xl bg-slate-50 p-4 text-sm text-slate-700 ring-1 ring-slate-100">
              No upcoming games yet. Start one when you want to gather players here.
            </p>

            <template v-else>
              <article
                v-for="game in games"
                :key="game.id"
                class="rounded-3xl border border-slate-100 bg-gradient-to-r from-white to-blue-50/70 p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-lg hover:shadow-blue-100"
              >
                <div class="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
                  <div class="min-w-0">
                    <div class="flex flex-wrap items-center gap-2">
                      <span class="rounded-full bg-emerald-100 px-3 py-1 text-xs font-black tracking-wide text-emerald-800">
                        {{ formatLabel(game.sport_type) }}
                      </span>
                      <span class="rounded-full bg-orange-100 px-3 py-1 text-xs font-black tracking-wide text-orange-800">
                        {{ formatLabel(game.required_skill) }}
                      </span>
                      <span
                        class="rounded-full px-3 py-1 text-xs font-black tracking-wide"
                        :class="gameStatusClass(game.status)"
                      >
                        {{ formatLabel(game.status) }}
                      </span>
                    </div>

                    <h3 class="mt-3 text-xl font-black text-slate-950">{{ game.title }}</h3>
                    <p v-if="game.description" class="mt-2 text-sm leading-6 text-slate-600">
                      {{ game.description }}
                    </p>

                    <div class="mt-4 grid gap-3 text-sm sm:grid-cols-3">
                      <div class="rounded-2xl bg-white p-3 ring-1 ring-slate-100">
                        <p class="text-xs font-black uppercase tracking-wide text-slate-400">Time</p>
                        <p class="mt-1 font-bold text-slate-800">{{ formatDate(game.scheduled_at) }}</p>
                      </div>
                      <div class="rounded-2xl bg-white p-3 ring-1 ring-slate-100">
                        <p class="text-xs font-black uppercase tracking-wide text-slate-400">Players</p>
                        <p class="mt-1 font-bold text-slate-800">
                          {{ game.participants_count }} / {{ game.max_players }}
                        </p>
                      </div>
                      <div class="rounded-2xl bg-white p-3 ring-1 ring-slate-100">
                        <p class="text-xs font-black uppercase tracking-wide text-slate-400">Creator</p>
                        <RouterLink
                          :to="`/users/${game.created_by_username}`"
                          class="mt-1 block font-bold text-slate-800 hover:text-blue-700"
                        >
                          {{ creatorDisplayName(game) }}
                        </RouterLink>
                        <p class="text-xs font-bold text-slate-500">@{{ game.created_by_username }}</p>
                      </div>
                    </div>

                    <div v-if="game.participants?.length" class="mt-4 flex flex-wrap gap-2">
                      <span
                        v-for="participant in game.participants"
                        :key="participant.id"
                        class="rounded-full bg-white px-3 py-1 text-xs font-black text-slate-600 ring-1 ring-slate-200 hover:bg-blue-50 hover:text-blue-700"
                      >
                        <RouterLink :to="`/users/${participant.username}`">
                          {{ participantDisplayName(participant) }}
                          <span class="font-bold text-slate-400">@{{ participant.username }}</span>
                        </RouterLink>
                      </span>
                    </div>

                    <form
                      v-if="editingGameId === game.id"
                      class="mt-4 rounded-3xl bg-white p-4 ring-1 ring-blue-100"
                      @submit.prevent="submitGameUpdate(game)"
                    >
                      <div class="flex flex-wrap items-center justify-between gap-2">
                        <div>
                          <p class="text-xs font-black uppercase tracking-wide text-blue-700">Edit game</p>
                          <p class="mt-1 text-sm font-semibold text-slate-600">
                            Sport type stays linked to this venue:
                            <span class="font-black text-blue-800">{{ formatLabel(game.sport_type) }}</span>
                          </p>
                        </div>
                        <button
                          class="rounded-full bg-slate-100 px-3 py-1 text-xs font-black text-slate-600 hover:bg-slate-200"
                          type="button"
                          @click="cancelEditGame"
                        >
                          Cancel edit
                        </button>
                      </div>

                      <div class="mt-4 grid gap-3 sm:grid-cols-2">
                        <div>
                          <label class="block text-sm font-bold text-slate-700" :for="`edit-title-${game.id}`">Title</label>
                          <input
                            :id="`edit-title-${game.id}`"
                            v-model="editGameForm.title"
                            class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
                            maxlength="120"
                            type="text"
                          />
                        </div>
                        <div>
                          <label class="block text-sm font-bold text-slate-700" :for="`edit-max-${game.id}`">Max players</label>
                          <input
                            :id="`edit-max-${game.id}`"
                            v-model="editGameForm.max_players"
                            class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-orange-500 focus:outline-none focus:ring-4 focus:ring-orange-100"
                            min="1"
                            max="100"
                            type="number"
                          />
                        </div>
                      </div>

                      <div class="mt-3 grid gap-3 sm:grid-cols-2">
                        <div>
                          <label class="block text-sm font-bold text-slate-700" :for="`edit-time-${game.id}`">Scheduled time</label>
                          <input
                            :id="`edit-time-${game.id}`"
                            v-model="editGameForm.scheduled_at"
                            class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
                            :min="currentDateTimeLocal"
                            :max="maxDateTimeLocal"
                            type="datetime-local"
                          />
                        </div>
                        <div>
                          <label class="block text-sm font-bold text-slate-700" :for="`edit-skill-${game.id}`">Required skill</label>
                          <select
                            :id="`edit-skill-${game.id}`"
                            v-model="editGameForm.required_skill"
                            class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm font-semibold focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
                          >
                            <option value="any">{{ formatLabel('any') }}</option>
                            <option value="beginner">{{ formatLabel('beginner') }}</option>
                            <option value="intermediate">{{ formatLabel('intermediate') }}</option>
                            <option value="advanced">{{ formatLabel('advanced') }}</option>
                          </select>
                        </div>
                      </div>

                      <div class="mt-3">
                        <label class="block text-sm font-bold text-slate-700" :for="`edit-description-${game.id}`">Description</label>
                        <textarea
                          :id="`edit-description-${game.id}`"
                          v-model="editGameForm.description"
                          class="mt-2 min-h-24 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
                          maxlength="500"
                        ></textarea>
                      </div>

                      <button
                        class="mt-3 rounded-full bg-blue-600 px-5 py-2 text-xs font-black text-white shadow-sm hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-400"
                        type="submit"
                        :disabled="isGameActionLoading"
                      >
                        {{ isGameActionLoading ? 'Saving...' : 'Save game' }}
                      </button>
                    </form>
                  </div>

                  <div class="flex shrink-0 flex-wrap gap-2">
                    <button
                      v-if="canEditGame(game) && editingGameId !== game.id"
                      class="rounded-full bg-white px-4 py-2 text-xs font-black text-blue-700 ring-1 ring-blue-100 hover:bg-blue-50 disabled:cursor-not-allowed disabled:bg-slate-100"
                      type="button"
                      :disabled="isGameActionLoading"
                      @click="startEditGame(game)"
                    >
                      Edit
                    </button>
                    <button
                      v-if="canJoinGame(game)"
                      class="rounded-full bg-emerald-500 px-4 py-2 text-xs font-black text-white shadow-sm hover:bg-emerald-600 disabled:cursor-not-allowed disabled:bg-slate-400"
                      type="button"
                      :disabled="isGameActionLoading"
                      @click="joinScheduledGame(game)"
                    >
                      Join game
                    </button>
                    <button
                      v-if="isParticipant(game)"
                      class="rounded-full bg-white px-4 py-2 text-xs font-black text-orange-700 ring-1 ring-orange-100 hover:bg-orange-50 disabled:cursor-not-allowed disabled:bg-slate-100"
                      type="button"
                      :disabled="isGameActionLoading"
                      @click="leaveScheduledGame(game)"
                    >
                      Leave game
                    </button>
                    <button
                      v-if="canCancelGame(game)"
                      class="rounded-full bg-red-50 px-4 py-2 text-xs font-black text-red-700 ring-1 ring-red-100 hover:bg-red-100 disabled:cursor-not-allowed disabled:bg-slate-100"
                      type="button"
                      :disabled="isGameActionLoading"
                      @click="cancelScheduledGame(game)"
                    >
                      Cancel
                    </button>
                    <button
                      v-if="canManageGame(game)"
                      class="rounded-full bg-red-50 px-4 py-2 text-xs font-black text-red-700 ring-1 ring-red-100 hover:bg-red-100 disabled:cursor-not-allowed disabled:bg-slate-100"
                      type="button"
                      :disabled="isGameActionLoading"
                      @click="deleteScheduledGame(game)"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </article>
            </template>
          </div>
        </div>
      </section>

      <MessageBoard :venue-id="venue.id" @message-created="refreshVenue" />
    </template>
  </section>
</template>
