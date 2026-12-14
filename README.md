# Consumo eléctrico doméstico

Este proyecto identifica la media hora de mayor consumo eléctrico de cada día en una vivienda del noreste de México. El [tablero en Vue](frontend/src/App.vue) permite consultar la potencia minuto a minuto y comparar la energía de esos intervalos con la temperatura exterior en los días con mediciones completas. La aplicación usa Vue 3 y Vite.

## Iniciar el tablero

Desde la raíz del proyecto, con Node.js 22.12 o posterior:

```sh
npm ci
npm run dev
```

Abre la dirección local que imprime Vite. Para compilar la aplicación en `dist/` y probar esa versión, ejecuta `npm run build` y después `npm run preview`.

| Ubicación | Contenido |
|---|---|
| [frontend/src/App.vue](frontend/src/App.vue) | Aplicación interactiva. |
| [app/analisis.py](app/analisis.py) | Funciones de carga, consulta y cálculo de los indicadores. |
| [datos](datos/) | Mediciones originales en CSV. |
| [docs/graficas](docs/graficas/) | Curva de potencia diaria y gráfica de temperatura frente a energía del pico, en PNG y SVG. |

## Arquitectura del sistema

El proyecto sigue una **arquitectura por capas con procesamiento por lotes y presentación en Vue**. Las mediciones históricas se preparan cuando cambia el CSV. Durante la consulta, el navegador lee el resultado local y responde a los filtros sin conexión.

| Capa | Responsabilidad | Implementación |
|---|---|---|
| Acceso a datos | Validar el CSV, tratar duplicados y consultar las lecturas de cada día en orden. | [importar y consultar](app/repositorio.py) con SQLite temporal |
| Dominio | Calcular la cobertura, la temperatura media y el intervalo continuo de 30 minutos con mayor energía. | [resumir](app/consumo.py), que recibe lecturas y devuelve indicadores |
| Aplicación | Coordinar la carga, el cálculo diario y la publicación del conjunto completo. | [Generador del tablero](app/generar.py) |
| Presentación | Seleccionar días, filtrar periodos y representar indicadores, gráficas y tablas. | [Aplicación Vue](frontend/src/App.vue), [componentes](frontend/src/components) y [estilos](frontend/src/tablero.css) |

La preparación y la consulta se conectan mediante `frontend/mediciones.json`. Cada fecha contiene un resumen (minuto inicial del pico, energía en kWh, minutos válidos y temperatura media) y una serie de 1 440 potencias en W. Un valor ausente se representa con `null`. El generador sustituye el archivo publicado cuando termina de procesar todas las fechas.

Para regenerar las mediciones después de actualizar el CSV, ejecutar desde la raíz del proyecto con Python 3.8 o posterior:

```sh
python -m app.generar
```

Vite detecta los cambios en las mediciones durante el desarrollo. Para publicar los datos actualizados, vuelve a ejecutar `npm run build`.
