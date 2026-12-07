import { computed, onMounted, ref } from 'vue'
import { fetchSites } from '@/services/resultsSource'

export function useSites() {
  const sites = ref([])
  const selectedId = ref(null)
  const errorMessage = ref('')
  const selectedSite = computed(() => sites.value.find((site) => site.id === selectedId.value))

  onMounted(async () => {
    try {
      sites.value = await fetchSites()
      selectedId.value = sites.value[0]?.id ?? null
    } catch (error) {
      errorMessage.value = error.message
    }
  })

  return { sites, selectedId, selectedSite, errorMessage }
}
