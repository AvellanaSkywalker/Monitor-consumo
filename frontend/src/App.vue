<script setup>
import { ref } from 'vue'
import { usarMediciones } from './mediciones.js'
import DetalleDiario from './components/DetalleDiario.vue'
import CompararDias from './components/CompararDias.vue'

const { periodo } = usarMediciones()
const vistas = ['Detalle diario', 'Comparar días']
const vista = ref(vistas[0])
</script>

<template>
  <main>
  <header><span class="marca" aria-hidden="true">ϟ</span> Monitor de energía
  <nav aria-label="Vista del tablero"><button v-for="opcion in vistas" :key="opcion" :aria-pressed="vista === opcion" @click="vista = opcion">{{ opcion }}</button></nav></header>
  <div class="portada"><div><h1>Consumo eléctrico doméstico</h1>
  <p>Vivienda del noreste de México · {{ periodo }}</p></div></div>
  <KeepAlive>
    <component :is="vista === vistas[0] ? DetalleDiario : CompararDias" />
  </KeepAlive>
  </main>
</template>
