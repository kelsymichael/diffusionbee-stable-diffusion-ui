import { describe, it, expect, beforeEach, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useBackendStore } from '@/stores/backend'

describe('backend store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('starts not ready', () => {
    const store = useBackendStore()
    expect(store.isReady).toBe(false)
    expect(store.port).toBeNull()
  })

  it('computes base URL from port', () => {
    const store = useBackendStore()
    store.port = 8765
    expect(store.baseUrl).toBe('http://127.0.0.1:8765')
    expect(store.wsUrl).toBe('ws://127.0.0.1:8765')
  })

  it('returns null URLs when no port', () => {
    const store = useBackendStore()
    expect(store.baseUrl).toBeNull()
    expect(store.wsUrl).toBeNull()
  })
})
