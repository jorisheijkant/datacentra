<script setup>
import { computed } from 'vue'
import { listWarnings } from '@/utils/imageQuality'

const props = defineProps({
  year: { type: Number, required: true },
  image: { type: Object, required: true },
})
const warnings = computed(() => listWarnings(props.image))
</script>

<template>
  <p>
    <strong>{{ year }}</strong
    >: {{ image.date }}, {{ image.sensor }}
    <span v-if="warnings.length" class="warning">⚠ {{ warnings.join(', ') }}</span>
  </p>
</template>

<style scoped>
p {
  margin: 0;
}

.warning {
  color: var(--warning);
}
</style>
