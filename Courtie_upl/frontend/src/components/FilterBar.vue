<script setup>
import { formatLabel } from '../utils/format'

defineProps({
  modelValue: {
    type: String,
    required: true,
  },
  sportTypes: {
    type: Array,
    required: true,
  },
})

defineEmits(['update:modelValue'])
</script>

<template>
  <div class="rounded-full border border-white bg-white px-3 py-3 shadow-lg shadow-slate-200/60 ring-1 ring-slate-100 sm:flex sm:min-w-[320px] sm:items-center sm:gap-3 sm:py-2">
    <label class="block shrink-0 px-2 text-sm font-black uppercase tracking-wide text-emerald-700" for="sport-filter">
      Sport type
    </label>
    <select
      id="sport-filter"
      class="mt-2 w-full rounded-full border border-slate-200 bg-emerald-50/80 px-4 py-3 text-sm font-bold text-slate-800 focus:border-emerald-500 focus:outline-none focus:ring-4 focus:ring-emerald-100 sm:mt-0"
      :value="modelValue"
      @change="$emit('update:modelValue', $event.target.value)"
    >
      <option value="all">All sports</option>
      <option v-for="sport in sportTypes" :key="sport" :value="sport">
        {{ formatLabel(sport) }}
      </option>
    </select>
  </div>
</template>
