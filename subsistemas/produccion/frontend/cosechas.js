(() => {
  const selector = document.querySelector("#anio-cosechas");
  const lista = document.querySelector("#barras-cosechas");
  const estado = document.querySelector("#estado-cosechas");
  const formato = new Intl.NumberFormat("es-CO", { maximumFractionDigits: 2 });

  function dibujar(registros) {
    const filas = registros.filter(({ anio }) => anio === Number(selector.value))
      .sort((a, b) => b.toneladas - a.toneladas || a.cultivo.localeCompare(b.cultivo, "es"));
    const maximo = filas[0]?.toneladas || 1;
    lista.replaceChildren(...filas.map(({ cultivo, presentacion, toneladas }) => {
      const fila = document.createElement("li");
      const nombre = document.createElement("span");
      nombre.textContent = cultivo + " · " + presentacion.toLocaleLowerCase("es");
      const barra = document.createElement("span");
      barra.className = "barra-cosecha";
      barra.setAttribute("aria-hidden", "true");
      const relleno = document.createElement("span");
      relleno.style.width = (100 * toneladas / maximo) + "%";
      barra.append(relleno);
      const cantidad = document.createElement("strong");
      cantidad.textContent = formato.format(toneladas) + " t";
      fila.append(nombre, barra, cantidad);
      return fila;
    }));
    estado.textContent = filas.length
      ? filas.length + " cultivos y presentaciones en " + selector.value + "."
      : "Sin registros para " + selector.value + ".";
  }

  solicitar("/api/produccion/cosechas").then((registros) => {
    const anios = [...new Set(registros.map(({ anio }) => anio))].sort((a, b) => b - a);
    selector.replaceChildren(...anios.map((anio) => new Option(anio, anio)));
    selector.disabled = !anios.length;
    selector.addEventListener("change", () => dibujar(registros));
    dibujar(registros);
  }).catch(() => {
    estado.textContent = "No se pudo cargar la comparación de cosechas.";
  });
})();
