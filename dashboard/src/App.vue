<script setup>
import InfoDialog from '@/components/InfoDialog.vue'
import OverviewMap from '@/components/OverviewMap.vue'
import SiteList from '@/components/SiteList.vue'
import SiteViewer from '@/components/SiteViewer.vue'
import { useSites } from '@/composables/useSites'

const { sites, selectedId, selectedSite, errorMessage } = useSites()
</script>

<template>
  <header class="panel">
    <div>
      <h1>Bouwmonitor datacentra</h1>
      <p>
        Detecties zijn niet geverifieerde uitkomsten van een model. Controleer elke detectie op de
        beelden.
      </p>
    </div>
    <InfoDialog />
  </header>
  <p v-if="errorMessage" class="panel error" role="alert">{{ errorMessage }}</p>
  <main>
    <aside>
      <div class="panel">
        <h2 class="panel-title">Locaties</h2>
        <OverviewMap v-model:selected-id="selectedId" :sites="sites" />
      </div>
      <nav class="panel" aria-label="Datacentra">
        <h2 class="panel-title">Datacentra ({{ sites.length }})</h2>
        <SiteList v-model:selected-id="selectedId" :sites="sites" />
      </nav>
    </aside>
    <SiteViewer v-if="selectedSite" :key="selectedSite.id" :site="selectedSite" />
  </main>
</template>

<style scoped>
header {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding: 0.75rem 1rem;
  border-width: 2px;
}

h1 {
  font-size: 1.25rem;
  text-transform: uppercase;
}

header p {
  color: var(--muted);
}

.error {
  margin-bottom: 1rem;
  padding: 0.75rem 1rem;
  color: var(--warning);
}

main {
  display: grid;
  grid-template-columns: minmax(260px, 340px) minmax(0, 1fr);
  gap: 1rem;
  align-items: start;
}

aside {
  display: grid;
  gap: 1rem;
}

@media (max-width: 800px) {
  main {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
