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

## Despliegue automático en PythonAnywhere

El flujo `.github/workflows/pythonanywhere.yml` ejecuta las pruebas de
Producción, sube un ZIP del código de `main` y recarga la app mediante la API
de PythonAnywhere. También se puede ejecutar desde **Actions**.

1. Genera un token en **Account → API Token** de PythonAnywhere. Guárdalo
   directamente en GitHub, en **Settings → Secrets and variables → Actions**,
   como secreto `PYTHONANYWHERE_API_TOKEN`.
2. Sube el flujo a `main` y espera a que termine correctamente la primera
   ejecución de **Desplegar en PythonAnywhere**.
3. En el archivo WSGI de PythonAnywhere conserva las asignaciones de
   `APP_USUARIO` y `APP_CLAVE`. Elimina la línea que agrega
   `~/facatativa` a `sys.path` y sustituye el import final de la app por:

   ```python
   sys.path.insert(0, str(Path.home()))
   from facatativa_inicio import cargar

   application = cargar()
   ```

4. Pulsa **Reload** y comprueba que siguen visibles tus observaciones.

Conserva `~/facatativa/subsistemas/produccion/datos/privados/`. Las versiones
publicadas usan ese directorio para abrir las mismas bases SQLite.
La configuración WSGI y las credenciales se mantienen en PythonAnywhere.
La renovación del plan gratuito se sigue haciendo desde su panel.
