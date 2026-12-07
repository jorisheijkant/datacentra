<script setup>
import { formatArea } from '@/utils/periods'

defineProps({ changes: { type: Array, required: true } })
const selectedKey = defineModel('selectedKey', { type: Number, default: null })
</script>

<template>
  <p v-if="!changes.length">
    Geen veranderingen gevonden. Dat bewijst niet dat er niets is gebouwd.
  </p>
  <table v-else>
    <thead>
      <tr>
        <th>Oppervlakte</th>
        <th>Modelscore</th>
        <th>Afstand tot locatie</th>
      </tr>
    </thead>
    <tbody>
      <tr
        v-for="change in changes"
        :key="change.key"
        :class="{ active: change.key === selectedKey }"
        tabindex="0"
        @click="selectedKey = change.key"
        @keydown.enter="selectedKey = change.key"
      >
        <td>{{ formatArea(change.area_m2) }}</td>
        <td>{{ Math.round(change.confidence * 100) }}%</td>
        <td>{{ change.distance_m }} m</td>
      </tr>
    </tbody>
  </table>
</template>

<style scoped>
p {
  padding: 0.75rem;
}

table {
  width: 100%;
  border-collapse: collapse;
}

th,
td {
  text-align: right;
  padding: 0.35rem 0.75rem;
  border-bottom: 1px solid var(--soft-line);
}

th {
  border-bottom-color: var(--line);
}

tbody tr {
  cursor: pointer;
}

tbody tr:hover,
tbody tr.active {
  background: var(--highlight);
}
</style>
