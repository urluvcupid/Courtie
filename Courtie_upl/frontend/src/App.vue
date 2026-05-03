<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { authState, logout } from './auth/auth'
import CourtieLogo from './components/CourtieLogo.vue'

const router = useRouter()
const isAdmin = computed(() => authState.user?.role === 'admin')

function handleLogout() {
  logout()
  router.push('/')
}
</script>

<template>
  <div class="min-h-screen overflow-hidden text-slate-900">
    <header class="sticky top-0 z-40 border-b border-emerald-100/80 bg-white/88 shadow-sm backdrop-blur-xl">
      <div class="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        <RouterLink to="/" class="group flex items-center gap-3 text-xl font-black tracking-normal text-slate-950">
          <CourtieLogo />
          <span class="leading-tight">
            Courtie
            <span class="block text-xs font-bold uppercase tracking-[0.22em] text-blue-600">Play finder</span>
          </span>
        </RouterLink>
        <nav class="flex flex-wrap items-center justify-end gap-2 rounded-[1.5rem] bg-slate-100/80 p-1 text-sm font-bold ring-1 ring-slate-200 sm:rounded-full">
          <RouterLink
            to="/"
            class="rounded-full px-4 py-2 text-slate-700 hover:bg-white hover:text-emerald-800 hover:shadow-sm"
            active-class="bg-white text-emerald-800 shadow-sm"
          >
            Venues
          </RouterLink>
          <RouterLink
            v-if="isAdmin"
            to="/predictor"
            class="rounded-full px-4 py-2 text-slate-600 hover:bg-white hover:text-blue-800 hover:shadow-sm"
            active-class="bg-white text-blue-800 shadow-sm"
          >
            Research Demo
          </RouterLink>
          <template v-if="authState.token">
            <RouterLink
              v-if="isAdmin"
              to="/admin"
              class="rounded-full px-4 py-2 text-slate-600 hover:bg-white hover:text-emerald-800 hover:shadow-sm"
              active-class="bg-white text-emerald-800 shadow-sm"
            >
              Admin
            </RouterLink>
            <RouterLink
              to="/profile"
              class="rounded-full px-4 py-2 text-slate-600 hover:bg-white hover:text-orange-800 hover:shadow-sm"
              active-class="bg-white text-orange-800 shadow-sm"
            >
              Profile
            </RouterLink>
            <button
              class="rounded-full px-4 py-2 text-slate-600 hover:bg-white hover:text-red-700 hover:shadow-sm"
              type="button"
              @click="handleLogout"
            >
              Logout
            </button>
          </template>
          <template v-else>
            <RouterLink
              to="/login"
              class="rounded-full px-4 py-2 text-slate-600 hover:bg-white hover:text-blue-800 hover:shadow-sm"
              active-class="bg-white text-blue-800 shadow-sm"
            >
              Login
            </RouterLink>
            <RouterLink
              to="/register"
              class="rounded-full bg-emerald-500 px-4 py-2 text-white shadow-sm hover:bg-emerald-600"
              active-class="bg-emerald-600 text-white shadow-sm"
            >
              Register
            </RouterLink>
          </template>
        </nav>
      </div>
    </header>

    <main class="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <RouterView />
    </main>
  </div>
</template>
