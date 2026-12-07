<script setup>
import { onBeforeUnmount, onMounted, useTemplateRef, watch } from 'vue'
import { createOverviewMap } from '@/services/overviewMap'

const props = defineProps({ sites: { type: Array, required: true } })
const selectedId = defineModel('selectedId', { type: String, default: null })
const element = useTemplateRef('element')
let map = null

function drawSites() {
  if (props.sites.length) {
    map.showSites(props.sites)
    map.highlightSite(selectedId.value)
  }
}

onMounted(() => {
  map = createOverviewMap(element.value, (id) => (selectedId.value = id))
  drawSites()
})
onBeforeUnmount(() => map.remove())
watch(() => props.sites, drawSites)
watch(selectedId, (id) => map.highlightSite(id))
</script>

<template>
  <div ref="element" class="overview-map"></div>
</template>

<style scoped>
.overview-map {
  height: 260px;
}
</style>
