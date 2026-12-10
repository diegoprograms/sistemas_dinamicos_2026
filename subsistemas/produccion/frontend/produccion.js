const numero = new Intl.NumberFormat("es-CO", { maximumFractionDigits: 2 });
const estadoModelos = document.querySelector("#estado-modelos");
const estadoReferencias = document.querySelector("#estado-referencias");
const resultados = document.querySelector("#resultados");
const actualizar = document.querySelector("#actualizar");
const selector = document.querySelector("#cultivo");
const ficha = document.querySelector("#ficha-cultivo");
let busqueda;
const lienzo = document.querySelector("#grafica");

async function solicitar(ruta, signal) {
  const respuesta = await fetch(ruta, { cache: "no-store", signal });
  const datos = await respuesta.json();
  if (!respuesta.ok) throw new Error(datos.error || "La solicitud falló.");
  return datos;
}

const catalogo = solicitar("/cultivos.json");

const formulario = document.querySelector("#condiciones");
const campos = document.querySelector("#campos-condiciones");
const estadoProyeccion = document.querySelector("#estado-proyeccion");
const guardadas = new Map();
const guardarCurva = document.querySelector("#guardar-curva");
const leyendaCurvas = document.querySelector("#leyenda-curvas");
const estadoComparacion = document.querySelector("#estado-comparacion");
const coloresCurvas = ["#22614d", "#915017", "#314a99", "#9d3270", "#08718a", "#7b431d"];
const trazosCurvas = [[], [8, 4], [3, 4], [10, 4, 2, 4], [14, 5], [2, 3]];
let proyeccion;
let temporizador;
let version = 0;
function claveLote({ comunidad, lote }) {
  return JSON.stringify([comunidad ?? null, lote]);
}

function lotesObservados(filas) {
  const lotes = new Map();
  for (const fila of filas) {
    const etiqueta = fila.lote + " · " + (fila.comunidad || "Registro anterior");
    lotes.set(claveLote(fila), etiqueta);
  }
  return [...lotes].sort(([, a], [, b]) => a.localeCompare(b, "es", { numeric: true }));
}

function mostrarOpcionesLote(control, lotes, primeraOpcion) {
  const anterior = control.value;
  const opciones = document.createDocumentFragment();
  if (primeraOpcion) opciones.append(new Option(primeraOpcion, ""));
  for (const [clave, etiqueta] of lotes) opciones.append(new Option(etiqueta, clave));
  control.replaceChildren(opciones);
  if (lotes.some(([clave]) => clave === anterior)) control.value = anterior;
}

const loteGrafica = document.querySelector("#lote-grafica");
const medicionInicial = document.querySelector("#medicion-inicial");
const estadoPuntos = document.querySelector("#estado-puntos");
let mediciones = [];
let puntosVisibles = [];
let condicionInicialEjemplo;

function actualizarMediciones(filas) {
  mediciones = filas.filter(({ tipo }) => tipo === "biomasa").map((fila) => ({
    ...fila,
    biomasa_t_ha: fila.masa_seca_g / fila.area_m2 * 0.01,
  }));
  refrescarPuntos();
}

function refrescarPuntos() {
  const seleccion = medicionInicial.value ? puntosVisibles[Number(medicionInicial.value)] : undefined;
  const medicionesCultivo = mediciones.filter(({ cultivo }) => cultivo === proyeccion?.cultivo);
  const lotes = lotesObservados(medicionesCultivo);
  mostrarOpcionesLote(loteGrafica, lotes, lotes.length ? "" : "Sin lotes con biomasa");
  loteGrafica.disabled = !lotes.length;
  puntosVisibles = medicionesCultivo.filter((fila) => claveLote(fila) === loteGrafica.value);
  const opciones = document.createDocumentFragment();
  opciones.append(new Option("Elegir una medición de biomasa", ""));
  puntosVisibles.forEach((punto, i) => {
    opciones.append(new Option(
      punto.fecha + " · " + punto.lote + " · Día " + punto.dia_desde_siembra +
      " · " + numero.format(punto.biomasa_t_ha) + " t/ha",
      String(i),
    ));
  });
  medicionInicial.replaceChildren(opciones);
  const indice = seleccion ? puntosVisibles.findIndex(
    (punto) => JSON.stringify(punto) === JSON.stringify(seleccion),
  ) : -1;
  medicionInicial.value = indice < 0 ? "" : String(indice);
  medicionInicial.disabled = !puntosVisibles.length;
  estadoPuntos.textContent = puntosVisibles.length
    ? "● " + puntosVisibles.length + " mediciones de biomasa del lote seleccionado."
    : "Cuando registres biomasa para el cultivo activo, las podrás elegir su lote aquí.";
  actualizarComparacion();
}

loteGrafica.addEventListener("change", () => {
  const usabaMedicion = medicionInicial.value !== "";
  refrescarPuntos();
  if (usabaMedicion && condicionInicialEjemplo) {
    formulario.elements.biomasa_inicial_t_ha.value = condicionInicialEjemplo.biomasa;
    formulario.elements.dia_inicial.value = condicionInicialEjemplo.dia;
    programarProyeccion();
  }
});

medicionInicial.addEventListener("change", () => {
  if (!medicionInicial.value) return;
  const punto = puntosVisibles[Number(medicionInicial.value)];
  formulario.elements.biomasa_inicial_t_ha.value = punto.biomasa_t_ha;
  formulario.elements.dia_inicial.value = punto.dia_desde_siembra;
  programarProyeccion();
});


function seriesVisibles() {
  const series = new Map(guardadas);
  if (proyeccion) series.set(proyeccion.cultivo, proyeccion);
  return [...series.values()];
}

function dibujar(series) {
  const ancho = lienzo.clientWidth;
  const alto = lienzo.clientHeight;
  const escala = window.devicePixelRatio || 1;
  lienzo.width = ancho * escala;
  lienzo.height = alto * escala;
  const ctx = lienzo.getContext("2d");
  if (!series.length) return;
  ctx.scale(escala, escala);
  const izquierda = 45;
  const base = alto - 44;
  const superior = 16;
  const derecha = ancho - 20;
  let inicio = Math.min(...series.map(({ datos }) => datos.dia_inicial));
  let fin = Math.max(...series.map(({ datos }) => datos.dia_cosecha));
  let maximo = Math.max(...series.map(({ datos }) => datos.biomasa.at(-1)));
  for (const punto of puntosVisibles) {
    inicio = Math.min(inicio, punto.dia_desde_siembra);
    fin = Math.max(fin, punto.dia_desde_siembra);
    maximo = Math.max(maximo, punto.biomasa_t_ha);
  }
  const x = (dia) => izquierda + (dia - inicio) / (fin - inicio) * (derecha - izquierda);
  const y = (valor) => base - valor / maximo * (base - superior);

  ctx.font = "13px system-ui";
  ctx.fillStyle = "#355346";
  ctx.strokeStyle = "#d7e3da";
  for (let i = 0; i <= 4; i += 1) {
    const valor = maximo * i / 4;
    ctx.fillText(numero.format(valor), 2, y(valor) + 4);
    ctx.beginPath();
    ctx.moveTo(izquierda, y(valor));
    ctx.lineTo(derecha, y(valor));
    ctx.stroke();
  }
  ctx.textAlign = "center";
  const divisiones = Math.min(4, fin - inicio);
  for (let i = 0; i <= divisiones; i += 1) {
    const dia = Math.round(inicio + (fin - inicio) * i / divisiones);
    ctx.fillText(String(dia), x(dia), base + 18);
  }
  ctx.fillText("Días desde la siembra", (izquierda + derecha) / 2, alto - 5);
  for (const { datos, estilo } of series) {
    ctx.beginPath();
    ctx.moveTo(x(datos.dia_inicial), y(datos.biomasa[0]));
    datos.biomasa.slice(1).forEach((valor, i) => ctx.lineTo(x(datos.dia_inicial + i + 1), y(valor)));
    ctx.lineWidth = 3;
    ctx.strokeStyle = coloresCurvas[estilo];
    ctx.setLineDash(trazosCurvas[estilo]);
    ctx.stroke();
  }
  ctx.fillStyle = "#9b4019";
  ctx.strokeStyle = "#fff";
  ctx.lineWidth = 1.5;
  ctx.setLineDash([]);
  for (const punto of puntosVisibles) {
    ctx.beginPath();
    ctx.arc(x(punto.dia_desde_siembra), y(punto.biomasa_t_ha), 5, 0, 2 * Math.PI);
    ctx.fill();
    ctx.stroke();
  }
}

function actualizarComparacion() {
  const series = seriesVisibles();
  dibujar(series);
  leyendaCurvas.replaceChildren(...series.map(({ cultivo, nombre, datos, estilo }) => {
    const fila = document.createElement("li");
    const etiqueta = document.createElement("strong");
    etiqueta.style.color = coloresCurvas[estilo];
    etiqueta.textContent = nombre;
    const resumen = document.createElement("span");
    resumen.textContent =
      " · Días " + datos.dia_inicial + "–" + datos.dia_cosecha +
      " · " + numero.format(datos.biomasa[0]) + " a " + numero.format(datos.biomasa.at(-1)) +
      " t/ha · " + numero.format(datos.logistico.toneladas) + " t de cosecha en " +
      numero.format(datos.area_cosechada_ha) + " ha";
    fila.append(etiqueta, resumen);
    if (guardadas.has(cultivo)) {
      const quitar = document.createElement("button");
      quitar.type = "button";
      quitar.textContent = "Quitar guardado";
      quitar.setAttribute("aria-label", "Quitar curva guardada de " + nombre);
      quitar.addEventListener("click", () => {
        guardadas.delete(cultivo);
        actualizarComparacion();
        estadoComparacion.textContent = "Curva guardada eliminada: " + nombre + ".";
        if (!guardarCurva.disabled) guardarCurva.focus();
      });
      fila.append(quitar);
    }
    return fila;
  }));
  guardarCurva.textContent = guardadas.has(proyeccion?.cultivo)
    ? "Actualizar curva guardada" : "Guardar curva para comparar";
}

guardarCurva.addEventListener("click", () => {
  if (!proyeccion || guardarCurva.disabled) return;
  guardadas.set(proyeccion.cultivo, proyeccion);
  actualizarComparacion();
  estadoComparacion.textContent = "Curva guardada: " + proyeccion.nombre + ".";
});

function mostrarProyeccion(datos) {
  const opcion = selector.selectedOptions[0];
  proyeccion = {
    cultivo: opcion?.value || "frijol",
    nombre: opcion?.textContent || "Fríjol seco en grano",
    estilo: Math.max(0, selector.selectedIndex) % coloresCurvas.length,
    datos,
  };
  guardarCurva.disabled = false;
  if (datos.referencia) {
    document.querySelector("#referencia").textContent = numero.format(datos.referencia.toneladas) + " t";
  }
  document.querySelector("#logistico").textContent = numero.format(datos.logistico.toneladas) + " t de materia seca";
  document.querySelector("#biomasa-modelada").textContent = datos.biomasa_modelada + " (t/ha).";
  const tasa = new Intl.NumberFormat("es-CO", { maximumFractionDigits: 3 });
  document.querySelector("#parametros-proyeccion").textContent =
    "Área: " + numero.format(datos.area_cosechada_ha) + " ha · Capacidad: " +
    numero.format(datos.capacidad_t_ha) + " t/ha · Tasa: " + tasa.format(datos.tasa_diaria) +
    " por día · Índice de cosecha: " + numero.format(100 * datos.indice_cosecha) + " %.";
  document.querySelector("#resumen-curva").textContent =
    "Día " + datos.dia_inicial + ": " + numero.format(datos.biomasa[0]) +
    " t/ha de biomasa. Día " + datos.dia_cosecha + ": " +
    numero.format(datos.biomasa.at(-1)) + " t/ha de biomasa y " +
    numero.format(datos.logistico.toneladas) + " t proyectadas de " + datos.logistico.producto.toLocaleLowerCase("es-CO") + ".";
  refrescarPuntos();
}

async function cargarModelos(cultivo = "frijol") {
  clearTimeout(temporizador);
  const actual = ++version;
  campos.disabled = true;
  estadoProyeccion.textContent = "";
  estadoModelos.textContent = "Cargando estimaciones…";
  proyeccion = undefined;
  guardarCurva.disabled = true;
  estadoComparacion.textContent = "";
  refrescarPuntos();
  for (const id of ["logistico", "biomasa-modelada", "parametros-proyeccion", "resumen-curva"]) {
    document.getElementById(id).textContent = "";
  }
  for (const id of ["tarjeta-referencia", "estudio-frijol"]) {
    document.getElementById(id).hidden = cultivo !== "frijol";
  }
  try {
    const datos = await solicitar("/api/produccion?cultivo=" + encodeURIComponent(cultivo));
    if (actual !== version) return;
    const entradas = formulario.elements;
    entradas.area_cosechada_ha.value = datos.area_cosechada_ha;
    condicionInicialEjemplo = { biomasa: datos.biomasa[0], dia: datos.dia_inicial };
    entradas.biomasa_inicial_t_ha.value = datos.biomasa[0];
    entradas.biomasa_inicial_t_ha.max = datos.capacidad_t_ha;
    entradas.dia_inicial.value = datos.dia_inicial;
    entradas.dia_cosecha.value = datos.dia_cosecha;
    mostrarProyeccion(datos);
    campos.disabled = false;
    estadoModelos.textContent = "";
  } catch {
    if (actual === version) estadoModelos.textContent = "No se pudo cargar la simulación.";
  }
}

function programarProyeccion() {
  clearTimeout(temporizador);
  guardarCurva.disabled = true;
  const actual = ++version;
  const entradas = formulario.elements;
  if (!formulario.checkValidity() || entradas.biomasa_inicial_t_ha.valueAsNumber <= 0) {
    estadoProyeccion.textContent =
      "La biomasa inicial debe ser mayor que cero y puede llegar hasta la capacidad del escenario. Revisa los campos. Se muestra la última proyección válida.";
    return;
  }
  if (entradas.dia_cosecha.valueAsNumber <= entradas.dia_inicial.valueAsNumber) {
    estadoProyeccion.textContent =
      "La cosecha debe ser posterior a la primera medición. Se muestra la última proyección válida.";
    return;
  }

  estadoProyeccion.textContent = "Actualizando proyección…";
  temporizador = setTimeout(async () => {
    try {
      const consulta = new URLSearchParams(new FormData(formulario));
      consulta.set("cultivo", selector.value || "frijol");
      const datos = await solicitar("/api/produccion?" + consulta);
      if (actual !== version) return;
      mostrarProyeccion(datos);
      estadoProyeccion.textContent = "";
    } catch (error) {
      if (actual === version) {
        estadoProyeccion.textContent = error.message + " Se muestra la última proyección válida.";
      }
    }
  }, 300);
}

formulario.addEventListener("input", (evento) => {
  if (["biomasa_inicial_t_ha", "dia_inicial"].includes(evento.target.name)) {
    medicionInicial.value = "";
  }
  programarProyeccion();
});
formulario.addEventListener("submit", (evento) => evento.preventDefault());
new ResizeObserver(() => {
  if (lienzo.clientWidth) dibujar(seriesVisibles());
}).observe(lienzo);

async function cargarReferencias() {
  busqueda?.abort();
  const peticion = new AbortController();
  busqueda = peticion;
  resultados.replaceChildren();
  actualizar.disabled = true;
  estadoReferencias.textContent = "Consultando Crossref…";
  try {
    const cultivo = encodeURIComponent(selector.value || "frijol");
    const datos = await solicitar("/api/produccion/referencias?cultivo=" + cultivo, peticion.signal);
    if (busqueda !== peticion) return;
    const elementos = datos.resultados.map((articulo) => {
      const item = document.createElement("li");
      const enlace = document.createElement("a");
      enlace.href = articulo.url;
      enlace.textContent = articulo.titulo;
      item.append(enlace);
      if (articulo.anio) item.append(" (" + articulo.anio + ")");
      return item;
    });
    resultados.replaceChildren(...elementos);
    estadoReferencias.textContent = elementos.length
      ? "Última consulta: " + new Date(datos.consultado).toLocaleString("es-CO")
      : "Crossref no devolvió publicaciones para esta consulta.";
  } catch {
    if (busqueda !== peticion) return;
    estadoReferencias.textContent =
      "No se pudo consultar Crossref. Las referencias de cada modelo siguen disponibles.";
  } finally {
    if (busqueda === peticion) actualizar.disabled = false;
  }
}

async function cargarCatalogo() {
  try {
    const cultivos = await catalogo;
    selector.replaceChildren(...cultivos.map(({ id, nombre }) => new Option(nombre, id)));
    selector.disabled = false;

    function mostrarCultivo() {
      const cultivo = cultivos.find(({ id }) => id === selector.value);
      ficha.textContent = "Producto cosechado: " + cultivo.producto + ". ";
      if (cultivo.url) {
        const fuente = document.createElement("a");
        fuente.href = cultivo.url;
        fuente.textContent = cultivo.fuente;
        ficha.append(fuente);
      } else {
        ficha.append(cultivo.fuente + ".");
      }
      cargarModelos(cultivo.id);
      cargarReferencias();
    }

    selector.addEventListener("change", mostrarCultivo);
    mostrarCultivo();
  } catch {
    ficha.textContent = "No se pudo cargar el catálogo de cultivos.";
    cargarModelos();
    cargarReferencias();
  }
}

actualizar.addEventListener("click", cargarReferencias);
cargarCatalogo();
