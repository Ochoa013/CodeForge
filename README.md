# CodeForge · Sitio comercial

El sitio está listo para servir archivos estáticos. Las ocho páginas incluyen su contenido en HTML. El CSS, JavaScript, fotografías, ilustraciones, iconos y fuentes se sirven desde `assets/`. Las demos y WhatsApp se abren únicamente al elegir sus enlaces.

## Vista local

Desde la raíz del proyecto, ejecuta el siguiente comando y abre [la portada local](http://127.0.0.1:4173/).

```sh
python -m http.server 4173 --bind 127.0.0.1
```

También puedes abrir `index.html` directamente. Para comprobar rutas y metadatos antes de publicar conviene usar el servidor local.

## Páginas

| Página | Contenido |
| --- | --- |
| `index.html` | Presentación, servicios, beneficios, referencias, siete etapas de trabajo, preguntas y contacto |
| `servicios.html` | Software a medida, web, apps móviles, mantenimiento y licencias |
| `desarrollo.html` | Sistemas, desarrollo de escritorio, automatización, planes web de $99, $149 y $219 y aplicaciones móviles |
| `soporte.html` | Mantenimiento por $15 según el alcance y garantía según lo acordado |
| `licencias.html` | Office, Microsoft 365 y Windows. La asistencia técnica se cotiza por separado de la licencia |
| `proyectos.html` | Filtros, búsqueda y detalle de 14 plantillas de terceros y tres diseños conceptuales |
| `contacto.html` | Preparación de una consulta por WhatsApp con nueve opciones de servicio |
| `privacidad.html` | Datos de contacto, uso de WhatsApp, condiciones y referencias de terceros |

El teléfono visible es **0969048598**. El enlace de WhatsApp utiliza el número internacional con prefijo de país sin signo y el de llamada utiliza el formato internacional de telefonía. El formulario exige el nombre y la aceptación del aviso de privacidad, permite revisar el texto y lleva a WhatsApp para confirmar el envío. No guarda consultas en un servidor ni informa de una recepción automática. Con JavaScript desactivado siguen disponibles los enlaces de contacto directo.

## Mantenimiento

- `tools/components.py` contiene la identidad compartida, navegación, mensajes, dirección pública, metadatos y pie.
- `tools/build_site.py` reúne el contenido de las páginas, los precios y la generación del HTML, mapa del sitio y directivas de rastreo.
- `tools/portfolio.json` reúne las fichas, características, archivos locales, atribuciones y demostraciones.
- `assets/style.css` contiene el sistema visual, las reglas de impresión, adaptación por ancho y movimiento reducido.
- `assets/app.js` controla la navegación, el carrusel manual, los filtros, los detalles y la preparación de consultas. Si el teléfono cambia, revisa también el enlace dinámico de este archivo y las pruebas.
- [Créditos de recursos](assets/RESOURCE-LICENSES.md) documenta las fuentes e imágenes. Mantén las atribuciones visibles y los archivos de licencia de los autores.

Para conservar cambios de texto al regenerar las páginas, edita las fuentes en `tools/`. Ejecuta `python -B tools/build_site.py` con Python 3.12 o posterior. Esto sobrescribe los ocho HTML, `sitemap.xml` y `robots.txt`. Los archivos ya generados se pueden publicar sin compilar.

## Verificaciones de desarrollo

Con Python y Node 22.13 o posterior compatible con `package.json`, instala las herramientas de desarrollo una vez. Pillow permite decodificar y revisar las imágenes de mapa de bits.

```sh
python -m pip install Pillow
npm install
npm run build
npm test
node --check assets/app.js
python tools/validate_site.py .
python tools/verify_release.py .
```

Las pruebas de interacción usan jsdom y los documentos finales. Comprueban los menús y el foco, el carrusel, los filtros, los detalles y la preparación de consultas. Los validadores revisan enlaces, destinos, imágenes, teléfonos, metadatos y sitemap. Antes de publicar, revisa la presentación y la consola en navegador real, la navegación con teclado, el comportamiento táctil y la apertura de WhatsApp.

## Publicación

Copia los ocho HTML, `assets/`, `.nojekyll`, `robots.txt` y `sitemap.xml` en la raíz de publicación. Conserva los nombres y las mayúsculas de las rutas. Excluye las carpetas de desarrollo, el repositorio Git y sus respaldos del paquete público.

La dirección canónica configurada en `BASE` es [GitHub Pages de CodeForge](https://ochoa013.github.io/CodeForge/). Si cambia el dominio, actualiza esta dirección y regenera las páginas. El mapa se encuentra en `sitemap.xml`. En un alojamiento por subcarpeta, los rastreadores consultan el archivo robots de la raíz del dominio.

Conviene que el titular confirme el texto de privacidad, su identificación comercial y los precios antes de publicar. Las vistas del catálogo son referencias para cotizar. Antes de emplear una plantilla en otro sitio corresponde revisar las condiciones del autor y de sus imágenes.

## Respaldo

La copia previa al rediseño del 16 de diciembre de 2026 está en `../sitio-respaldo-20261216-102434/`. Incluye el estado del repositorio y los archivos locales de ese momento. Se conserva fuera de la carpeta publicada.

