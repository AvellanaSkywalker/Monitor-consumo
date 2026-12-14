<script setup>
import { computed, ref, watch } from 'vue'
import { entrenarRegresion } from '../regresion.js'
import { usarMediciones } from '../mediciones.js'

const { fechas, jornadas } = usarMediciones()
const modelo = entrenarRegresion(fechas.map(fecha => jornadas[fecha]))
const temperatura = ref(modelo ? Number(modelo.temperaturaMedia.toFixed(2)) : 0)
const estimacion = computed(() => {
  if (!modelo || !Number.isFinite(temperatura.value) ||
      temperatura.value < modelo.minimo || temperatura.value > modelo.maximo) return null
  return modelo.estimar(temperatura.value)
})
const desde = ref(fechas[0]);
const hasta = ref(fechas.at(-1));
const filas = computed(() => fechas.filter(f => f >= desde.value && f <= hasta.value && jornadas[f].temperatura !== null));
const minT = computed(() => Math.floor(Math.min(...filas.value.map(f => jornadas[f].temperatura))));
const maxT = computed(() => Math.max(minT.value+1, Math.ceil(Math.max(...filas.value.map(f => jornadas[f].temperatura)))));
const alto = computed(() => 1.05*Math.max(0.1,...filas.value.map(f => jornadas[f].energia)));
const verTabla = ref(false)
const pagina = ref(0)
const porPagina = 4
const paginas = computed(() => Math.ceil(filas.value.length / porPagina))
const visibles = computed(() => filas.value.slice(pagina.value * porPagina, (pagina.value + 1) * porPagina))
watch([desde, hasta], () => { pagina.value = 0 })
</script>

<template>
  <section class="comparacion">
  <h2>Temperatura y energía del pico diario</h2>
  <div class="filtros"><label>Desde <select v-model="desde" @change="hasta = hasta < desde ? desde : hasta"><option v-for="f in fechas">{{ f }}</option></select></label>
  <label>Hasta <select v-model="hasta"><option v-for="f in fechas.filter(f => f >= desde)">{{ f }}</option></select></label></div>
    <div v-if="modelo" class="modelo">
    <label>Regresión lineal · Temperatura media (°C)
      <input type="number" step="any" :min="modelo.minimo" :max="modelo.maximo" v-model.number="temperatura">
    </label>
    <output aria-live="polite">{{ estimacion === null ? 'Introduce un valor entre ' + modelo.minimo.toFixed(2) + ' y ' + modelo.maximo.toFixed(2) + ' °C' : 'Pico estimado: ' + estimacion.toFixed(3) + ' kWh' }}</output>
    <small>Error absoluto medio: {{ modelo.error.toFixed(3) }} kWh · {{ modelo.prueba }} días de prueba</small>
  </div>
  <p v-else>Faltan días completos con temperaturas distintas para ajustar la regresión.</p>
  <div class="acciones"><p aria-live="polite">{{ filas.length }} días con cobertura completa</p><button v-if="filas.length" @click="verTabla = !verTabla">{{ verTabla ? 'Ver gráfica' : 'Ver tabla' }}</button></div>
  <div v-if="filas.length && !verTabla" class="grafica"><svg viewBox="0 0 800 220" role="img" aria-label="Temperatura media y energía del pico por día">
  <text x="5" y="16">kWh</text><g v-for="i in [0,1,2,3]"><line x1="54" x2="776" :y1="175-i*50" :y2="175-i*50"></line><text x="45" text-anchor="end" :y="179-i*50">{{ (alto*i/3).toFixed(2) }}</text></g>
  <text x="54" y="200">{{ minT }}°</text><text x="776" y="200" text-anchor="end">{{ maxT }}°</text><text x="405" y="204" text-anchor="middle">Temperatura media (°C)</text>
  <circle v-for="f in filas" :cx="54+722*(jornadas[f].temperatura-minT)/(maxT-minT)" :cy="175-150*jornadas[f].energia/alto" r="4" fill="var(--rojo)" opacity=".7"><title>{{ f }} · {{ jornadas[f].energia.toFixed(6) }} kWh</title></circle></svg></div>
  <p v-if="!filas.length">Amplía el intervalo para encontrar días con mediciones completas.</p>
  <div v-if="verTabla && filas.length"><table><thead><tr><th>Fecha</th><th>Temperatura media (°C)</th><th>Energía del pico (kWh)</th></tr></thead><tbody><tr v-for="f in visibles" :key="f"><td>{{ f }}</td><td>{{ jornadas[f].temperatura.toFixed(2) }}</td><td>{{ jornadas[f].energia.toFixed(6) }}</td></tr></tbody></table>
    <div class="paginacion">
      <button :disabled="pagina === 0" @click="pagina--">Anterior</button>
      <span aria-live="polite">{{ pagina + 1 }} / {{ paginas }}</span>
      <button :disabled="pagina + 1 >= paginas" @click="pagina++">Siguiente</button>
    </div>
  </div>
  </section>
</template>


