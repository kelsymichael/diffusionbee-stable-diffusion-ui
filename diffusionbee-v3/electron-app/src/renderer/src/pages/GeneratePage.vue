<script setup lang="ts">
import { ref, computed } from 'vue'
import { useGenerationStore } from '@/stores/generation'
import { storeToRefs } from 'pinia'

const store = useGenerationStore()
const { currentJob, isGenerating } = storeToRefs(store)

const prompt = ref('')
const negativePrompt = ref('')
const steps = ref(25)
const guidanceScale = ref(7.5)
const width = ref(512)
const height = ref(512)
const seed = ref<number | null>(null)

const progressPercent = computed(() => {
  if (!currentJob.value || currentJob.value.totalSteps === 0) return 0
  return Math.round((currentJob.value.progress / currentJob.value.totalSteps) * 100)
})

function handleGenerate() {
  if (!prompt.value.trim() || isGenerating.value) return
  store.generate({
    prompt: prompt.value,
    negativePrompt: negativePrompt.value,
    steps: steps.value,
    guidanceScale: guidanceScale.value,
    width: width.value,
    height: height.value,
    seed: seed.value,
  })
}

function handleKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
    handleGenerate()
  }
}
</script>

<template>
  <div class="flex h-full">
    <!-- Left panel: controls -->
    <div class="w-[350px] shrink-0 border-r border-border p-5 overflow-y-auto">
      <div class="space-y-4">
        <!-- Prompt -->
        <div>
          <label class="block text-sm text-white/60 mb-1.5">Prompt</label>
          <textarea
            v-model="prompt"
            rows="4"
            class="w-full rounded-lg bg-surface-alt border border-border px-3 py-2 text-sm text-white placeholder-white/30 focus:outline-none focus:ring-2 focus:ring-primary resize-none"
            placeholder="Describe the image you want to create..."
            @keydown="handleKeydown"
          />
        </div>

        <!-- Negative prompt -->
        <div>
          <label class="block text-sm text-white/60 mb-1.5">Negative Prompt</label>
          <textarea
            v-model="negativePrompt"
            rows="2"
            class="w-full rounded-lg bg-surface-alt border border-border px-3 py-2 text-sm text-white placeholder-white/30 focus:outline-none focus:ring-2 focus:ring-primary resize-none"
            placeholder="What to avoid..."
          />
        </div>

        <!-- Steps -->
        <div>
          <label class="block text-sm text-white/60 mb-1.5">
            Steps: {{ steps }}
          </label>
          <input
            v-model.number="steps"
            type="range"
            min="1"
            max="100"
            class="w-full accent-primary"
          />
        </div>

        <!-- Guidance Scale -->
        <div>
          <label class="block text-sm text-white/60 mb-1.5">
            Guidance Scale: {{ guidanceScale }}
          </label>
          <input
            v-model.number="guidanceScale"
            type="range"
            min="1"
            max="30"
            step="0.5"
            class="w-full accent-primary"
          />
        </div>

        <!-- Dimensions -->
        <div class="flex gap-3">
          <div class="flex-1">
            <label class="block text-sm text-white/60 mb-1.5">Width</label>
            <select
              v-model.number="width"
              class="w-full rounded-lg bg-surface-alt border border-border px-3 py-2 text-sm text-white"
            >
              <option :value="256">256</option>
              <option :value="384">384</option>
              <option :value="512">512</option>
              <option :value="640">640</option>
              <option :value="768">768</option>
            </select>
          </div>
          <div class="flex-1">
            <label class="block text-sm text-white/60 mb-1.5">Height</label>
            <select
              v-model.number="height"
              class="w-full rounded-lg bg-surface-alt border border-border px-3 py-2 text-sm text-white"
            >
              <option :value="256">256</option>
              <option :value="384">384</option>
              <option :value="512">512</option>
              <option :value="640">640</option>
              <option :value="768">768</option>
            </select>
          </div>
        </div>

        <!-- Seed -->
        <div>
          <label class="block text-sm text-white/60 mb-1.5">Seed (optional)</label>
          <input
            v-model.number="seed"
            type="number"
            class="w-full rounded-lg bg-surface-alt border border-border px-3 py-2 text-sm text-white placeholder-white/30 focus:outline-none focus:ring-2 focus:ring-primary"
            placeholder="Random"
          />
        </div>

        <!-- Generate button -->
        <button
          :disabled="!prompt.trim() || isGenerating"
          class="w-full rounded-lg bg-primary hover:bg-primary-hover disabled:opacity-50 disabled:cursor-not-allowed px-4 py-2.5 text-sm font-medium text-white transition-colors"
          @click="handleGenerate"
        >
          {{ isGenerating ? 'Generating...' : 'Generate' }}
        </button>
      </div>
    </div>

    <!-- Right panel: output -->
    <div class="flex-1 flex items-center justify-center p-8">
      <!-- Progress -->
      <div
        v-if="currentJob && (currentJob.status === 'loading' || currentJob.status === 'generating')"
        class="text-center space-y-4"
      >
        <div class="w-64 h-2 rounded-full bg-surface-alt overflow-hidden">
          <div
            class="h-full bg-primary rounded-full transition-all duration-300"
            :style="{ width: `${progressPercent}%` }"
          />
        </div>
        <p class="text-sm text-white/60">
          {{ currentJob.statusMessage ?? `Step ${currentJob.progress} / ${currentJob.totalSteps}` }}
        </p>
      </div>

      <!-- Result image -->
      <div v-else-if="currentJob?.status === 'done' && currentJob.imagePath" class="max-w-full max-h-full">
        <img
          :src="`file://${currentJob.imagePath}`"
          alt="Generated image"
          class="max-w-full max-h-[calc(100vh-160px)] rounded-lg shadow-2xl object-contain"
        />
      </div>

      <!-- Error -->
      <div v-else-if="currentJob?.status === 'error'" class="text-center space-y-2">
        <p class="text-red-400 text-sm">Generation failed</p>
        <p class="text-white/40 text-xs">{{ currentJob.errorMessage }}</p>
      </div>

      <!-- Empty state -->
      <div v-else class="text-center space-y-2">
        <p class="text-white/30 text-lg">Enter a prompt and hit Generate</p>
        <p class="text-white/20 text-sm">Cmd+Enter to generate</p>
      </div>
    </div>
  </div>
</template>
