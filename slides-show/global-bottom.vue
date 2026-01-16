<script setup lang="ts">
import { useNav } from '@slidev/client'

const { currentSlideRoute } = useNav()
</script>

<template>
  <div class="pointer-events-none">
    <div class="fixed inset-0 -z-10 bg-gradient-to-br from-black via-[#0b0f1a] to-[#101827]" />
    <div class="fixed bottom-6 left-8 text-sm text-zinc-400">
      GitHub Agent · v0.2.0
    </div>
    <div class="fixed bottom-6 right-8 text-sm text-zinc-400">
      {{ currentSlideRoute?.no }}
    </div>
  </div>
</template>
