<script setup lang="ts">
import { onMounted } from 'vue'
import { useBackendStore } from '@/stores/backend'
import GeneratePage from '@/pages/GeneratePage.vue'

const backend = useBackendStore()

onMounted(() => {
  backend.initialize()
})
</script>

<template>
  <div class="h-screen flex flex-col bg-surface text-white">
    <header class="shrink-0 border-b border-border px-6 py-3 flex items-center justify-between drag-region">
      <h1 class="text-sm font-semibold tracking-wide">DiffusionBee</h1>
      <div class="flex items-center gap-2">
        <span
          class="w-2 h-2 rounded-full"
          :class="backend.isReady ? 'bg-green-400' : 'bg-yellow-400 animate-pulse'"
        />
        <span class="text-xs text-white/40">
          {{ backend.isReady ? 'Ready' : 'Starting...' }}
        </span>
      </div>
    </header>
    <main class="flex-1 overflow-hidden">
      <GeneratePage />
    </main>
  </div>
</template>

<style>
.drag-region {
  -webkit-app-region: drag;
}
.drag-region * {
  -webkit-app-region: no-drag;
}
</style>
