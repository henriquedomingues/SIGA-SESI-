<script setup lang="ts">
import ProfessorDesign from './design.vue'
import ConversationPanel from '@/components/ConversationPanel.vue'
</script>
<template><ProfessorDesign title="Mensagens" eyebrow="COORDENAÇÃO" description="Acompanhe suas conversas sobre alunos e atividades." active="messages"><section class="messages-card"><ConversationPanel /></section></ProfessorDesign></template>
<style scoped>.messages-card{max-width:1440px;margin:auto;padding:22px;border-radius:20px;background:white}:global(.theme-dark) .messages-card{background:#242125}</style>
