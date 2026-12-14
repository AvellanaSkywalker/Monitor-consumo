import { inject } from 'vue'

export const claveMediciones = Symbol('mediciones')
export const usarMediciones = () => inject(claveMediciones)

const formatoFecha = new Intl.DateTimeFormat('es-MX', { day: 'numeric', month: 'short', year: 'numeric' });
export const fechaCorta = fecha => formatoFecha.format(new Date(fecha + 'T12:00:00'));

export function prepararMediciones(datos) {
  const jornadas = Object.fromEntries(Object.entries(datos).map(([fecha, [resumen, potencias]]) => {
    const [inicio, energia, minutosValidos, temperatura] = resumen;
    return [fecha, { inicio, energia, minutosValidos, temperatura, potencias }];
  }));
  const fechas = Object.keys(jornadas).sort();
  const periodo = fechas.length ? fechaCorta(fechas[0]) + ' – ' + fechaCorta(fechas.at(-1)) : ''
  return { jornadas, fechas, periodo }
}
