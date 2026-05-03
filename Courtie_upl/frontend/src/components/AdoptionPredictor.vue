<script setup>
import { reactive, ref } from 'vue'
import { getErrorMessage, predictAdoption } from '../api/api'

const questions = [
  'Real-time player information usefulness',
  'Ease of use',
  'Privacy/safety comfort',
  'Map usefulness',
]

const form = reactive({
  answers: [4, 4, 4, 4],
})

const result = ref(null)
const errorMessage = ref('')
const isSubmitting = ref(false)

async function submitPrediction() {
  errorMessage.value = ''
  result.value = null
  isSubmitting.value = true

  try {
    result.value = await predictAdoption({
      answers: form.answers.map((answer) => Number(answer)),
    })
  } catch (error) {
    errorMessage.value = getErrorMessage(error, 'Could not calculate prediction.')
  } finally {
    isSubmitting.value = false
  }
}
</script>

<template>
  <div class="grid gap-5 lg:grid-cols-[minmax(0,1fr)_320px]">
    <form class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100" @submit.prevent="submitPrediction">
      <p class="text-sm font-black uppercase tracking-wide text-blue-700">Classifier inputs</p>
      <h2 class="mt-1 text-xl font-black text-slate-950">Rate each factor from 1 to 5</h2>

      <div class="mt-5 space-y-4">
        <label
          v-for="(question, index) in questions"
          :key="question"
          class="block rounded-3xl border border-slate-100 bg-slate-50 p-4 shadow-sm"
        >
          <span class="block text-sm font-black text-slate-800">
            {{ index + 1 }}. {{ question }}
          </span>
          <select
            v-model="form.answers[index]"
            class="mt-3 w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm font-semibold focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100"
          >
            <option v-for="value in [1, 2, 3, 4, 5]" :key="value" :value="value">
              {{ value }}
            </option>
          </select>
        </label>
      </div>

      <button
        class="mt-5 rounded-2xl bg-blue-600 px-5 py-3 text-sm font-black text-white shadow-lg shadow-blue-100 hover:-translate-y-0.5 hover:bg-blue-700 disabled:cursor-not-allowed disabled:bg-slate-400"
        type="submit"
        :disabled="isSubmitting"
      >
        {{ isSubmitting ? 'Calculating...' : 'Calculate prediction' }}
      </button>

      <p v-if="errorMessage" class="mt-4 rounded-2xl bg-red-50 p-3 text-sm font-semibold text-red-700">
        {{ errorMessage }}
      </p>
    </form>

    <aside class="space-y-5">
      <div class="rounded-[2rem] border border-white bg-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100">
        <p class="text-sm font-black uppercase tracking-wide text-blue-700">Model check</p>
        <h2 class="mt-1 text-xl font-black text-slate-950">Lab 4 metrics</h2>
        <dl class="mt-4 space-y-3 text-sm">
          <div class="flex justify-between gap-4 rounded-2xl bg-blue-50 p-3">
            <dt class="text-slate-600">Precision</dt>
            <dd class="font-semibold text-slate-950">0.81</dd>
          </div>
          <div class="flex justify-between gap-4 rounded-2xl bg-emerald-50 p-3">
            <dt class="text-slate-600">Recall</dt>
            <dd class="font-semibold text-slate-950">0.83</dd>
          </div>
          <div class="flex justify-between gap-4 rounded-2xl bg-orange-50 p-3">
            <dt class="text-slate-600">F1-score</dt>
            <dd class="font-semibold text-slate-950">0.82</dd>
          </div>
        </dl>
      </div>

      <div v-if="result" class="rounded-[2rem] border border-emerald-200 bg-gradient-to-br from-emerald-50 to-blue-50 p-6 shadow-xl shadow-emerald-100/60">
        <p class="text-sm font-black uppercase tracking-wide text-emerald-800">{{ result.message }}</p>
        <h2 class="mt-2 text-2xl font-black text-emerald-950">{{ result.prediction }}</h2>
        <dl class="mt-4 space-y-2 text-sm text-emerald-900">
          <div class="flex justify-between gap-4 rounded-2xl bg-white/70 p-3">
            <dt>Positive signals</dt>
            <dd class="font-semibold">{{ result.positive_signals }}</dd>
          </div>
          <div class="flex justify-between gap-4 rounded-2xl bg-white/70 p-3">
            <dt>Required signals</dt>
            <dd class="font-semibold">{{ result.required_signals }}</dd>
          </div>
        </dl>
      </div>
    </aside>
  </div>
</template>
