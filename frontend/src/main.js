import { createApp } from 'vue'
import App from './App.vue'
import { claveMediciones, prepararMediciones } from './mediciones.js'
import medicionesUrl from '../mediciones.json?url'
import './tablero.css'

async function iniciar() {
  const contenedor = document.querySelector('#app')
  try {
    const respuesta = await fetch(medicionesUrl)
    if (!respuesta.ok) throw new Error(String(respuesta.status))
    const mediciones = prepararMediciones(await respuesta.json())
    if (!mediciones.fechas.length) {
      contenedor.textContent = 'No hay fechas con mediciones disponibles.'
      return
    }
    createApp(App).provide(claveMediciones, mediciones).mount(contenedor)
  } catch (error) {
    console.error(error)
    contenedor.textContent = 'No se pudo cargar el tablero. Recarga la página para volver a intentarlo.'
  }
}

iniciar()
