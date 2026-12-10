# Registro del desarrollo

## Punto de partida

El registro toma como referencia el commit `c8d5d34`, que integró la
pantalla de Producción y la recepción de aportes por subsistema.

| Componente | Estado | Referencia |
| --- | --- | --- |
| Producción | El cálculo por área y rendimiento está disponible para fríjol. El modelo logístico simula seis cultivos con parámetros sintéticos y admite comparar sus curvas. | [API](../subsistemas/produccion/api.py), [ecuaciones](../subsistemas/produccion/marco_teorico.md) |
| Serie agrícola municipal | La app permite comparar las toneladas reportadas por cultivo, presentación y año entre 2019 y 2025. | [Corte EVA y metodología](../subsistemas/produccion/datos/README.md#comparación-municipal-de-cosechas) |
| Aportes comunitarios | Producción, Consumo e Intercambio y pérdidas aceptan registro manual e importación CSV. Las cargas se pueden asociar a una comunidad mediante un código configurado en el servidor. | [Backend](../backend/README.md#aportes-comunitarios) |
| Consumo e Intercambio y pérdidas | Las pantallas registran observaciones. Las ecuaciones de los modelos siguen pendientes. | [Consumo](../subsistemas/consumo/modelo.py), [Intercambio y pérdidas](../subsistemas/intercambio_perdidas/modelo.py) |
| Motor e hidrología | Quedan pendientes el balance de inventario y el subsistema hídrico. | [Motor](../motor/README.md), [datos hídricos requeridos](../README.md#datos-para-el-futuro-subsistema-hídrico) |

## Consolidación inicial del artículo

Se comprobó la cobertura y unicidad del corte EVA por año, cultivo y
presentación. Se volvieron a ejecutar los escenarios de fríjol, papa,
arveja, maíz, fresa y haba con los parámetros vigentes. El
[borrador](articulo.md) presenta las estadísticas municipales y las
proyecciones de lote en tablas diferentes para respetar sus unidades y
escalas. Quedan pendientes mediciones comparables para calibrar y validar
los parámetros.

## Extracción de la ecuación logística

La solución analítica quedó en
[`comun/modelos/logistico.py`](../comun/modelos/logistico.py). Producción
la llama desde
[`modelo_matematico_produccion.py`](../subsistemas/produccion/modelo_matematico_produccion.py),
donde la biomasa final se convierte en toneladas de cosecha. Se verificó
la equivalencia de las curvas y los flujos para los seis cultivos con los
valores por defecto y con condiciones editadas. Los valores del artículo
se conservan.

## Tasa logística por intervalo

La función compartida y el modelo matemático de Producción aceptan una
tasa constante o una tasa por cada intervalo diario. Con tasas variables,
el exponente se calcula usando la suma acumulada de las tasas. Se
verificó un escenario con dos tramos y un intervalo sin crecimiento,
el rechazo de series inválidas y los resultados de los seis escenarios
constantes del artículo. Los controles actuales de la página usan tasa
constante.

## Observaciones en la gráfica de Producción

La tabla y los formularios de datos observados aparecen antes del modelo.
La gráfica superpone las mediciones de biomasa del cultivo activo y permite
usar una observación como condición inicial. Se muestran puntos por
medición y pueden corresponder a lotes distintos. El ajuste y la validación
del modelo con series por lote quedan pendientes.

## Consulta de observaciones por lote

La tabla se agrupa por lote y comunidad y se ordena por fecha dentro de
cada grupo. En la gráfica se elige un lote del cultivo activo y se muestran
sus mediciones de biomasa y sus opciones de condición inicial. El cambio es
de visualización y conserva las observaciones y los cálculos guardados.

## Preparación del alojamiento privado

`backend/wsgi.py` ofrece una entrada para alojar la app en PythonAnywhere
con autenticación para las páginas y las API. Comparte las rutas del servidor
local. Se verificaron la exigencia de credenciales, las rutas de consulta,
la validación de una solicitud POST, la falta de acceso HTTP directo a SQLite
y las dos pruebas de Producción. Queda pendiente verificar el despliegue HTTPS
y la migración en la cuenta de alojamiento.

## Actualizaciones desde GitHub

Se preparó un flujo de GitHub Actions para publicar el código de `main`.
El cargador de PythonAnywhere usa el directorio privado de la instalación
original para abrir las bases existentes. La activación en GitHub
y la comprobación de la primera actualización quedan pendientes.

## Selector de cultivo compartido

La página de Producción usa el mismo selector de cultivo para la tabla de
observaciones y los modelos. El selector se sitúa antes de la tabla. Los
controles de lote y el registro manual conservan sus funciones.
