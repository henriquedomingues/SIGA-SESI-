<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import api from '@/services/api'

const props = withDefaults(defineProps<{ studentId: number; name: string; size?: number }>(), { size: 36 })
const url = ref('')
let requestId = 0
const initials = computed(() => props.name.trim().split(/\s+/).slice(0, 2).map(part => part[0]).join('').toUpperCase() || '?')
function clearPhoto() {
  if (url.value) URL.revokeObjectURL(url.value)
  url.value = ''
}
watch(() => props.studentId, async id => {
  const current = ++requestId
  clearPhoto()
  if (!id) return
  try {
    const response = await api.get(`/api/professor/alunos/${id}/foto`, { responseType: 'blob' })
    if (current === requestId) url.value = URL.createObjectURL(response.data)
  } catch { /* Alunos sem foto usam as iniciais. */ }
}, { immediate: true })
onBeforeUnmount(() => { requestId++; clearPhoto() })
</script>

<template>
  <v-avatar :size="size" color="#f5e4e7" class="student-avatar">
    <v-img v-if="url" :src="url" :alt="`Foto de ${name}`" cover />
    <span v-else aria-hidden="true">{{ initials }}</span>
  </v-avatar>
</template>

<style scoped>
.student-avatar { flex: 0 0 auto; color: #b42035; font-weight: 800; font-size: .72rem; }
</style>
