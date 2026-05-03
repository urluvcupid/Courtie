<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import L from 'leaflet'
import markerIcon2x from 'leaflet/dist/images/marker-icon-2x.png'
import markerIcon from 'leaflet/dist/images/marker-icon.png'
import markerShadow from 'leaflet/dist/images/marker-shadow.png'
import { formatLabel } from '../utils/format'

const props = defineProps({
  venues: {
    type: Array,
    required: true,
  },
})

const mapElement = ref(null)
let map = null
let markers = []

const defaultIcon = L.icon({
  iconRetinaUrl: markerIcon2x,
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
})

function clearMarkers() {
  markers.forEach((marker) => marker.remove())
  markers = []
}

function popupHtml(venue) {
  const sportLabel = formatLabel(venue.sport_type)
  const conditionLabel = formatLabel(venue.condition)

  return `
    <div style="min-width: 190px">
      <p style="margin: 0 0 8px; font-weight: 800; color: #0f172a">${venue.name}</p>
      <p style="margin: 0 0 4px; color: #475569">Sport: ${sportLabel}</p>
      <p style="margin: 0 0 8px; color: #475569">Condition: ${conditionLabel}</p>
      <div style="display: flex; gap: 6px; margin-bottom: 10px">
        <span style="border-radius: 999px; background: #dcfce7; color: #166534; padding: 4px 8px; font-size: 12px; font-weight: 700">Playing ${venue.current_player_count}</span>
        <span style="border-radius: 999px; background: #ffedd5; color: #9a3412; padding: 4px 8px; font-size: 12px; font-weight: 700">Joining ${venue.joining_count}</span>
      </div>
      <a href="/venues/${venue.id}" style="display: inline-flex; border-radius: 999px; background: #0f766e; color: white; padding: 7px 12px; font-weight: 800; text-decoration: none">View details</a>
    </div>
  `
}

function renderMarkers() {
  if (!map) {
    return
  }

  clearMarkers()

  props.venues.forEach((venue) => {
    if (venue.latitude === null || venue.longitude === null) {
      return
    }

    const marker = L.marker([venue.latitude, venue.longitude], { icon: defaultIcon })
      .addTo(map)
      .bindPopup(popupHtml(venue))

    markers.push(marker)
  })
}

onMounted(async () => {
  await nextTick()

  map = L.map(mapElement.value).setView([43.2389, 76.8897], 12)

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors',
    maxZoom: 19,
  }).addTo(map)

  renderMarkers()
})

watch(
  () => props.venues,
  () => renderMarkers(),
  { deep: true },
)

onBeforeUnmount(() => {
  clearMarkers()
  if (map) {
    map.remove()
    map = null
  }
})
</script>

<template>
  <div class="overflow-hidden rounded-[2rem] border border-white bg-white p-3 shadow-2xl shadow-slate-200/80 ring-1 ring-slate-100">
    <div class="court-surface mb-3 rounded-[1.5rem] px-5 py-4">
      <div class="relative flex flex-wrap items-center justify-between gap-3">
        <div>
          <p class="text-sm font-black uppercase tracking-wide text-blue-700">Almaty map</p>
          <h2 class="text-xl font-black text-slate-950">Discover nearby play spots</h2>
          <p class="mt-1 text-sm text-slate-600">Markers show real venues from the Courtie API.</p>
        </div>
        <span class="rounded-full bg-blue-600 px-4 py-2 text-sm font-black text-white shadow-lg shadow-blue-100">
          {{ venues.length }} visible
        </span>
      </div>
    </div>
    <div ref="mapElement" class="h-[540px] w-full overflow-hidden rounded-[1.5rem] ring-1 ring-slate-200"></div>
  </div>
</template>
