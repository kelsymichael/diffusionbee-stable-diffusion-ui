import { ref, onUnmounted } from 'vue'

export function useWebSocket(url: string) {
  const socket = ref<WebSocket | null>(null)
  const isConnected = ref(false)

  function connect(): WebSocket {
    const ws = new WebSocket(url)
    socket.value = ws

    ws.onopen = () => {
      isConnected.value = true
    }

    ws.onclose = () => {
      isConnected.value = false
      socket.value = null
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
    }

    return ws
  }

  function disconnect() {
    socket.value?.close()
  }

  onUnmounted(() => disconnect())

  return { socket, isConnected, connect, disconnect }
}
