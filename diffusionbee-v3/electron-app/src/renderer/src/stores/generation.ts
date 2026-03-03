import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useBackendStore } from './backend'

export interface GenerationJob {
  id: string
  prompt: string
  status: 'pending' | 'loading' | 'generating' | 'done' | 'error' | 'cancelled'
  progress: number
  totalSteps: number
  imagePath: string | null
  errorMessage: string | null
  statusMessage: string | null
}

export const useGenerationStore = defineStore('generation', () => {
  const currentJob = ref<GenerationJob | null>(null)
  const history = ref<GenerationJob[]>([])

  const isGenerating = computed(() =>
    currentJob.value?.status === 'generating' || currentJob.value?.status === 'loading'
  )

  function generate(params: {
    prompt: string
    negativePrompt?: string
    width?: number
    height?: number
    steps?: number
    guidanceScale?: number
    seed?: number | null
  }) {
    const backend = useBackendStore()
    if (!backend.wsUrl) return

    const job: GenerationJob = {
      id: crypto.randomUUID(),
      prompt: params.prompt,
      status: 'pending',
      progress: 0,
      totalSteps: params.steps ?? 25,
      imagePath: null,
      errorMessage: null,
      statusMessage: null,
    }
    currentJob.value = job

    const ws = new WebSocket(`${backend.wsUrl}/ws/generate`)

    ws.onopen = () => {
      job.status = 'loading'
      ws.send(JSON.stringify({
        prompt: params.prompt,
        negative_prompt: params.negativePrompt ?? '',
        width: params.width ?? 512,
        height: params.height ?? 512,
        steps: params.steps ?? 25,
        guidance_scale: params.guidanceScale ?? 7.5,
        seed: params.seed ?? null,
      }))
    }

    ws.onmessage = (event: MessageEvent) => {
      const data = JSON.parse(event.data)

      switch (data.type) {
        case 'status':
          job.statusMessage = data.message
          if (data.message === 'Generating...') {
            job.status = 'generating'
          }
          break
        case 'progress':
          job.status = 'generating'
          job.progress = data.step
          job.totalSteps = data.total
          break
        case 'done':
          job.status = 'done'
          job.imagePath = data.image_path
          job.progress = job.totalSteps
          history.value.unshift({ ...job })
          break
        case 'error':
          job.status = 'error'
          job.errorMessage = data.message
          break
        case 'cancelled':
          job.status = 'cancelled'
          break
      }
    }

    ws.onerror = () => {
      job.status = 'error'
      job.errorMessage = 'WebSocket connection failed'
    }

    ws.onclose = () => {
      if (job.status === 'generating' || job.status === 'loading') {
        job.status = 'error'
        job.errorMessage = 'Connection lost'
      }
    }
  }

  return { currentJob, history, isGenerating, generate }
})
