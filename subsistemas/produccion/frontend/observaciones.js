(() => {
  const registro = document.querySelector("#registro-observacion");
  const importar = document.querySelector("#importar-observaciones");
  const filtro = document.querySelector("#filtro-observaciones");
  const filtroLote = document.querySelector("#filtro-lote-observaciones");
  const estado = document.querySelector("#estado-observaciones");
  const estadoTabla = document.querySelector("#estado-tabla-observaciones");
  const cuerpo = document.querySelector("#filas-observaciones");
  const ruta = "/api/produccion/observaciones";
  const numero = new Intl.NumberFormat("es-CO", { maximumSignificantDigits: 6 });
  const nombres = new Map();
  let observaciones = [];
  let versionTabla = 0;

  const columnas = "cultivo,fecha,lote,tipo,dia_desde_siembra,area_m2,masa_seca_g,fuente";
  document.querySelector("#plantilla-observaciones").href =
    "data:text/csv;charset=utf-8," + encodeURIComponent(columnas + "\r\n");

  function mostrarTabla() {
    const porCultivo = observaciones.filter((fila) => !filtro.value || fila.cultivo === filtro.value);
    const lotes = lotesObservados(porCultivo);
    mostrarOpcionesLote(filtroLote, lotes, "Todos los lotes");
    const orden = new Map(lotes.map(([clave], i) => [clave, i]));
    const visibles = porCultivo.filter((fila) => !filtroLote.value || claveLote(fila) === filtroLote.value)
      .sort((a, b) => orden.get(claveLote(a)) - orden.get(claveLote(b)) || b.fecha.localeCompare(a.fecha));
    const fragmento = document.createDocumentFragment();
    for (const fila of visibles) {
      const tr = document.createElement("tr");
      const valores = [
        fila.fecha, nombres.get(fila.cultivo) || fila.cultivo, fila.lote,
        fila.tipo === "biomasa" ? "Biomasa" : "Cosecha", fila.dia_desde_siembra,
        numero.format(fila.area_m2), numero.format(fila.masa_seca_g),
        numero.format(fila.masa_seca_g / fila.area_m2 * 0.01), fila.fuente, fila.comunidad || "Registro anterior",
      ];
      for (const valor of valores) {
        tr.insertCell().textContent = valor;
      }
      fragmento.append(tr);
    }
    cuerpo.replaceChildren(fragmento);
    estadoTabla.textContent = visibles.length
      ? "Observaciones visibles: " + visibles.length
      : "Todavía no hay observaciones para esta selección.";
  }

  async function actualizarTabla() {
    const actual = ++versionTabla;
    estadoTabla.textContent = "Consultando observaciones…";
    try {
      const datos = await solicitar(ruta);
      if (actual !== versionTabla) return;
      observaciones = datos.observaciones;
      mostrarTabla();
      actualizarMediciones(observaciones);
    } catch {
      if (actual === versionTabla) estadoTabla.textContent = "No se pudo actualizar la tabla.";
    }
  }

  async function enviar(formulario, destino, tipo, preparar) {
    const boton = formulario.querySelector("button");
    boton.disabled = true;
    estado.textContent = "Guardando observaciones…";
    try {
      const respuesta = await fetch(destino, {
        method: "POST",
        headers: {
          "Content-Type": tipo,
          "X-Codigo-Comunidad": document.querySelector("#codigo-comunidad").value.trim(),
        },
        body: await preparar(new FormData(formulario)),
      });
      const datos = await respuesta.json();
      if (!respuesta.ok) throw new Error(datos.error);
      estado.textContent = "Guardadas: " + datos.agregadas + ". Coincidencias ya registradas: " + datos.duplicadas + ".";
      if (formulario === importar) formulario.reset();
      await actualizarTabla();
    } catch (error) {
      estado.textContent = error.message || "No se pudieron guardar las observaciones.";
    } finally {
      boton.disabled = false;
    }
  }

  registro.addEventListener("submit", (evento) => {
    evento.preventDefault();
    enviar(registro, ruta, "application/json", (datos) => JSON.stringify(Object.fromEntries(datos)));
  });
  importar.addEventListener("submit", (evento) => {
    evento.preventDefault();
    enviar(importar, ruta + "/importar", "text/csv; charset=utf-8", (datos) => {
      const archivo = datos.get("archivo");
      if (archivo.size > 1024 * 1024) throw new Error("El CSV debe pesar como máximo 1 MB.");
      return archivo.arrayBuffer();
    });
  });
  filtro.addEventListener("change", mostrarTabla);
  filtroLote.addEventListener("change", mostrarTabla);
  document.querySelector("#recargar-observaciones").addEventListener("click", actualizarTabla);

  solicitar("/cultivos.json").then((cultivos) => {
    for (const { id, nombre } of cultivos) {
      nombres.set(id, nombre);
      registro.elements.cultivo.add(new Option(nombre, id));
      filtro.add(new Option(nombre, id));
    }
  }).catch(() => {
    estado.textContent = "No se pudo cargar el catálogo para el registro manual.";
  }).finally(actualizarTabla);
})();
