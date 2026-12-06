import { onMounted, onUnmounted, ref } from 'vue'
import { jwtDecode } from 'jwt-decode'
import api from '@/services/api'
type Key = 'mensagens'|'notificacoes'|'pendentes'
export function useCounts() {
 const counts=ref({mensagens:0,notificacoes:0,pendentes:0}), menu=ref({open:false,x:0,y:0,key:'pendentes' as Key}); let timer: ReturnType<typeof setInterval> | undefined
 let pendingIds:number[]=[]
 let user='anonymous'; try { const token=localStorage.getItem('token'); if(token) user=String(jwtDecode<{sub:string}>(token).sub) } catch {/* invalid token */}
 const storageKey=`siga-pendencias-vistas-${user}`
 function seen():number[]{try {const data=JSON.parse(localStorage.getItem(storageKey)||'[]');return Array.isArray(data)?data:[]}catch{return []}}
 async function refresh(){try{const data=(await api.get('/api/contadores')).data;pendingIds=data.pendentes_ids||[];const old=seen().filter(id=>pendingIds.includes(id));localStorage.setItem(storageKey,JSON.stringify(old));counts.value={...data,pendentes:pendingIds.filter(id=>!old.includes(id)).length}}catch{/* preserve last value */}}
 function openContext(event:MouseEvent,key:Key){menu.value={open:true,x:Math.min(event.clientX,window.innerWidth-210),y:Math.min(event.clientY,window.innerHeight-60),key}}
 async function markRead(){try{if(menu.value.key==='pendentes')localStorage.setItem(storageKey,JSON.stringify(pendingIds));else await api.post('/api/contadores/lidas',null,{params:{tipo:menu.value.key}});menu.value.open=false;await refresh();window.dispatchEvent(new Event('siga-refresh'));if(menu.value.key==='notificacoes')window.dispatchEvent(new Event('siga-read-all'))}catch{menu.value.open=false}}
 onMounted(()=>{refresh();timer=setInterval(refresh,10000);window.addEventListener('siga-refresh',refresh)})
 onUnmounted(()=>{if(timer)clearInterval(timer);window.removeEventListener('siga-refresh',refresh)})
 return {counts,refresh,menu,openContext,markRead}
}
