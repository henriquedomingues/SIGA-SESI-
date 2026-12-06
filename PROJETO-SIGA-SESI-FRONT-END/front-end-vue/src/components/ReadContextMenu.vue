<script setup lang="ts">
defineProps<{open:boolean;x:number;y:number}>()
const emit=defineEmits<{close:[];mark:[]}>()
</script>
<template><Teleport to="body"><div v-if="open" class="read-menu-backdrop" @click="emit('close')" @contextmenu.prevent="emit('close')"><div class="read-menu" :style="{left:`${x}px`,top:`${y}px`}" role="menu" @click.stop><button role="menuitem" @click="emit('mark')"><span>✓</span> Marcar tudo como lido</button></div></div></Teleport></template>
<style scoped>.read-menu-backdrop{position:fixed;inset:0;z-index:3000}.read-menu{position:fixed;background:#fff;color:#2c272a;border:1px solid #e7dfe2;border-radius:12px;box-shadow:0 12px 35px #0003;padding:5px;min-width:200px}.read-menu button{width:100%;text-align:left;padding:11px 12px;border-radius:8px;font-size:13px;cursor:pointer}.read-menu button:hover{background:#f8edef}.read-menu span{color:#c7192d;margin-right:8px}:global(html[data-theme='dark']) .read-menu{background:#29262b;color:#f5eff1;border-color:#4b4247}</style>
