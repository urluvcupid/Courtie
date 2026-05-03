<script setup>
import { reactive, ref } from 'vue'
import { getErrorMessage, registerUser } from '../api/api'
import AuthCard from '../components/AuthCard.vue'
import { formatLabel } from '../utils/format'

const form = reactive({
  username: '',
  password: '',
  display_name: '',
  age_group: '18_plus',
  default_skill: 'beginner',
  favorite_sport: '',
})

const isSubmitting = ref(false)
const successMessage = ref('')
const errorMessage = ref('')

async function submitRegister() {
  successMessage.value = ''
  errorMessage.value = ''

  if (!form.username.trim() || !form.password || !form.display_name.trim()) {
    errorMessage.value = 'Enter username, password, and display name.'
    return
  }

  isSubmitting.value = true

  try {
    await registerUser({
      username: form.username.trim(),
      password: form.password,
      display_name: form.display_name.trim(),
      age_group: form.age_group,
      default_skill: form.default_skill,
      favorite_sport: form.favorite_sport.trim() || null,
    })

    successMessage.value = 'Account created successfully. You can now log in.'
    form.password = ''
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not create account. Please try again.')
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <AuthCard>
    <template #title>Create your Courtie profile.</template>
    <template #subtitle>
      Set up a lightweight sports profile with only the coordination details Courtie needs.
    </template>

    <form class="space-y-4" @submit.prevent="submitRegister">
      <div>
        <p class="text-sm font-black uppercase tracking-wide text-emerald-700">New player</p>
        <h2 class="mt-1 text-2xl font-black text-slate-950">Join Courtie</h2>
      </div>

      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label class="block text-sm font-bold text-slate-700" for="register-username">
            Username
          </label>
          <input
            id="register-username"
            v-model="form.username"
            class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
            type="text"
            autocomplete="username"
          />
        </div>

        <div>
          <label class="block text-sm font-bold text-slate-700" for="register-display-name">
            Display name
          </label>
          <input
            id="register-display-name"
            v-model="form.display_name"
            class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
            type="text"
          />
        </div>
      </div>

      <div>
        <label class="block text-sm font-bold text-slate-700" for="register-password">
          Password
        </label>
        <input
          id="register-password"
          v-model="form.password"
          class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
          type="password"
          autocomplete="new-password"
        />
      </div>

      <div class="grid gap-4 sm:grid-cols-3">
        <div>
          <label class="block text-sm font-bold text-slate-700" for="register-age">
            Age group
          </label>
          <select
            id="register-age"
            v-model="form.age_group"
            class="mt-2 w-full rounded-2xl border border-slate-200 bg-orange-50/70 px-4 py-3 text-sm font-semibold focus:border-orange-500 focus:outline-none focus:ring-4 focus:ring-orange-100"
          >
            <option value="under_18">{{ formatLabel('under_18') }}</option>
            <option value="18_plus">{{ formatLabel('18_plus') }}</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-bold text-slate-700" for="register-skill">
            Default skill
          </label>
          <select
            id="register-skill"
            v-model="form.default_skill"
            class="mt-2 w-full rounded-2xl border border-slate-200 bg-blue-50/70 px-4 py-3 text-sm font-semibold focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
          >
            <option value="beginner">{{ formatLabel('beginner') }}</option>
            <option value="intermediate">{{ formatLabel('intermediate') }}</option>
            <option value="advanced">{{ formatLabel('advanced') }}</option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-bold text-slate-700" for="register-sport">
            Favorite sport
          </label>
          <input
            id="register-sport"
            v-model="form.favorite_sport"
            class="mt-2 w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
            type="text"
            placeholder="optional"
          />
        </div>
      </div>

      <button
        class="w-full rounded-2xl bg-emerald-500 px-5 py-3 text-sm font-black text-white shadow-lg shadow-emerald-100 hover:-translate-y-0.5 hover:bg-emerald-600 disabled:cursor-not-allowed disabled:bg-slate-400"
        type="submit"
        :disabled="isSubmitting"
      >
        {{ isSubmitting ? 'Creating account...' : 'Create account' }}
      </button>

      <p v-if="successMessage" class="rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700">
        {{ successMessage }}
      </p>
      <p v-if="errorMessage" class="rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
        {{ errorMessage }}
      </p>

      <RouterLink
        v-if="successMessage"
        to="/login"
        class="inline-flex w-full justify-center rounded-2xl bg-slate-950 px-5 py-3 text-sm font-black text-white hover:-translate-y-0.5 hover:bg-slate-800"
      >
        Go to login
      </RouterLink>
    </form>
  </AuthCard>
</template>
