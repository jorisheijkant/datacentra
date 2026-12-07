<script setup>
import { computed, ref, watch } from 'vue'
import ChangeTable from '@/components/ChangeTable.vue'
import ImageDetails from '@/components/ImageDetails.vue'
import SiteImagery from '@/components/SiteImagery.vue'
import { useSiteChanges } from '@/composables/useSiteChanges'
import { formatArea } from '@/utils/periods'

const props = defineProps({ site: { type: Object, required: true } })
const { periods, period, periodChanges } = useSiteChanges(props.site)
const isShowingBefore = ref(false)
const hasOutlines = ref(true)
const selectedKey = ref(null)
const year = computed(() => (isShowingBefore.value ? period.value.from : period.value.to))

watch(period, () => (selectedKey.value = null))
</script>

<template>
  <section>
    <div class="panel">
      <h2 class="panel-title">{{ site.name }}</h2>
      <div class="panel-body controls">
        <label>
          Periode
          <select v-model="period">
            <option v-for="option in periods" :key="option.label" :value="option">
              {{ option.label }}
            </option>
          </select>
        </label>
        <div class="toggle">
          <button :class="{ active: isShowingBefore }" @click="isShowingBefore = true">
            Voor ({{ period.from }})
          </button>
          <button :class="{ active: !isShowingBefore }" @click="isShowingBefore = false">
            Na ({{ period.to }})
          </button>
        </div>
        <label><input v-model="hasOutlines" type="checkbox" /> Detecties</label>
      </div>
      <div class="panel-body details">
        <ImageDetails :year="period.from" :image="site.images[period.from]" />
        <ImageDetails :year="period.to" :image="site.images[period.to]" />
      </div>
    </div>
    <div class="panel">
      <h3 class="panel-title">Beeld {{ year }}</h3>
      <SiteImagery
        v-model:selected-key="selectedKey"
        :site="site"
        :year="year"
        :changes="periodChanges"
        :has-outlines="hasOutlines"
      />
    </div>
    <div class="panel">
      <h3 class="panel-title">
        {{ period.count }} detecties, <span class="area">{{ formatArea(period.area_m2) }}</span>
      </h3>
      <ChangeTable v-model:selected-key="selectedKey" :changes="periodChanges" />
    </div>
  </section>
</template>

<style scoped>
.area {
  text-transform: none;
}

section {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1rem;
}

.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 1.5rem;
  align-items: center;
}

.toggle button + button {
  border-left: 0;
}

.details {
  border-top: 1px solid var(--soft-line);
}
</style>
