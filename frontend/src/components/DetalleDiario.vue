<script setup>
import { computed, ref } from 'vue'
import { usarMediciones, fechaCorta } from '../mediciones.js'
import Indicador from './Indicador.vue'

const { fechas, jornadas } = usarMediciones()
const dia = ref(fechas.reduce((a,b) => (jornadas[b].energia ?? -1) > (jornadas[a].energia ?? -1) ? b : a));
const resumen = computed(() => jornadas[dia.value]);
const valores = computed(() => resumen.value.potencias);
const maximo = computed(() => Math.max(1, ...valores.value));
const x = minuto => 54 + 722 * minuto / 1440;
const curva = computed(() => valores.value.map((v,i,serie) => {
  if (v === null) return '';
  const comando = serie[i-1] == null ? 'M' : 'L';
  return comando + x(i).toFixed(2) + ' ' + (175-150*v/maximo.value).toFixed(2);
}).join(' '));
const hora = m => [Math.floor(m/60),m%60].map(v => String(v).padStart(2,'0')).join(':');
const indice = computed(() => fechas.indexOf(dia.value));
</script>

<template>
  <section>
  <div class="cabecera"><h2>Resumen diario</h2>
  <div class="selector"><button aria-label="Día anterior" :disabled="indice === 0" @click="dia = fechas[indice-1]">‹</button>
  <select aria-label="Día de consulta" v-model="dia"><option v-for="f in fechas" :key="f" :value="f">{{ fechaCorta(f) }}</option></select>
  <button aria-label="Día siguiente" :disabled="indice === fechas.length-1" @click="dia = fechas[indice+1]">›</button></div></div>
  <div class="metricas">
  <Indicador titulo="Energía del pico" :valor="resumen.energia?.toFixed(6) ?? '—'" unidad="kWh"></Indicador>
  <Indicador titulo="Media hora de mayor consumo" :valor="resumen.inicio === null ? 'Sin ventana válida' : hora(resumen.inicio) + ' – ' + hora(resumen.inicio+30)"></Indicador>
  <Indicador titulo="Minutos con medición" :valor="resumen.minutosValidos" unidad="/ 1440"></Indicador>
  </div>
  <article><h2>Potencia por minuto</h2><div class="grafica"><svg viewBox="0 0 800 215" role="img" aria-label="Potencia por minuto y franja del pico de consumo">
  <rect v-if="resumen.inicio !== null" :x="x(resumen.inicio)" y="25" width="15" height="150" fill="var(--franja)"></rect>
  <g v-for="i in [0,1,2,3]"><line x1="54" x2="776" :y1="175-i*50" :y2="175-i*50"></line><text x="45" text-anchor="end" :y="179-i*50">{{ Math.round(maximo*i/3) }}</text></g>
  <text x="14" y="16">W</text><text v-for="h in [0,6,12,18,24]" :x="x(h*60)" y="201" :text-anchor="h === 24 ? 'end' : 'middle'">{{ hora(h*60) }}</text>
  <path :d="curva" fill="none" stroke="var(--rojo)" stroke-width="1.6"></path></svg></div>
  <p class="leyenda">Franja sombreada · Media hora de mayor consumo</p></article>
  </section>
</template>

