<template>
  <section class="space-y-7">
    <div class="court-surface rounded-[2rem] border border-white p-6 shadow-xl shadow-slate-200/70 ring-1 ring-blue-100 sm:p-8">
      <div class="relative">
        <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black uppercase tracking-wide text-blue-700 shadow-sm ring-1 ring-blue-100">
          Research demo
        </p>
        <h1 class="mt-4 text-3xl font-black leading-tight text-slate-950 sm:text-5xl">Courtie usage prediction</h1>
        <p class="mt-4 max-w-3xl text-base leading-7 text-slate-700">
          This predictor is based on the rule-based classifier from the previous laboratory work.
        </p>
      </div>
    </div>

    <AdoptionPredictor />
  </section>
</template>

<script setup>
import AdoptionPredictor from '../components/AdoptionPredictor.vue'
</script>
