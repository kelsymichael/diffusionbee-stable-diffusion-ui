import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useBackendStore = defineStore('backend', () => {
  const port = ref<number | null>(null)
  const isReady = ref(false)

  const baseUrl = computed(() =>
    port.value ? `http://127.0.0.1:${port.value}` : null
  )

  const wsUrl = computed(() =>
    port.value ? `ws://127.0.0.1:${port.value}` : null
  )

  async function initialize() {
    // Try to get port from Electron
    if (window.electronAPI) {
      const p = await window.electronAPI.getBackendPort()
      if (p) {
        port.value = p
        isReady.value = true
        return
      }

      // Listen for backend-ready event
      window.electronAPI.onBackendReady((p) => {
        port.value = p
        isReady.value = true
      })
    } else {
      // Dev mode in browser — assume default port
      port.value = 8765
      isReady.value = true
    }
  }

  return { port, isReady, baseUrl, wsUrl, initialize }
})
