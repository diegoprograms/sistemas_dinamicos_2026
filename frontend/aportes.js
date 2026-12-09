(() => {
  const consumo = location.pathname === "/consumo";
  const titulo = consumo ? "Consumo" : "Intercambio y pérdidas";
  document.querySelector("#titulo-aportes").textContent = titulo;
  document.title = titulo + " · Aportes comunitarios";
  const ruta = "/api" + location.pathname + "/aportes";
  const manual = document.querySelector("#aporte-manual");
  const importar = document.querySelector("#aporte-csv");
  if (consumo) {
    document.querySelector("#campo-tipo").remove();
    document.querySelector("#tipos-csv").remove();
  }
  const columnas = [...new FormData(manual).keys()];
  const titulos = {
    fecha: "Fecha", producto: "Producto", tipo: "Tipo", cantidad_kg: "Cantidad (kg)",
    fuente: "Fuente", comunidad: "Comunidad",
  };
  const tipos = { entrada_externa: "Entrada externa", salida: "Salida", perdida: "Pérdida" };
  const estado = document.querySelector("#estado-aporte");
  const estadoTabla = document.querySelector("#estado-tabla");
  const codigo = document.querySelector("#codigo-comunidad");
  const tabla = document.querySelector("#filas-aportes");
  const cabecera = document.querySelector("#columnas-aportes");
  const visibles = [...columnas, "comunidad"];

  for (const columna of visibles) {
    const encabezado = document.createElement("th");
    encabezado.scope = "col";
    encabezado.textContent = titulos[columna];
    cabecera.append(encabezado);
  }
  document.querySelector("#plantilla-aportes").href =
    "data:text/csv;charset=utf-8," + encodeURIComponent(columnas.join(",") + "\r\n");

  async function solicitar(url, opciones) {
    const respuesta = await fetch(url, opciones);
    const datos = await respuesta.json();
    if (!respuesta.ok) throw new Error(datos.error);
    return datos;
  }

  async function cargar() {
    try {
      const { observaciones } = await solicitar(ruta);
      const filas = document.createDocumentFragment();
      for (const aporte of observaciones) {
        const fila = document.createElement("tr");
        for (const columna of visibles) {
          fila.insertCell().textContent = columna === "tipo" ? tipos[aporte.tipo] : aporte[columna];
        }
        filas.append(fila);
      }
      tabla.replaceChildren(filas);
      estadoTabla.textContent = observaciones.length ? "" : "Todavía no hay aportes guardados.";
    } catch {
      estadoTabla.textContent = "No se pudieron consultar los aportes.";
    }
  }

  for (const formulario of [manual, importar]) {
    formulario.addEventListener("submit", async (evento) => {
      evento.preventDefault();
      const archivo = formulario === importar;
      const datos = new FormData(formulario);
      const boton = formulario.querySelector("button");
      boton.disabled = true;
      estado.textContent = "Guardando…";
      try {
        const respuesta = await solicitar(ruta + (archivo ? "/importar" : ""), {
          method: "POST",
          headers: {
            "Content-Type": archivo ? "text/csv" : "application/json",
            "X-Codigo-Comunidad": codigo.value.trim(),
          },
          body: archivo ? datos.get("archivo") : JSON.stringify(Object.fromEntries(datos)),
        });
        estado.textContent = "Guardados: " + respuesta.agregadas + ". Duplicados: " + respuesta.duplicadas + ".";
        formulario.reset();
        await cargar();
      } catch (error) {
        estado.textContent = error.message || "No se pudo guardar.";
      } finally {
        boton.disabled = false;
      }
    });
  }
  cargar();
})();
