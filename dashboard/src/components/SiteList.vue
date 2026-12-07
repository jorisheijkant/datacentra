<script setup>
defineProps({ sites: { type: Array, required: true } })
const selectedId = defineModel('selectedId', { type: String, default: null })
</script>

<template>
  <ul>
    <li v-for="site in sites" :key="site.id">
      <button
        :class="{ active: site.id === selectedId }"
        :aria-current="site.id === selectedId"
        @click="selectedId = site.id"
      >
        <span class="number">{{ site.id.padStart(2, '0') }}</span>
        <span>
          {{ site.name }}
          <small>{{ site.operator }}</small>
        </span>
      </button>
    </li>
  </ul>
</template>

<style scoped>
ul {
  list-style: none;
  margin: 0;
  padding: 0;
}

li + li {
  border-top: 1px solid var(--soft-line);
}

button {
  display: flex;
  gap: 0.75rem;
  width: 100%;
  padding: 0.5rem 0.75rem;
  text-align: left;
  border: 0;
}

.number {
  font-weight: 700;
}

small {
  display: block;
  opacity: 0.7;
}
</style>
