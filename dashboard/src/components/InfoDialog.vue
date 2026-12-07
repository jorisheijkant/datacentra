<script setup>
import { useTemplateRef } from 'vue'
import InfoText from '@/components/InfoText.vue'

const dialog = useTemplateRef('dialog')
</script>

<template>
  <button @click="dialog.showModal()">Over deze monitor</button>
  <dialog ref="dialog" class="panel" aria-labelledby="info-title">
    <div class="panel-title heading">
      <h2 id="info-title">Over deze monitor</h2>
      <button @click="dialog.close()">Sluiten</button>
    </div>
    <InfoText class="panel-body" />
  </dialog>
</template>

<style scoped>
dialog {
  width: min(44rem, 92vw);
  max-height: 85vh;
  padding: 0;
  border-width: 2px;
}

dialog::backdrop {
  background: rgb(0 0 0 / 45%);
}

.heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

h2 {
  font-size: inherit;
}
</style>
