<script setup>
import { onBeforeUnmount, onMounted, useTemplateRef, watch } from 'vue'
import { buildImageUrl } from '@/services/resultsSource'
import { createSiteMap } from '@/services/siteMap'

const props = defineProps({
  site: { type: Object, required: true },
  year: { type: Number, required: true },
  changes: { type: Array, required: true },
  hasOutlines: { type: Boolean, required: true },
})
const selectedKey = defineModel('selectedKey', { type: Number, default: null })
const element = useTemplateRef('element')
let map = null

const currentImageUrl = () => buildImageUrl(props.site.id, props.year)

onMounted(() => {
  map = createSiteMap(element.value, (key) => (selectedKey.value = key))
  map.showArea(props.site.bounds_rd, currentImageUrl())
  map.showChanges(props.changes)
})
onBeforeUnmount(() => map.remove())
watch(currentImageUrl, (url) => map.showImage(url))
watch(
  () => props.changes,
  (changes) => map.showChanges(changes),
)
watch(
  () => props.hasOutlines,
  (isVisible) => map.toggleOutlines(isVisible),
)
watch(selectedKey, (key) => map.selectChange(key))
</script>

<template>
  <div ref="element" class="site-imagery"></div>
</template>

<style scoped>
.site-imagery {
  height: 65vh;
  background: #222;
}
</style>
