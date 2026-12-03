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

Producción incluye un cálculo inicial de cosecha. Intercambio y pérdidas y
Consumo conservan el esqueleto de la plantilla. Motor, backend y frontend
están documentados como componentes previstos.

## Ejecutar el ejemplo

Desde la raíz, con Python 3.11 o superior:

```bash
python -m subsistemas.produccion.modelo
python -m unittest discover -s subsistemas/produccion/tests
```

El ejemplo produce 12,5 toneladas con datos sintéticos. Lee los valores desde
`subsistemas/produccion/parametros.toml`.

## Crear otro subsistema

Copia `plantillas/subsistema/` a una carpeta nueva dentro de `subsistemas/`.
Completa su formulación, sus parámetros y sus pruebas. Devuelve objetos
`Flujo` del módulo común.

## Inicializar Git

Después de extraer el ZIP, abre la carpeta `sistema_hidrico_alimentario` en Codex
o en una terminal y ejecuta `git init -b main`.
