<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getErrorMessage, loginUser } from '../api/api'
import { setAuth } from '../auth/auth'
import AuthCard from '../components/AuthCard.vue'

const router = useRouter()

const form = reactive({
  username: '',
  password: '',
})

const isSubmitting = ref(false)
const successMessage = ref('')
const errorMessage = ref('')

async function submitLogin() {
  successMessage.value = ''
  errorMessage.value = ''

  if (!form.username.trim() || !form.password) {
    errorMessage.value = 'Enter both username and password.'
    return
  }

  isSubmitting.value = true

  try {
    const result = await loginUser({
      username: form.username.trim(),
      password: form.password,
    })

    setAuth(result.access_token, result.user)
    successMessage.value = 'Welcome back to Courtie.'
    window.setTimeout(() => {
      router.push('/profile')
    }, 700)
  } catch (error) {
    if (error?.response?.status === 401) {
      errorMessage.value = 'Invalid username or password.'
    } else {
      errorMessage.value = getErrorMessage(error, 'Could not log in. Please try again.')
    }
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <AuthCard>
    <template #title>Back on court?</template>
    <template #subtitle>
      Log in to manage your Courtie profile and keep your sports preferences ready for the next game.
    </template>

    <form class="space-y-4" @submit.prevent="submitLogin">
      <div>
        <p class="text-sm font-black uppercase tracking-wide text-blue-700">Player login</p>
        <h2 class="mt-1 text-2xl font-black text-slate-950">Welcome back</h2>
      </div>

      <label class="block text-sm font-bold text-slate-700" for="login-username">
        Username
      </label>
      <input
        id="login-username"
        v-model="form.username"
        class="w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
        type="text"
        autocomplete="username"
      />

      <label class="block text-sm font-bold text-slate-700" for="login-password">
        Password
      </label>
      <input
        id="login-password"
        v-model="form.password"
        class="w-full rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
        type="password"
        autocomplete="current-password"
      />

      <button
        class="w-full rounded-2xl bg-blue-600 px-5 py-3 text-sm font-black text-white shadow-lg shadow-blue-100 hover:-translate-y-0.5 hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        type="submit"
        :disabled="isSubmitting"
      >
        {{ isSubmitting ? 'Logging in...' : 'Log in' }}
      </button>

      <p v-if="successMessage" class="rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700">
        {{ successMessage }}
      </p>
      <p v-if="errorMessage" class="rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
        {{ errorMessage }}
      </p>

      <p class="text-center text-sm text-slate-600">
        New to Courtie?
        <RouterLink to="/register" class="font-black text-emerald-700 hover:text-emerald-900">
          Create an account
        </RouterLink>
      </p>
    </form>
  </AuthCard>
</template>
