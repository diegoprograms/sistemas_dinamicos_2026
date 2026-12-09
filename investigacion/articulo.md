# Producción agrícola y simulación de biomasa en Facatativá, 2019–2025

*Borrador de trabajo*

## Resumen

Se describe la producción agrícola reportada en Facatativá, Cundinamarca,
a partir de las Evaluaciones Agropecuarias Municipales (EVA) de 2019–2025.
El corte local contiene 78 combinaciones de año, cultivo y presentación.
La fresa y la papa encabezaron los volúmenes reportados en 2025, con
20.000 y 15.155 toneladas en fresco, respectivamente. Se presenta además
una simulación logística de biomasa para seis cultivos. Sus parámetros
son sintéticos y la validación requiere observaciones por lote y ciclo.

## Datos y métodos

El análisis municipal usa el [corte EVA de Facatativá, código DANE 25269](../subsistemas/produccion/datos/eva_facatativa.json).
Se sumó la producción por año, cultivo y estado físico del producto.
Se conservó la categoría «Papa todas las variedades» para evitar sumar de
nuevo la papa criolla. El maíz fresco y el maíz en grano seco se conservaron
como presentaciones distintas. La ausencia de un registro se trató como
dato faltante. Para los cultivos transitorios, el corte de 2019–2021
atribuye la producción a las siembras del periodo. Desde 2022 se asigna a
las cosechas efectivas. [Base agrícola EVA de la UPRA](https://www.datos.gov.co/d/uejq-wxrr)

En el modelo logístico, la biomasa seca por hectárea (B) evoluciona según
`dB/dt = rB(1 − B/K)`. Al final del ciclo, la biomasa simulada se multiplica
por el índice de cosecha y por el área para calcular la masa seca del
producto. La función admite tasas que varían por intervalo. Los escenarios de este
artículo usan una tasa constante por cultivo. Se evaluaron los escenarios de ejemplo de la aplicación, todos
para un área de 5 ha. La solución analítica se evalúa en una
[función común](../comun/modelos/logistico.py) y la conversión a cosecha
se realiza en el [modelo de Producción](../subsistemas/produccion/modelo_matematico_produccion.py).
[Modelo y parámetros](../subsistemas/produccion/marco_teorico.md)

## Resultados

La fresa y la papa fueron los dos cultivos con mayor producción reportada
en cada uno de los siete años del corte. En 2025 le siguieron la lechuga
(1.973 t) y la zanahoria (1.535 t), ambas en fresco. Entre 2024 y 2025,
la producción reportada aumentó 3,6 % en fresa y 16,7 % en papa.

![Producción en fresco de fresa y papa en Facatativá entre 2019 y 2025, en miles de toneladas](eva_fresa_papa.svg)

| Año | Fresa en fresco (t) | Papa en fresco (t) |
| ---: | ---: | ---: |
| 2019 | 8.060 | 12.311,6 |
| 2020 | 15.028 | 14.124 |
| 2021 | 1.923,3 | 17.760 |
| 2022 | 28.416 | 14.814 |
| 2023 | 26.880 | 14.840 |
| 2024 | 19.300 | 12.990 |
| 2025 | 20.000 | 15.155 |

En las simulaciones, la papa alcanzó 37,48 t y el maíz 32,78 t de producto
en materia seca. Cada valor depende de la duración del ciclo, la curva de
biomasa y el índice de cosecha fijados para ese escenario.

| Cultivo | Día de cosecha | Biomasa final seca (t/ha) | Cosecha seca simulada en 5 ha (t) |
| --- | ---: | ---: | ---: |
| Fríjol | 100 | 5,76 | 12,10 |
| Papa | 130 | 11,53 | 37,48 |
| Arveja | 105 | 4,78 | 9,09 |
| Maíz | 155 | 14,57 | 32,78 |
| Fresa | 120 | 3,87 | 6,76 |
| Haba | 135 | 6,69 | 12,05 |

## Discusión

La fresa tuvo una variación interanual marcada. El corte muestra un aumento
de 1.923,3 t en 2021 a 28.416 t en 2022. El origen de esa diferencia queda
por establecer. La serie agregada por sí sola no permite separar cambios en
área, rendimiento o registro. La comparación de papa también requiere
considerar el cambio de referencia temporal de la EVA en 2022.

Las cifras EVA de fresa y papa son toneladas municipales en fresco. Las
proyecciones son toneladas de materia seca de un lote de 5 ha. Para evaluar
el modelo se necesitan mediciones repetidas de biomasa por cultivo y lote,
el área cosechada y la masa del producto a una humedad conocida. Las cargas
comunitarias permitirían reunir estas observaciones. Este análisis emplea el
corte público EVA y escenarios sintéticos.

## Conclusiones

La serie municipal identifica a la fresa y la papa como los cultivos de
mayor volumen reportado en el corte. La simulación logística permite
explorar el efecto de las condiciones de crecimiento y del índice de
cosecha. Su utilidad predictiva queda por comprobar con observaciones de
campo y cultivos comparables en la misma escala y base de humedad.
