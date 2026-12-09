# Producción de fríjol seco en grano

El primer modelo calcula la masa cosechada en un territorio y periodo. El área
efectivamente cosechada se expresa en hectáreas y el rendimiento de grano seco
en toneladas por hectárea. El producto de ambas magnitudes da toneladas de
grano seco.

$$
Q_t = A_{\mathrm{cosechada},t}\,Y_t
$$

La fecha de cosecha determina el periodo de asignación. Si hay varios lotes,
se suman sus masas dentro del periodo y se verifica que compartan la base de
humedad y la presentación del producto. Documenta los datos faltantes y la
procedencia. El ejemplo ejecutable usa datos sintéticos.

La salida se identifica como cosecha. Para incorporarla al inventario se debe
definir qué parte ingresa al almacenamiento del sistema. La formulación
dinámica de la fenología queda pendiente de definir con los registros de campo.

## Referencias

- UPRA. *Evaluaciones Agropecuarias Municipales (EVA)*. Fuente de estadísticas
  de área cosechada, producción y rendimiento. [Ficha de la operación estadística en el DANE](https://inventariosen.dane.gov.co/ooee/ooee/19/).

## Crecimiento logístico de biomasa

La biomasa aérea seca del fríjol se aproxima mediante
`dB/dt = rB(1 − B/K)`, con condición inicial `B(0) = B₀`. El código evalúa
la solución analítica para cada día del ciclo. La cosecha de grano seco en
toneladas se estima al multiplicar la biomasa final por el índice de cosecha
y el área cosechada.

La solución analítica se evalúa para cada día en
[`comun/modelos/logistico.py`](../../comun/modelos/logistico.py).
[`modelo_matematico_produccion.py`](modelo_matematico_produccion.py)
llama a esa función y convierte la biomasa final en un flujo de cosecha.

| Parámetro TOML | Interpretación |
| --- | --- |
| `biomasa_inicial_t_ha` | Biomasa aérea seca al inicio del ciclo, en t/ha. |
| `capacidad_t_ha` | Biomasa aérea seca asintótica, en t/ha. |
| `tasa_diaria` | Tasa logística de crecimiento, en días⁻¹. |
| `dias` | Días desde el inicio de la simulación hasta la cosecha. |
| `indice_cosecha` | Fracción de biomasa aérea seca final correspondiente al grano. |

El ejemplo usa parámetros sintéticos. Para un ajuste local se requieren
mediciones de biomasa dentro del ciclo y de biomasa y grano seco a la cosecha.
El [estudio de acumulación de biomasa en fríjol común](https://publicacoes.unifal-mg.edu.br/revistas/index.php/sigmae/article/download/974/656/3890)
compara modelos de crecimiento, incluido el logístico.

En la página, la condición inicial se asigna al día de la primera medición
desde la siembra. Si ese día es distinto de cero, se usa como origen de la
solución y se simulan tantos días como hay entre la medición y la cosecha.
La gráfica muestra el eje temporal en días desde la siembra.

### Escenarios para los demás cultivos del catálogo

La ecuación logística y la relación de cosecha se aplican también a papa,
arveja, maíz, fresa y haba. Cada bloque `logistico_cultivos` del TOML define
los mismos parámetros numéricos que el escenario de fríjol y dos campos
descriptivos, `producto` para el órgano cosechado que identifica el flujo y
`biomasa_modelada` para la biomasa que representa la curva. El área, el
territorio, el periodo y la procedencia sintética se toman del bloque de
ejemplo común.

Para la papa se modela la biomasa seca total con los tubérculos incluidos.
Para los demás se modela la biomasa aérea seca, incluido el grano o el fruto.
La producción se expresa en toneladas de materia seca. En la fresa,
el día final representa la evaluación acumulada de un escenario simplificado con
una sola fecha y un índice fijo. Para representar cosechas sucesivas harían
falta fechas y masas recolectadas en cada pase. Los valores de todos los
escenarios son sintéticos y quedan por ajustar a observaciones locales.

### Tasa constante o variable

Con capacidad fija, el exponente de la solución usa la tasa acumulada
`R(t)`. Si la tasa es constante, `R(t) = r × t`. Si cambia por día,
`R(n)` es la suma de las tasas de los primeros `n` intervalos diarios.

Desde Python, `simular_logistico()` acepta en `tasa_diaria` un número
positivo o una secuencia de tasas no negativas, una por día simulado.
La primera tasa corresponde al intervalo que empieza con la medición
inicial. La página y los escenarios de ejemplo usan tasas constantes.
