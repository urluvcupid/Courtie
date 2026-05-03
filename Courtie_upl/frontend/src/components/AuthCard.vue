<template>
  <section class="court-surface rounded-[2rem] border border-white p-5 shadow-2xl shadow-slate-200/70 ring-1 ring-emerald-100 sm:p-8">
    <div class="relative grid gap-6 lg:grid-cols-[minmax(0,0.9fr)_minmax(320px,1fr)] lg:items-center">
      <div class="space-y-5">
        <p class="inline-flex rounded-full bg-white px-4 py-2 text-sm font-black uppercase tracking-wide text-emerald-700 shadow-sm ring-1 ring-emerald-100">
          Courtie account
        </p>
        <div>
          <h1 class="text-4xl font-black leading-tight text-slate-950 sm:text-5xl">
            <slot name="title" />
          </h1>
          <p class="mt-4 max-w-xl text-base leading-7 text-slate-700">
            <slot name="subtitle" />
          </p>
        </div>

        <div class="grid gap-3 sm:grid-cols-3">
          <div class="rounded-3xl bg-white/88 p-4 shadow-sm ring-1 ring-emerald-100">
            <p class="text-2xl font-black text-emerald-700">01</p>
            <p class="mt-1 text-xs font-black uppercase tracking-wide text-slate-500">discover</p>
          </div>
          <div class="rounded-3xl bg-white/88 p-4 shadow-sm ring-1 ring-blue-100">
            <p class="text-2xl font-black text-blue-700">02</p>
            <p class="mt-1 text-xs font-black uppercase tracking-wide text-slate-500">join</p>
          </div>
          <div class="rounded-3xl bg-white/88 p-4 shadow-sm ring-1 ring-orange-100">
            <p class="text-2xl font-black text-orange-700">03</p>
            <p class="mt-1 text-xs font-black uppercase tracking-wide text-slate-500">play</p>
          </div>
        </div>
      </div>

      <div class="relative rounded-[1.75rem] border border-white bg-white p-5 shadow-xl shadow-slate-200/80 ring-1 ring-slate-100 sm:p-6">
        <slot />
      </div>
    </div>
  </section>
</template>
