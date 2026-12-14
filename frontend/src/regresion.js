// Las jornadas llegan en orden cronológico para reservar las últimas como prueba.
export function entrenarRegresion(jornadas) {
  const dias = jornadas.filter(dia => dia.minutosValidos === 1440 &&
    Number.isFinite(dia.temperatura) && Number.isFinite(dia.energia))
  const corte = Math.floor(dias.length * 0.8)
  if (corte < 2) return null

  const entrenamiento = dias.slice(0, corte)
  const prueba = dias.slice(corte)
  const media = (muestra, valor) => muestra.reduce((suma, dia) => suma + valor(dia), 0) / muestra.length
  const temperaturaMedia = media(entrenamiento, dia => dia.temperatura)
  const energiaMedia = media(entrenamiento, dia => dia.energia)
  let covarianza = 0
  let varianza = 0
  for (const dia of entrenamiento) {
    const diferencia = dia.temperatura - temperaturaMedia
    covarianza += diferencia * (dia.energia - energiaMedia)
    varianza += diferencia * diferencia
  }
  if (varianza === 0) return null

  const pendiente = covarianza / varianza
  const estimar = temperatura => energiaMedia + pendiente * (temperatura - temperaturaMedia)
  const temperaturas = entrenamiento.map(dia => dia.temperatura)
  return {
    estimar, temperaturaMedia,
    minimo: Math.min(...temperaturas),
    maximo: Math.max(...temperaturas),
    entrenamiento: entrenamiento.length,
    prueba: prueba.length,
    error: media(prueba, dia => Math.abs(dia.energia - estimar(dia.temperatura))),
    errorBase: media(prueba, dia => Math.abs(dia.energia - energiaMedia))
  }
}
