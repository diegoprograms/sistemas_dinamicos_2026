# Sistema hídrico-alimentario de Facatativá

Base para modelar la producción y disponibilidad de fríjol seco en grano.

## Arquitectura

```mermaid
flowchart TD
    T["Plantilla general"] -->|"Copiar"| P["Producción"]
    T -->|"Copiar"| I["Intercambio y pérdidas"]
    T -->|"Copiar"| C["Consumo"]
    P --> F["Formato común de flujos"]
    I --> F
    C --> F
    F --> M["Motor de inventario"]
    M --> B["Backend"]
    B --> U["Frontend"]
```

La plantilla vive en `plantillas/subsistema/`. Cada copia trae instrucciones
para su agente, marco teórico, parámetros, carpeta de datos, módulo y carpeta
de pruebas. El contrato de salida se comparte desde `comun/flujos.py` e incluye
producto, territorio, periodo, tipo de flujo, toneladas, fuente y método.
Todos los subsistemas que se integren deben utilizar la misma resolución
temporal en una corrida del motor.

Producción incluye modelos de cosecha por área y rendimiento y por
crecimiento logístico de biomasa. El frontend y el backend
permiten explorar estos modelos. Intercambio y pérdidas y Consumo conservan el
esqueleto de la plantilla. El motor de inventario sigue previsto.

El servidor general está en `backend/app.py` y la navegación y los estilos
comunes están en `frontend/`. Producción reúne su API en
`subsistemas/produccion/api.py`, su pantalla en
`subsistemas/produccion/frontend/` y sus datos en
`subsistemas/produccion/datos/`. La ecuación logística compartida vive en
`comun/modelos/logistico.py` y Producción la llama desde
`subsistemas/produccion/modelo_matematico_produccion.py`.

## Abrir la app local

Desde la raíz del repositorio, ejecuta `python3 -m backend.app` y abre la
[página de producción](http://127.0.0.1:8000/produccion). Cargar la página
consulta Crossref para mostrar publicaciones recientes junto a las
referencias base de cada modelo.

## Datos para el futuro subsistema hídrico

Para incorporar el efecto del agua en la producción, se deben adjuntar los
datos de evapotranspiración real y de evapotranspiración del cultivo sin
limitación de agua, en milímetros y para el mismo periodo, con el cultivo,
el lote y la fuente. El subsistema hídrico queda pendiente de implementación.

## Ejecutar el ejemplo

Desde la raíz, con Python 3.11 o superior:

```bash
python -m subsistemas.produccion.modelo
python -m unittest discover -s subsistemas/produccion/tests
```

El ejemplo usa datos sintéticos de `subsistemas/produccion/parametros.toml`
y estima 12,5 toneladas con el cálculo de área por rendimiento.
Las ecuaciones y fuentes están en el [marco teórico](subsistemas/produccion/marco_teorico.md).

## Crear otro subsistema

Copia `plantillas/subsistema/` a una carpeta nueva dentro de `subsistemas/`.
Completa su formulación, sus parámetros y sus pruebas. Devuelve objetos
`Flujo` del módulo común.

## Inicializar Git

Después de extraer el ZIP, abre la carpeta `sistema_hidrico_alimentario` en Codex
o en una terminal y ejecuta `git init -b main`.

## Aportes comunitarios

Producción, Consumo e Intercambio y pérdidas tienen registro manual,
importación CSV y una tabla de consulta. Cada página ofrece su plantilla.
Los registros incluyen la fuente, las unidades y la fecha de medición o
movimiento. [Configuración de códigos y almacenamiento](backend/README.md#aportes-comunitarios).

## Documentación e investigación

La carpeta [investigacion/](investigacion/) reúne las
[instrucciones del agente](investigacion/AGENTS.md), el
[registro del desarrollo](investigacion/desarrollo.md) y el
[borrador del artículo](investigacion/articulo.md).
