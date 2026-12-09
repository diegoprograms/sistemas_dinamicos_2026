# Datos

Documenta aquí el origen, las unidades y el periodo de los datos. Usa `datos/privados/` para registros que queden fuera de Git.

## Observaciones de campo

La página de producción guarda las mediciones manuales y las importadas
desde CSV en `privados/observaciones.sqlite3`. El archivo se conserva al
reiniciar el servidor local y queda fuera de Git. La tabla muestra los registros
de esa misma base a quienes acceden a la misma instancia de la app.

El CSV usa UTF-8 y admite coma o punto y coma como separador de columnas.
Descarga la plantilla desde la página. Los campos son:

| Campo | Unidad o contenido |
| --- | --- |
| `cultivo` | Código del catálogo, por ejemplo `frijol` o `papa`. |
| `fecha` | Fecha de medición en formato AAAA-MM-DD. |
| `lote` | Identificador del lote o réplica. |
| `tipo` | `biomasa` para la materia seca de la planta medida, según el compartimento del cultivo, o `cosecha` para la materia seca del producto cosechado. |
| `dia_desde_siembra` | Días enteros desde la siembra. |
| `area_m2` | Área muestreada en metros cuadrados. |
| `masa_seca_g` | Masa seca pesada en gramos. |
| `fuente` | Procedencia o método de medición. |

La tabla convierte la masa a t/ha con `0.01 × masa_seca_g / area_m2`.
Si alguna fila es inválida, se rechaza el archivo completo. Una fila idéntica
ya registrada se omite. Usa identificadores distintos para réplicas separadas.

## Comparación municipal de cosechas

`eva_facatativa.json` contiene la producción anual reportada en toneladas de
2019 a 2025. Se generó con los 138 registros del municipio DANE 25269 de la
[base agrícola EVA de la UPRA](https://www.datos.gov.co/d/uejq-wxrr).
La consulta de origen es
[`c_digo_dane_municipio=25269`](https://www.datos.gov.co/resource/uejq-wxrr.json?c_digo_dane_municipio=25269).

Se suma el campo `producci_n` por año, cultivo y estado físico del producto.
Se conserva `Papa todas las variedades` y se omite `Papa criolla` para evitar
sumar la categoría específica al total. El maíz fresco y el maíz en grano
seco se muestran por separado. Un cultivo sin fila para el año seleccionado
queda fuera de la gráfica.

Para los cultivos transitorios, la EVA atribuye los datos de 2019–2021 a las
siembras del periodo y desde 2022 a las cosechas efectivas del periodo.

Los aportes comunitarios nuevos se guardan en `privados/aportes.sqlite3`.
La tabla combina esos aportes con la base anterior de observaciones.
