<script setup lang="ts">
import { onBeforeUnmount, ref, watch } from 'vue'
import api from '@/services/api'
const props=defineProps<{id:number;nome:string}>(); const url=ref('');let seq=0
watch(()=>props.id,async id=>{const current=++seq;if(url.value)URL.revokeObjectURL(url.value);url.value='';if(!id)return;try{const {data}=await api.get(`/api/coordenacao/pessoas/${id}/foto`,{responseType:'blob'});if(current===seq)url.value=URL.createObjectURL(data)}catch{/* usa iniciais */}},{immediate:true})
onBeforeUnmount(()=>{seq++;if(url.value)URL.revokeObjectURL(url.value)})
</script>
<template><v-avatar size="34" color="#e7eaf0" class="avatar"><v-img v-if="url" :src="url" :alt="`Foto de ${nome}`" cover/><span v-else>{{ nome.slice(0,1).toUpperCase() }}</span></v-avatar></template>
<style scoped>.avatar{color:#405d92;font-weight:700;flex-shrink:0}</style>
