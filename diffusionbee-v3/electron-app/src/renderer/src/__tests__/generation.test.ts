import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useGenerationStore } from '@/stores/generation'
import { useBackendStore } from '@/stores/backend'

// Mock WebSocket
class MockWebSocket {
  onopen: (() => void) | null = null
  onmessage: ((event: { data: string }) => void) | null = null
  onerror: (() => void) | null = null
  onclose: (() => void) | null = null
  sent: string[] = []

  send(data: string) {
    this.sent.push(data)
  }
  close() {}
}

vi.stubGlobal('WebSocket', vi.fn(() => new MockWebSocket()))

describe('generation store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('starts with no current job', () => {
    const store = useGenerationStore()
    expect(store.currentJob).toBeNull()
    expect(store.isGenerating).toBe(false)
    expect(store.history).toHaveLength(0)
  })

  it('creates a job when generate is called', () => {
    const backend = useBackendStore()
    backend.port = 8765
    backend.isReady = true

    const store = useGenerationStore()
    store.generate({ prompt: 'a cat' })

    expect(store.currentJob).not.toBeNull()
    expect(store.currentJob!.prompt).toBe('a cat')
    expect(store.currentJob!.status).toBe('pending')
  })
})
