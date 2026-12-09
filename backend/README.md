# Backend

`python3 -m backend.app` inicia el servidor local de exploración en
`127.0.0.1:8000`. Usa la biblioteca estándar de Python. El servidor
registra las páginas y rutas HTTP. Las operaciones de Producción viven en
[`subsistemas/produccion/api.py`](../subsistemas/produccion/api.py).

- `/produccion` sirve la página de modelos.
- `/api/produccion` acepta `?cultivo=` y calcula la cosecha logística y la serie de biomasa.
  También acepta `biomasa_inicial_t_ha`, `dia_inicial` y `dia_cosecha`.
- `/api/produccion/cosechas` sirve la comparación de la UPRA.
- `/api/produccion/referencias` consulta Crossref por artículos recientes
  sobre el cultivo indicado por `?cultivo=`. Requiere acceso a Internet.
- `GET /api/produccion/observaciones` devuelve las mediciones guardadas.
- `POST /api/produccion/observaciones` registra una medición en JSON.
- `POST /api/produccion/observaciones/importar` importa un archivo CSV en UTF-8.

Las tres rutas de observaciones comparten la base SQLite descrita en
[Datos de producción](../subsistemas/produccion/datos/README.md).

## Aportes comunitarios

En modo local, las cargas se identifican como `Registro local`. Para exigir
un código al registrar o importar en los tres subsistemas, define la
variable de entorno `CODIGOS_COMUNIDADES` como un objeto JSON que asocia
cada nombre de comunidad con un código alfanumérico único de al menos
12 caracteres. Configúrala como un secreto del servidor, fuera del
repositorio. Usa HTTPS en una instancia compartida. El servidor asigna la
comunidad a partir del código. Las tablas se pueden consultar sin código.

Los aportes nuevos se almacenan en
`subsistemas/produccion/datos/privados/aportes.sqlite3`. Las observaciones
anteriores de Producción se siguen leyendo desde `observaciones.sqlite3`
en el mismo directorio. Ambos archivos quedan fuera de Git. Conserva ese
directorio en almacenamiento persistente al publicar.

- `/consumo` registra fecha, producto, cantidad consumida en kg y fuente.
- `/intercambio-perdidas` registra esos mismos campos y el tipo de
  movimiento, con la cantidad expresada en kg.
- `/produccion` conserva los campos de medición de biomasa y cosecha.

Los registros observados quedan disponibles para consulta. Los modelos
existentes siguen ejecutándose con sus entradas de simulación.
