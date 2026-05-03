<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import {
  createMessageAsMe,
  deleteVenueMessageAsMe,
  getErrorMessage,
  getMessages,
  reportMessage,
} from '../api/api'
import { authState } from '../auth/auth'
import { formatLabel } from '../utils/format'

const props = defineProps({
  venueId: {
    type: [Number, String],
    required: true,
  },
})

const emit = defineEmits(['message-created'])

const messages = ref([])
const isLoading = ref(false)
const isSubmitting = ref(false)
const isReporting = ref(false)
const reportingMessageId = ref(null)
const errorMessage = ref('')
const responseMessage = ref('')

const form = reactive({
  text: '',
})

const reportForm = reactive({
  reason: 'inappropriate_content',
  comment: '',
})

const latestMessages = computed(() => {
  return [...messages.value].reverse()
})

async function loadMessages() {
  isLoading.value = true
  errorMessage.value = ''

  try {
    messages.value = await getMessages(props.venueId)
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not load messages.')
  } finally {
    isLoading.value = false
  }
}

async function submitMessage() {
  responseMessage.value = ''
  errorMessage.value = ''

  if (!authState.token) {
    errorMessage.value = 'Log in to send messages.'
    return
  }

  if (!form.text.trim()) {
    errorMessage.value = 'Enter a message before sending.'
    return
  }

  isSubmitting.value = true

  try {
    const result = await createMessageAsMe(props.venueId, {
      text: form.text.trim(),
    })

    responseMessage.value = result.message
    form.text = ''
    await loadMessages()
    emit('message-created', result)
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not create message.')
  } finally {
    isSubmitting.value = false
  }
}

async function deleteMessage(messageId) {
  responseMessage.value = ''
  errorMessage.value = ''

  if (!window.confirm('Delete this message?')) {
    return
  }

  try {
    const result = await deleteVenueMessageAsMe(props.venueId, messageId)
    messages.value = messages.value.filter((message) => message.id !== messageId)
    responseMessage.value = result.message
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not delete this message.')
  }
}

function startReport(messageId) {
  responseMessage.value = ''
  errorMessage.value = ''

  if (!authState.token) {
    errorMessage.value = 'Log in to report messages.'
    return
  }

  reportingMessageId.value = messageId
  reportForm.reason = 'inappropriate_content'
  reportForm.comment = ''
}

function cancelReport() {
  reportingMessageId.value = null
  reportForm.reason = 'inappropriate_content'
  reportForm.comment = ''
}

async function submitReport(messageId) {
  responseMessage.value = ''
  errorMessage.value = ''

  if (!authState.token) {
    errorMessage.value = 'Log in to report messages.'
    return
  }

  isReporting.value = true

  try {
    const result = await reportMessage(messageId, {
      reason: reportForm.reason,
      comment: reportForm.comment.trim() || null,
    })
    responseMessage.value = result.message
    cancelReport()
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not submit report.')
  } finally {
    isReporting.value = false
  }
}

function formatDate(value) {
  if (!value) {
    return ''
  }

  return new Date(value).toLocaleString()
}

function displayName(message) {
  return message.display_name || message.username
}

onMounted(loadMessages)
watch(() => props.venueId, loadMessages)
</script>

<template>
  <section class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-orange-100">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <p class="text-sm font-black uppercase tracking-wide text-orange-700">Game board</p>
        <h2 class="text-xl font-black text-slate-950">Venue messages</h2>
      </div>
      <button
        class="rounded-full border border-blue-100 bg-blue-50 px-4 py-2 text-sm font-bold text-blue-700 transition hover:bg-blue-100"
        type="button"
        @click="loadMessages"
      >
        Refresh
      </button>
    </div>

    <div v-if="!authState.token" class="mt-5 rounded-3xl bg-blue-50 p-4 ring-1 ring-blue-100">
      <p class="text-sm font-bold text-blue-800">Log in to send messages.</p>
      <RouterLink
        to="/login"
        class="mt-3 inline-flex rounded-full bg-blue-600 px-5 py-2 text-sm font-black text-white shadow-sm hover:bg-blue-700"
      >
        Log in
      </RouterLink>
    </div>

    <form v-else class="mt-5 grid gap-3 rounded-3xl bg-slate-50 p-3 md:grid-cols-[minmax(0,1fr)_auto]" @submit.prevent="submitMessage">
      <input
        v-model="form.text"
        class="rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm focus:border-blue-500 focus:outline-none focus:ring-4 focus:ring-blue-100"
        type="text"
        maxlength="500"
        :placeholder="`Message as @${authState.user?.username || 'you'}`"
      />
      <button
        class="rounded-2xl bg-blue-600 px-5 py-3 text-sm font-black text-white shadow-lg shadow-blue-100 transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        type="submit"
        :disabled="isSubmitting"
      >
        {{ isSubmitting ? 'Sending...' : 'Send' }}
      </button>
    </form>

    <p v-if="responseMessage" class="mt-3 rounded-2xl bg-green-50 p-3 text-sm font-semibold text-green-700">
      {{ responseMessage }}
    </p>
    <p v-if="errorMessage" class="mt-3 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
      {{ errorMessage }}
    </p>

    <div class="mt-5 space-y-3">
      <p v-if="isLoading" class="text-sm text-slate-600">Loading messages...</p>
      <p v-else-if="latestMessages.length === 0" class="text-sm text-slate-600">
        No messages yet.
      </p>

      <article
        v-for="message in latestMessages"
        :key="message.id"
        class="flex gap-3 rounded-3xl border border-slate-100 bg-gradient-to-r from-white to-blue-50/60 p-4 shadow-sm"
      >
        <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl bg-blue-600 text-xs font-black uppercase text-white">
          {{ displayName(message).slice(0, 2) }}
        </span>
        <div class="min-w-0 flex-1">
          <div class="flex flex-wrap items-baseline justify-between gap-2">
            <div>
              <RouterLink
                :to="`/users/${message.username}`"
                class="font-black text-slate-950 hover:text-blue-700"
              >
                {{ displayName(message) }}
              </RouterLink>
              <p class="text-xs font-bold text-slate-500">@{{ message.username }}</p>
            </div>
            <div class="flex items-center gap-2">
              <time class="text-xs font-semibold text-slate-500">{{ formatDate(message.created_at) }}</time>
              <button
                v-if="authState.user?.username === message.username"
                class="rounded-full bg-white px-3 py-1 text-xs font-black text-red-600 ring-1 ring-red-100 hover:bg-red-50"
                type="button"
                @click="deleteMessage(message.id)"
              >
                Delete
              </button>
              <button
                v-else
                class="rounded-full bg-white px-3 py-1 text-xs font-black text-orange-700 ring-1 ring-orange-100 hover:bg-orange-50"
                type="button"
                @click="startReport(message.id)"
              >
                Report
              </button>
            </div>
          </div>
          <p class="mt-2 text-sm leading-6 text-slate-700">{{ message.text }}</p>

          <form
            v-if="reportingMessageId === message.id"
            class="mt-4 rounded-3xl bg-orange-50 p-4 ring-1 ring-orange-100"
            @submit.prevent="submitReport(message.id)"
          >
            <p class="text-xs font-black uppercase tracking-wide text-orange-800">
              Report message
            </p>
            <div class="mt-3 grid gap-3 md:grid-cols-[220px_minmax(0,1fr)]">
              <select
                v-model="reportForm.reason"
                class="rounded-2xl border border-orange-100 bg-white px-4 py-3 text-sm font-semibold text-slate-700 focus:border-orange-500 focus:outline-none focus:ring-4 focus:ring-orange-100"
              >
                <option value="inappropriate_content">{{ formatLabel('inappropriate_content') }}</option>
                <option value="harassment">{{ formatLabel('harassment') }}</option>
                <option value="spam">{{ formatLabel('spam') }}</option>
                <option value="unsafe_behavior">{{ formatLabel('unsafe_behavior') }}</option>
                <option value="other">{{ formatLabel('other') }}</option>
              </select>
              <input
                v-model="reportForm.comment"
                class="rounded-2xl border border-orange-100 bg-white px-4 py-3 text-sm focus:border-orange-500 focus:outline-none focus:ring-4 focus:ring-orange-100"
                maxlength="500"
                type="text"
                placeholder="Optional comment"
              />
            </div>
            <div class="mt-3 flex flex-wrap gap-2">
              <button
                class="rounded-full bg-orange-500 px-4 py-2 text-xs font-black text-white shadow-sm hover:bg-orange-600 disabled:cursor-not-allowed disabled:bg-slate-400"
                type="submit"
                :disabled="isReporting"
              >
                {{ isReporting ? 'Submitting...' : 'Submit report' }}
              </button>
              <button
                class="rounded-full bg-white px-4 py-2 text-xs font-black text-slate-600 ring-1 ring-slate-200 hover:bg-slate-50"
                type="button"
                @click="cancelReport"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </article>
    </div>
  </section>
</template>
