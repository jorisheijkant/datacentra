import { computed, ref, watchEffect } from 'vue'
import { fetchChanges } from '@/services/resultsSource'
import { filterChanges, findLongestPeriod, listPeriods } from '@/utils/periods'

export function useSiteChanges(site) {
  const changes = ref([])
  const periods = computed(() => listPeriods(site))
  const period = ref(findLongestPeriod(periods.value))
  const periodChanges = computed(() => filterChanges(changes.value, period.value))

  watchEffect(async () => {
    changes.value = await fetchChanges(site.id)
  })

  return { periods, period, periodChanges }
}
