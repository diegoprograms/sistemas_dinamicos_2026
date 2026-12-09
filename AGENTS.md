# Instrucciones del repositorio

Usa `plantillas/subsistema/` al crear un subsistema. Sigue su `AGENTS.md` local. Reutiliza `comun/flujos.py` para las salidas. Mantén los ejemplos sintéticos identificados y actualiza la documentación cuando cambie una ecuación o el estado de un componente.

Cuando cambien funcionalidades, datos, parámetros o ecuaciones, revisa
`investigacion/AGENTS.md` y actualiza el registro de desarrollo y las
secciones del artículo que resulten afectadas.

Para aplicar una ecuación compartida, usa
`subsistemas/<subsistema>/modelo_matematico_<subsistema>.py`. La ecuación
genérica vive en `comun/modelos/`. Indica el archivo de origen con un
comentario junto a la llamada.
