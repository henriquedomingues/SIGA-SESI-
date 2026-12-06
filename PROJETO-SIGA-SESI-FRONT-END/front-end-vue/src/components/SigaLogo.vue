<script setup lang="ts">
withDefaults(defineProps<{ light?: boolean; compact?: boolean }>(), { light: false, compact: false })
</script>

<template>
  <div class="siga-logo" :class="{ 'siga-logo--light': light, 'siga-logo--compact': compact }" aria-label="SIGA SESI">
    <span class="siga-logo__mark" aria-hidden="true"><span>S</span><i /></span>
    <span class="siga-logo__type"><strong>SIGA <b>SESI</b></strong><small>EDUCAÇÃO EM CONEXÃO</small></span>
  </div>
</template>

<style scoped>
.siga-logo { display: inline-flex; align-items: center; gap: 10px; color: #252226; line-height: 1; white-space: nowrap; }
.siga-logo__mark { position: relative; width: 43px; height: 43px; display: grid; place-items: center; overflow: hidden; border-radius: 14px; background: #d51e35; color: white; font-size: 26px; font-weight: 900; font-style: italic; letter-spacing: -.1em; box-shadow: 0 6px 18px #c7192d30; }
.siga-logo__mark i { position: absolute; right: -5px; top: -5px; width: 15px; height: 15px; border-radius: 50%; background: #ff8995; }
.siga-logo__type { display: flex; flex-direction: column; gap: 5px; }
.siga-logo__type strong { font-size: 19px; font-weight: 900; letter-spacing: -.045em; }
.siga-logo__type b { color: #d51e35; }
.siga-logo__type small { font-size: 8px; font-weight: 800; letter-spacing: .13em; color: #8b8588; }
.siga-logo--light { color: #fff; }
.siga-logo--light .siga-logo__type b { color: #ffb2ba; }
.siga-logo--light .siga-logo__type small { color: #ffffffb5; }
.siga-logo--compact .siga-logo__mark { width: 38px; height: 38px; border-radius: 12px; font-size: 23px; }
</style>
