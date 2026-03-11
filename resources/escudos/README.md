# Logos de equipos

Convención usada por el proyecto:

- `equipos.logo` guarda **solo el nombre del archivo** (por ejemplo `equipo.png`) o `NULL`.
- Si `equipos.logo IS NULL` se debe usar un logo por defecto: `resources/logos/default.png`.
- Si `equipos.logo` tiene valor, la ruta esperada es: `resources/logos/{logo}`.

Nota: por ahora el proyecto no muestra imágenes en la interfaz; esto solo define cómo se guardará el dato.
