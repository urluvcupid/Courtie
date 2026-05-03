<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import {
  cancelGame,
  deleteGame,
  deleteMyMessage,
  getErrorMessage,
  getMyActivity,
  getMyCreatedGames,
  getMyGames,
  getMyMessages,
  getMyProfile,
  leaveGame,
  updateGame,
  updateMyProfile,
} from '../api/api'
import { authState, logout, updateStoredUser } from '../auth/auth'
import { formatLabel } from '../utils/format'

const profile = ref(null)
const currentActivity = ref(null)
const myGames = ref([])
const myCreatedGames = ref([])
const myMessages = ref([])
const isLoading = ref(false)
const isSaving = ref(false)
const successMessage = ref('')
const errorMessage = ref('')
const activityError = ref('')
const gameSuccess = ref('')
const gameError = ref('')
const createdGameSuccess = ref('')
const createdGameError = ref('')
const editingCreatedGameId = ref(null)
const messageSuccess = ref('')
const messageError = ref('')

const form = reactive({
  display_name: '',
  age_group: '18_plus',
  default_skill: 'beginner',
  favorite_sport: '',
})

const createdGameForm = reactive({
  title: '',
  description: '',
  scheduled_at: '',
  max_players: 10,
  required_skill: 'any',
})

const currentDateTimeLocal = computed(() => getLocalDateTimeInputValue())
const maxDateTimeLocal = computed(() => {
  return getLocalDateTimeInputValue(new Date(Date.now() + 14 * 24 * 60 * 60 * 1000))
})

function fillForm(user) {
  form.display_name = user.display_name || ''
  form.age_group = user.age_group || '18_plus'
  form.default_skill = user.default_skill || 'beginner'
  form.favorite_sport = user.favorite_sport || ''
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

function getLocalDateTimeInputValue(date = new Date()) {
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60000)
  return localDate.toISOString().slice(0, 16)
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

async function refreshGameSections() {
  const [gamesResult, createdGamesResult] = await Promise.all([
    getMyGames(),
    getMyCreatedGames(),
  ])
  myGames.value = gamesResult.games || []
  myCreatedGames.value = createdGamesResult.games || []
}

async function loadProfile() {
  if (!authState.token) {
    return
  }

  isLoading.value = true
  errorMessage.value = ''
  activityError.value = ''
  gameError.value = ''
  createdGameError.value = ''
  messageError.value = ''

  try {
    const user = await getMyProfile()
    const activity = await getMyActivity()
    const gamesResult = await getMyGames()
    const createdGamesResult = await getMyCreatedGames()
    const messagesResult = await getMyMessages()
    profile.value = user
    currentActivity.value = activity.current_activity
    myGames.value = gamesResult.games || []
    myCreatedGames.value = createdGamesResult.games || []
    myMessages.value = messagesResult.messages || []
    updateStoredUser(user)
    fillForm(user)
  } catch (error) {
    if (error?.response?.status === 401) {
      logout()
      profile.value = null
      currentActivity.value = null
      myGames.value = []
      myCreatedGames.value = []
      myMessages.value = []
    } else {
      errorMessage.value = getErrorMessage(error, 'Could not load your profile.')
    }
  } finally {
    isLoading.value = false
  }
}

async function submitProfile() {
  successMessage.value = ''
  errorMessage.value = ''
  isSaving.value = true

  try {
    const updated = await updateMyProfile({
      display_name: form.display_name.trim(),
      age_group: form.age_group,
      default_skill: form.default_skill,
      favorite_sport: form.favorite_sport.trim() || null,
    })

    profile.value = updated
    updateStoredUser(updated)
    fillForm(updated)
    successMessage.value = 'Profile updated successfully.'
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not update your profile.')
  } finally {
    isSaving.value = false
  }
}

function startEditCreatedGame(game) {
  createdGameSuccess.value = ''
  createdGameError.value = ''
  editingCreatedGameId.value = game.id
  createdGameForm.title = game.title || ''
  createdGameForm.description = game.description || ''
  createdGameForm.scheduled_at = getLocalDateTimeInputValue(new Date(game.scheduled_at))
  createdGameForm.max_players = game.max_players
  createdGameForm.required_skill = game.required_skill || 'any'
}

function cancelEditCreatedGame() {
  editingCreatedGameId.value = null
  createdGameForm.title = ''
  createdGameForm.description = ''
  createdGameForm.scheduled_at = ''
  createdGameForm.max_players = 10
  createdGameForm.required_skill = 'any'
}

async function submitCreatedGameUpdate(game) {
  createdGameSuccess.value = ''
  createdGameError.value = ''

  if (!createdGameForm.title.trim() || !createdGameForm.scheduled_at) {
    createdGameError.value = 'Title and scheduled time are required.'
    return
  }

  if (!validateScheduledTime(createdGameForm.scheduled_at)) {
    createdGameError.value = 'Games can only be scheduled within the next 14 days.'
    return
  }

  const maxPlayers = Number(createdGameForm.max_players)
  if (!Number.isInteger(maxPlayers) || maxPlayers < 1) {
    createdGameError.value = 'Max players must be a positive number.'
    return
  }

  try {
    const result = await updateGame(game.id, {
      title: createdGameForm.title.trim(),
      description: createdGameForm.description.trim() || null,
      scheduled_at: createdGameForm.scheduled_at,
      max_players: maxPlayers,
      required_skill: createdGameForm.required_skill,
    })
    createdGameSuccess.value = result.message
    cancelEditCreatedGame()
    await refreshGameSections()
  } catch (error) {
    createdGameError.value = getErrorMessage(error, 'Could not update this game.')
  }
}

async function cancelCreatedGame(game) {
  createdGameSuccess.value = ''
  createdGameError.value = ''

  if (!window.confirm('Cancel this game?')) {
    return
  }

  try {
    const result = await cancelGame(game.id)
    createdGameSuccess.value = result.message
    await refreshGameSections()
  } catch (error) {
    createdGameError.value = getErrorMessage(error, 'Could not cancel this game.')
  }
}

async function deleteCreatedGame(game) {
  createdGameSuccess.value = ''
  createdGameError.value = ''

  if (!window.confirm('Delete this game? This action cannot be undone.')) {
    return
  }

  try {
    const result = await deleteGame(game.id)
    createdGameSuccess.value = result.message
    if (editingCreatedGameId.value === game.id) {
      cancelEditCreatedGame()
    }
    await refreshGameSections()
  } catch (error) {
    createdGameError.value = getErrorMessage(error, 'Could not delete this game.')
  }
}

async function leaveScheduledGame(game) {
  gameSuccess.value = ''
  gameError.value = ''

  try {
    const result = await leaveGame(game.id)
    gameSuccess.value = result.message
    await refreshGameSections()
  } catch (error) {
    gameError.value = getErrorMessage(error, 'Could not leave this game.')
  }
}

async function deleteMessage(messageId) {
  messageSuccess.value = ''
  messageError.value = ''

  if (!window.confirm('Delete this message?')) {
    return
  }

  try {
    const result = await deleteMyMessage(messageId)
    myMessages.value = myMessages.value.filter((message) => message.id !== messageId)
    messageSuccess.value = result.message
  } catch (error) {
    messageError.value = getErrorMessage(error, 'Could not delete this message.')
  }
}

onMounted(loadProfile)
</script>

<template>
  <section class="space-y-6">
    <div
      v-if="!authState.token"
      class="court-surface rounded-[2rem] border border-white p-6 shadow-2xl shadow-slate-200/70 ring-1 ring-blue-100 sm:p-8"
    >
      <div class="relative max-w-2xl">
        <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black uppercase tracking-wide text-blue-700 shadow-sm ring-1 ring-blue-100">
          Player profile
        </p>
        <h1 class="mt-4 text-4xl font-black text-slate-950">Log in to manage your Courtie profile.</h1>
        <p class="mt-4 text-slate-700">
          Your profile keeps only lightweight coordination details: display name, age group, skill, and favorite sport.
        </p>
        <RouterLink
          to="/login"
          class="mt-6 inline-flex rounded-full bg-blue-600 px-6 py-3 text-sm font-black text-white shadow-lg shadow-blue-100 hover:-translate-y-0.5 hover:bg-blue-700"
        >
          Log in
        </RouterLink>
      </div>
    </div>

    <div v-else-if="isLoading" class="rounded-3xl border border-slate-200 bg-white p-6 text-slate-600 shadow-xl shadow-slate-200/70">
      Loading profile...
    </div>

    <template v-else-if="profile">
      <div class="court-surface rounded-[2rem] border border-white p-6 shadow-2xl shadow-slate-200/70 ring-1 ring-emerald-100 sm:p-8">
        <div class="relative grid gap-5 lg:grid-cols-[minmax(0,1fr)_320px] lg:items-end">
          <div>
            <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black uppercase tracking-wide text-emerald-700 shadow-sm ring-1 ring-emerald-100">
              Courtie profile
            </p>
            <h1 class="mt-4 text-4xl font-black leading-tight text-slate-950 sm:text-5xl">
              {{ profile.display_name }}
            </h1>
            <p class="mt-3 text-slate-700">@{{ profile.username }}</p>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div class="rounded-3xl bg-white/88 p-4 shadow-sm ring-1 ring-blue-100">
              <p class="text-xs font-black uppercase tracking-wide text-blue-600">skill</p>
              <p class="mt-1 font-black text-slate-950">{{ formatLabel(profile.default_skill) }}</p>
            </div>
            <div class="rounded-3xl bg-white/88 p-4 shadow-sm ring-1 ring-orange-100">
              <p class="text-xs font-black uppercase tracking-wide text-orange-600">sport</p>
              <p class="mt-1 font-black text-slate-950">{{ formatLabel(profile.favorite_sport, 'Not set') }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="grid gap-5 lg:grid-cols-[340px_minmax(0,1fr)]">
        <aside class="space-y-5">
          <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100">
            <p class="text-sm font-black uppercase tracking-wide text-blue-700">Account info</p>
            <dl class="mt-4 space-y-3 text-sm">
              <div class="rounded-2xl bg-slate-50 p-3">
                <dt class="font-bold text-slate-500">Username</dt>
                <dd class="mt-1 font-black text-slate-950">{{ profile.username }}</dd>
              </div>
              <div class="rounded-2xl bg-emerald-50 p-3">
                <dt class="font-bold text-emerald-700">Age group</dt>
                <dd class="mt-1 font-black text-emerald-950">{{ formatLabel(profile.age_group) }}</dd>
              </div>
              <div class="rounded-2xl bg-orange-50 p-3">
                <dt class="font-bold text-orange-700">Role</dt>
                <dd class="mt-1 font-black text-orange-950">{{ formatLabel(profile.role) }}</dd>
              </div>
              <div class="rounded-2xl bg-blue-50 p-3">
                <dt class="font-bold text-blue-700">Created</dt>
                <dd class="mt-1 font-semibold text-blue-950">{{ formatDate(profile.created_at) }}</dd>
              </div>
            </dl>
          </section>

          <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-emerald-100">
            <p class="text-sm font-black uppercase tracking-wide text-emerald-700">My current activity</p>

            <div v-if="currentActivity" class="mt-4 rounded-3xl bg-emerald-50 p-4 ring-1 ring-emerald-100">
              <h2 class="text-xl font-black text-slate-950">{{ currentActivity.venue.name }}</h2>
              <dl class="mt-3 space-y-2 text-sm">
                <div class="flex justify-between gap-3">
                  <dt class="font-bold text-slate-500">Status</dt>
                  <dd class="font-black text-emerald-800">{{ formatLabel(currentActivity.status) }}</dd>
                </div>
                <div class="flex justify-between gap-3">
                  <dt class="font-bold text-slate-500">Skill</dt>
                  <dd class="font-black text-blue-800">{{ formatLabel(currentActivity.skill) }}</dd>
                </div>
                <div class="flex justify-between gap-3">
                  <dt class="font-bold text-slate-500">Joined</dt>
                  <dd class="text-right font-semibold text-slate-700">{{ formatDate(currentActivity.joined_at) }}</dd>
                </div>
              </dl>
              <RouterLink
                :to="`/venues/${currentActivity.venue.id}`"
                class="mt-4 inline-flex rounded-full bg-emerald-500 px-5 py-2 text-sm font-black text-white shadow-sm hover:bg-emerald-600"
              >
                Open venue
              </RouterLink>
            </div>

            <div v-else class="mt-4 rounded-3xl bg-slate-50 p-4 text-sm text-slate-700 ring-1 ring-slate-100">
              You are not active at any venue right now. Explore venues to join a game.
              <RouterLink to="/" class="mt-3 inline-flex font-black text-emerald-700 hover:text-emerald-900">
                Explore venues
              </RouterLink>
            </div>

            <p v-if="activityError" class="mt-4 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
              {{ activityError }}
            </p>
          </section>
        </aside>

        <form class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-emerald-100" @submit.prevent="submitProfile">
          <p class="text-sm font-black uppercase tracking-wide text-emerald-700">Edit profile</p>
          <h2 class="mt-1 text-2xl font-black text-slate-950">Sports preferences</h2>

          <div class="mt-5 grid gap-4 sm:grid-cols-2">
            <div>
              <label class="block text-sm font-bold text-slate-700" for="profile-display">
                Display name
              </label>
              <input
                id="profile-display"
                v-model="form.display_name"
                class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
                type="text"
              />
            </div>

            <div>
              <label class="block text-sm font-bold text-slate-700" for="profile-sport">
                Favorite sport
              </label>
              <input
                id="profile-sport"
                v-model="form.favorite_sport"
                class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
                type="text"
              />
            </div>

            <div>
              <label class="block text-sm font-bold text-slate-700" for="profile-age">
                Age group
              </label>
              <select
                id="profile-age"
                v-model="form.age_group"
                class="mt-2 w-full rounded-2xl border border-slate-200 bg-orange-50/70 px-4 py-3 text-sm font-semibold focus:border-orange-500 focus:outline-none focus:ring-4 focus:ring-orange-100"
              >
                <option value="under_18">{{ formatLabel('under_18') }}</option>
                <option value="18_plus">{{ formatLabel('18_plus') }}</option>
              </select>
            </div>

            <div>
              <label class="block text-sm font-bold text-slate-700" for="profile-skill">
                Default skill
              </label>
              <select
                id="profile-skill"
                v-model="form.default_skill"
                class="mt-2 w-full rounded-2xl border border-slate-200 bg-blue-50/70 px-4 py-3 text-sm font-semibold focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
              >
                <option value="beginner">{{ formatLabel('beginner') }}</option>
                <option value="intermediate">{{ formatLabel('intermediate') }}</option>
                <option value="advanced">{{ formatLabel('advanced') }}</option>
              </select>
            </div>
          </div>

          <button
            class="mt-5 rounded-2xl bg-emerald-500 px-5 py-3 text-sm font-black text-white shadow-lg shadow-emerald-100 hover:-translate-y-0.5 hover:bg-emerald-600 disabled:cursor-not-allowed disabled:bg-slate-400"
            type="submit"
            :disabled="isSaving"
          >
            {{ isSaving ? 'Saving...' : 'Save profile' }}
          </button>

          <p v-if="successMessage" class="mt-4 rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700">
            {{ successMessage }}
          </p>
          <p v-if="errorMessage" class="mt-4 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
            {{ errorMessage }}
          </p>
        </form>
      </div>

      <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-emerald-100">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p class="text-sm font-black uppercase tracking-wide text-emerald-700">My created events</p>
            <h2 class="mt-1 text-2xl font-black text-slate-950">Events you organize</h2>
            <p class="mt-1 text-sm text-slate-600">
              Edit, cancel, or delete your own scheduled activities from here.
            </p>
          </div>
          <span class="rounded-full bg-emerald-50 px-4 py-2 text-sm font-black text-emerald-700 ring-1 ring-emerald-100">
            {{ myCreatedGames.length }} created
          </span>
        </div>

        <p v-if="createdGameSuccess" class="mt-4 rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700">
          {{ createdGameSuccess }}
        </p>
        <p v-if="createdGameError" class="mt-4 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
          {{ createdGameError }}
        </p>

        <p v-if="myCreatedGames.length === 0" class="mt-5 rounded-3xl bg-slate-50 p-4 text-sm text-slate-700 ring-1 ring-slate-100">
          You have not created any events yet.
        </p>

        <div v-else class="mt-5 grid gap-4">
          <article
            v-for="game in myCreatedGames"
            :key="game.id"
            class="rounded-3xl border border-slate-100 bg-gradient-to-r from-white to-emerald-50/70 p-4 shadow-sm"
          >
            <div class="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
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

                <h3 class="mt-3 text-lg font-black text-slate-950">{{ game.title }}</h3>
                <p class="mt-1 text-sm font-semibold text-slate-600">
                  {{ formatDate(game.scheduled_at) }}
                </p>
                <RouterLink
                  :to="`/venues/${game.venue.id}`"
                  class="mt-3 inline-flex rounded-full bg-white px-3 py-1 text-xs font-black text-blue-700 ring-1 ring-blue-100 hover:bg-blue-50"
                >
                  {{ game.venue.name }}
                </RouterLink>
              </div>

              <div class="flex shrink-0 flex-wrap items-center gap-2">
                <span class="rounded-full bg-slate-50 px-3 py-1 text-xs font-black text-slate-600 ring-1 ring-slate-100">
                  {{ game.participants_count }} / {{ game.max_players }} players
                </span>
                <button
                  v-if="game.status === 'open' && editingCreatedGameId !== game.id"
                  class="rounded-full bg-white px-4 py-2 text-xs font-black text-blue-700 ring-1 ring-blue-100 hover:bg-blue-50"
                  type="button"
                  @click="startEditCreatedGame(game)"
                >
                  Edit
                </button>
                <button
                  v-if="game.status === 'open'"
                  class="rounded-full bg-orange-50 px-4 py-2 text-xs font-black text-orange-700 ring-1 ring-orange-100 hover:bg-orange-100"
                  type="button"
                  @click="cancelCreatedGame(game)"
                >
                  Cancel
                </button>
                <button
                  class="rounded-full bg-red-50 px-4 py-2 text-xs font-black text-red-700 ring-1 ring-red-100 hover:bg-red-100"
                  type="button"
                  @click="deleteCreatedGame(game)"
                >
                  Delete
                </button>
              </div>
            </div>

            <form
              v-if="editingCreatedGameId === game.id"
              class="mt-4 rounded-3xl bg-white p-4 ring-1 ring-emerald-100"
              @submit.prevent="submitCreatedGameUpdate(game)"
            >
              <div class="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p class="text-xs font-black uppercase tracking-wide text-emerald-700">Edit event</p>
                  <p class="mt-1 text-sm font-semibold text-slate-600">
                    Sport type stays linked to the venue:
                    <span class="font-black text-emerald-800">{{ formatLabel(game.sport_type) }}</span>
                  </p>
                </div>
                <button
                  class="rounded-full bg-slate-100 px-3 py-1 text-xs font-black text-slate-600 hover:bg-slate-200"
                  type="button"
                  @click="cancelEditCreatedGame"
                >
                  Cancel edit
                </button>
              </div>

              <div class="mt-4 grid gap-3 sm:grid-cols-2">
                <div>
                  <label class="block text-sm font-bold text-slate-700" :for="`profile-game-title-${game.id}`">Title</label>
                  <input
                    :id="`profile-game-title-${game.id}`"
                    v-model="createdGameForm.title"
                    class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
                    maxlength="120"
                    type="text"
                  />
                </div>
                <div>
                  <label class="block text-sm font-bold text-slate-700" :for="`profile-game-max-${game.id}`">Max players</label>
                  <input
                    :id="`profile-game-max-${game.id}`"
                    v-model="createdGameForm.max_players"
                    class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-orange-500 focus:outline-none focus:ring-4 focus:ring-orange-100"
                    min="1"
                    max="100"
                    type="number"
                  />
                </div>
              </div>

              <div class="mt-3 grid gap-3 sm:grid-cols-2">
                <div>
                  <label class="block text-sm font-bold text-slate-700" :for="`profile-game-time-${game.id}`">Scheduled time</label>
                  <input
                    :id="`profile-game-time-${game.id}`"
                    v-model="createdGameForm.scheduled_at"
                    class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
                    :min="currentDateTimeLocal"
                    :max="maxDateTimeLocal"
                    type="datetime-local"
                  />
                </div>
                <div>
                  <label class="block text-sm font-bold text-slate-700" :for="`profile-game-skill-${game.id}`">Required skill</label>
                  <select
                    :id="`profile-game-skill-${game.id}`"
                    v-model="createdGameForm.required_skill"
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
                <label class="block text-sm font-bold text-slate-700" :for="`profile-game-description-${game.id}`">Description</label>
                <textarea
                  :id="`profile-game-description-${game.id}`"
                  v-model="createdGameForm.description"
                  class="mt-2 min-h-24 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
                  maxlength="500"
                ></textarea>
              </div>

              <button
                class="mt-3 rounded-full bg-emerald-500 px-5 py-2 text-xs font-black text-white shadow-sm hover:bg-emerald-600"
                type="submit"
              >
                Save event
              </button>
            </form>
          </article>
        </div>
      </section>

      <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p class="text-sm font-black uppercase tracking-wide text-blue-700">My upcoming games</p>
            <h2 class="mt-1 text-2xl font-black text-slate-950">Planned sessions</h2>
            <p class="mt-1 text-sm text-slate-600">
              Games you joined as your Courtie account.
            </p>
          </div>
          <span class="rounded-full bg-blue-50 px-4 py-2 text-sm font-black text-blue-700 ring-1 ring-blue-100">
            {{ myGames.length }} joined
          </span>
        </div>

        <p v-if="gameSuccess" class="mt-4 rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700">
          {{ gameSuccess }}
        </p>
        <p v-if="gameError" class="mt-4 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
          {{ gameError }}
        </p>

        <p v-if="myGames.length === 0" class="mt-5 rounded-3xl bg-slate-50 p-4 text-sm text-slate-700 ring-1 ring-slate-100">
          You have not joined any upcoming games yet.
        </p>

        <div v-else class="mt-5 grid gap-3">
          <article
            v-for="game in myGames"
            :key="game.id"
            class="rounded-3xl border border-slate-100 bg-gradient-to-r from-white to-blue-50/70 p-4 shadow-sm"
          >
            <div class="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div>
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
                <h3 class="mt-3 text-lg font-black text-slate-950">{{ game.title }}</h3>
                <p class="mt-1 text-sm font-semibold text-slate-600">
                  {{ formatDate(game.scheduled_at) }}
                </p>
                <RouterLink
                  :to="`/venues/${game.venue.id}`"
                  class="mt-3 inline-flex rounded-full bg-white px-3 py-1 text-xs font-black text-blue-700 ring-1 ring-blue-100 hover:bg-blue-50"
                >
                  {{ game.venue.name }}
                </RouterLink>
              </div>

              <div class="flex shrink-0 flex-wrap items-center gap-2">
                <span class="rounded-full bg-slate-50 px-3 py-1 text-xs font-black text-slate-600 ring-1 ring-slate-100">
                  {{ game.participants_count }} / {{ game.max_players }} players
                </span>
                <button
                  v-if="game.status === 'open'"
                  class="rounded-full bg-orange-50 px-4 py-2 text-xs font-black text-orange-700 ring-1 ring-orange-100 hover:bg-orange-100"
                  type="button"
                  @click="leaveScheduledGame(game)"
                >
                  Leave game
                </button>
              </div>
            </div>
          </article>
        </div>
      </section>

      <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-orange-100">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <p class="text-sm font-black uppercase tracking-wide text-orange-700">My messages</p>
            <h2 class="mt-1 text-2xl font-black text-slate-950">Content you control</h2>
            <p class="mt-1 text-sm text-slate-600">
              Delete your own venue messages whenever you need to.
            </p>
          </div>
          <span class="rounded-full bg-orange-50 px-4 py-2 text-sm font-black text-orange-700 ring-1 ring-orange-100">
            {{ myMessages.length }} posted
          </span>
        </div>

        <p v-if="messageSuccess" class="mt-4 rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700">
          {{ messageSuccess }}
        </p>
        <p v-if="messageError" class="mt-4 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
          {{ messageError }}
        </p>

        <p v-if="myMessages.length === 0" class="mt-5 rounded-3xl bg-slate-50 p-4 text-sm text-slate-700 ring-1 ring-slate-100">
          You have not posted any messages yet.
        </p>

        <div v-else class="mt-5 grid gap-3">
          <article
            v-for="message in myMessages"
            :key="message.id"
            class="rounded-3xl border border-slate-100 bg-gradient-to-r from-white to-orange-50/60 p-4 shadow-sm"
          >
            <div class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <p class="text-sm font-black text-slate-950">{{ message.text }}</p>
                <p class="mt-2 text-xs font-semibold text-slate-500">
                  {{ formatDate(message.created_at) }}
                </p>
                <RouterLink
                  :to="`/venues/${message.venue_id}`"
                  class="mt-3 inline-flex rounded-full bg-white px-3 py-1 text-xs font-black text-blue-700 ring-1 ring-blue-100 hover:bg-blue-50"
                >
                  {{ message.venue.name }} · {{ formatLabel(message.venue.sport_type) }}
                </RouterLink>
              </div>

              <button
                class="rounded-full bg-red-50 px-4 py-2 text-xs font-black text-red-700 ring-1 ring-red-100 hover:bg-red-100"
                type="button"
                @click="deleteMessage(message.id)"
              >
                Delete
              </button>
            </div>
          </article>
        </div>
      </section>
    </template>
  </section>
</template>
