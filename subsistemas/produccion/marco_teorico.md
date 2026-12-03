# Producción de fríjol seco en grano

El primer modelo calcula la masa cosechada en un territorio y periodo. El área
efectivamente cosechada se expresa en hectáreas y el rendimiento de grano seco
en toneladas por hectárea. El producto de ambas magnitudes da toneladas de
grano seco.

$$
Q_t = A_{\mathrm{cosechada},t}\,Y_t
$$

La fecha de cosecha determina el periodo de asignación. Si hay varios lotes,
se suman sus masas dentro del periodo y se verifica que compartan la base de
humedad y la presentación del producto. Documenta los datos faltantes y la
procedencia. El ejemplo ejecutable usa datos sintéticos.

La salida se identifica como cosecha. Para incorporarla al inventario se debe
definir qué parte ingresa al almacenamiento del sistema. La formulación
dinámica de la fenología queda pendiente de definir con los registros de campo.
