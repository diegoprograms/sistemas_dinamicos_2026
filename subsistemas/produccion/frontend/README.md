# Frontend

La página de producción muestra proyecciones de cosecha y permite comparar
las curvas diarias de biomasa del modelo logístico. Desde la raíz del repositorio, inicia
`python3 -m backend.app` con Python 3.11 o superior y abre
[Producción](http://127.0.0.1:8000/produccion).

La página consulta Crossref cada vez que se abre o se recarga. El botón
**Buscar de nuevo** repite la consulta. Las referencias base y las simulaciones
siguen disponibles si falla la búsqueda. Los artículos recuperados sirven como
candidatos para revisión antes de incorporar cambios en las ecuaciones.

El selector usa un catálogo inicial con respaldo documental para papa, arveja,
maíz, fresa y haba. El fríjol se incluye como cultivo de referencia del proyecto.
La búsqueda bibliográfica se actualiza al cambiar el cultivo. Cada cultivo tiene un escenario logístico sintético. El fríjol también
muestra una estimación adicional por área y rendimiento. El catálogo registra presencia documentada
y no implica que siga habiendo producción en la actualidad.

En la curva logística del fríjol, puedes editar la biomasa inicial y los días
de primera medición y de cosecha, contados desde la siembra. La gráfica y la
estimación de cosecha se recalculan al editar los valores. Cada cambio se
aplica a la vista actual y los valores de partida se leen de nuevo al recargar.

El área cosechada se puede editar junto a la condición inicial. Cambiarla
ajusta las toneladas proyectadas mientras la curva de biomasa por hectárea
conserva sus valores.

La sección **Datos observados** admite registro manual e importación de CSV.
La tabla consulta los registros de todos los cultivos de la misma instancia
y permite filtrarlos por cultivo. Las proyecciones siguen usando los
parámetros elegidos en el formulario del modelo.

Para comparar curvas logísticas, ajusta un cultivo y pulsa **Guardar curva
para comparar**. Al cambiar el cultivo, la gráfica conserva la curva guardada
en el mismo eje de días desde la siembra y biomasa seca por hectárea. Se puede
guardar una proyección por cultivo durante la sesión. Si vuelves a un cultivo
guardado, se muestra su proyección activa mientras lo editas. Pulsa
**Actualizar curva guardada** para sustituir la versión que se conserva al
cambiar de cultivo.

**Datos observados** aparece antes del modelo. La gráfica superpone las
mediciones de biomasa del cultivo activo como puntos de materia seca en
t/ha. El selector **Usar una medición como condición inicial** copia su
biomasa y su día desde la siembra al formulario. Las observaciones de
cosecha permanecen en la tabla. La visualización conserva los parámetros
de crecimiento del escenario seleccionado.

La tabla agrupa las observaciones por lote y comunidad. Dentro de cada lote
muestra primero las fechas más recientes. El filtro permite ver un lote o
todos. La gráfica usa un solo lote de observaciones por vez y el selector
de condición inicial ofrece mediciones de ese lote. Usa un identificador de
lote distinto por ciclo si vuelves a sembrar en la misma parcela.
