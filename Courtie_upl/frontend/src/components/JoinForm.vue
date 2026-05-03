<script setup>
import { reactive, ref } from 'vue'
import { joinVenueAsMe } from '../api/api'
import { authState } from '../auth/auth'
import { formatLabel } from '../utils/format'

const props = defineProps({
  venueId: {
    type: [Number, String],
    required: true,
  },
})

const emit = defineEmits(['completed'])

const form = reactive({
  status: 'playing',
  skill: authState.user?.default_skill || 'beginner',
})

const responseMessage = ref('')
const responseType = ref('')
const errorMessage = ref('')
const isSubmitting = ref(false)

async function submitJoin() {
  responseMessage.value = ''
  responseType.value = ''
  errorMessage.value = ''

  if (!authState.token) {
    errorMessage.value = 'Log in to join this venue.'
    return
  }

  isSubmitting.value = true

  try {
    const result = await joinVenueAsMe(props.venueId, {
      status: form.status,
      skill: form.skill,
    })

    if (result.action === 'created') {
      responseType.value = 'success'
      responseMessage.value = 'Player successfully registered for this venue.'
    } else if (result.action === 'updated') {
      responseType.value = 'info'
      responseMessage.value = 'Player status updated for this venue.'
    }

    emit('completed', result)
  } catch (error) {
    if (error?.response?.status === 409) {
      errorMessage.value =
        error.response?.data?.detail ||
        'This user is already active at another venue. Leave the current venue before joining a new one.'
    } else if (error?.response?.status === 401) {
      errorMessage.value = 'Log in to join this venue.'
    } else {
      errorMessage.value = 'Could not submit player status. Please try again.'
    }
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <form class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-emerald-100" @submit.prevent="submitJoin">
    <p class="text-sm font-black uppercase tracking-wide text-emerald-700">Join the activity</p>
    <h2 class="mt-1 text-2xl font-black text-slate-950">Ready to play?</h2>
    <p class="mt-1 text-sm text-slate-600">Set your venue status for today.</p>

    <div v-if="!authState.token" class="mt-5 rounded-3xl bg-emerald-50 p-4 ring-1 ring-emerald-100">
      <p class="text-sm font-bold text-emerald-800">Log in to join this venue.</p>
      <RouterLink
        to="/login"
        class="mt-3 inline-flex rounded-full bg-emerald-500 px-5 py-2 text-sm font-black text-white shadow-sm hover:bg-emerald-600"
      >
        Log in
      </RouterLink>
    </div>

    <template v-else>
      <div class="mt-5 rounded-3xl bg-slate-50 p-4 ring-1 ring-slate-100">
        <p class="text-xs font-black uppercase tracking-wide text-slate-500">Joining as</p>
        <p class="mt-1 font-black text-slate-950">@{{ authState.user?.username }}</p>
        <p class="mt-1 text-sm text-slate-600">Age group comes from your profile.</p>
      </div>

      <label class="mt-4 block text-sm font-bold text-slate-700">
        Status
      </label>
      <div class="mt-2 grid grid-cols-2 gap-2 rounded-2xl bg-slate-100 p-1">
        <button
          type="button"
          class="rounded-xl px-4 py-3 text-sm font-black"
          :class="form.status === 'playing' ? 'bg-emerald-500 text-white shadow-md shadow-emerald-100' : 'text-slate-600 hover:bg-white'"
          @click="form.status = 'playing'"
        >
          {{ formatLabel('playing') }}
        </button>
        <button
          type="button"
          class="rounded-xl px-4 py-3 text-sm font-black"
          :class="form.status === 'joining' ? 'bg-orange-500 text-white shadow-md shadow-orange-100' : 'text-slate-600 hover:bg-white'"
          @click="form.status = 'joining'"
        >
          {{ formatLabel('joining') }}
        </button>
      </div>

      <label class="mt-4 block text-sm font-bold text-slate-700" for="join-skill">
        Skill
      </label>
      <select
        id="join-skill"
        v-model="form.skill"
        class="mt-2 w-full rounded-2xl border border-slate-200 bg-blue-50/70 px-4 py-3 text-sm font-semibold focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
      >
        <option value="beginner">{{ formatLabel('beginner') }}</option>
        <option value="intermediate">{{ formatLabel('intermediate') }}</option>
        <option value="advanced">{{ formatLabel('advanced') }}</option>
      </select>

      <button
        class="mt-5 w-full rounded-2xl bg-emerald-500 px-4 py-3 text-sm font-black text-white shadow-lg shadow-emerald-100 hover:-translate-y-0.5 hover:bg-emerald-600 disabled:cursor-not-allowed disabled:bg-slate-400"
        type="submit"
        :disabled="isSubmitting"
      >
        {{ isSubmitting ? 'Submitting...' : 'Submit status' }}
      </button>
    </template>

    <p
      v-if="responseMessage"
      class="mt-3 rounded-2xl p-3 text-sm font-semibold"
      :class="responseType === 'info' ? 'bg-blue-50 text-blue-700' : 'bg-green-50 text-green-700'"
    >
      {{ responseMessage }}
    </p>
    <p v-if="errorMessage" class="mt-3 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
      {{ errorMessage }}
    </p>
  </form>
</template>
