# Contexto, métricas y GitHub Actions

## Contexto y reportes independientes

El contexto de cada categoría está en `tests/rf-context.json`: incluye preparación, escenario, comprobaciones, importancia y límites. El lanzador lo imprime antes de ejecutar. Los datos y las respuestas simuladas se describen explícitamente.

Al terminar se generan cuatro archivos propios de la categoría en `test-results/`: `.json` con datos y métricas, `.md` para lectura, `.junit.xml` para herramientas de CI y `.log` con salida completa. Esta carpeta está ignorada por Git.

Se informa tiempo total, tiempo del motor y de cada caso, CPU de usuario/sistema, CPU media, pico RSS, operaciones I/O de bloque, cambios de contexto, fallos de página, tamaño de salida y conteos de casos. En rendimiento también se informa una tasa del lote sintético que incluye el arranque. Los límites existentes siguen comprobándose dentro de cada caso.

RSS es el máximo de un proceso, **no la suma simultánea del árbol**. CPU media usa un núcleo como 100 % y puede superarlo con procesos o hilos paralelos. I/O cuenta operaciones de bloque, no bytes; la caché puede producir cero aunque se usen archivos. Donde no existe medición, se informa `N/D`/`null`. Estas cifras no representan carga de producción ni cobertura de código.

## Automatización

Cada workflow `pruebas-rf-XX.yml` conserva una matriz de cinco trabajos: unitaria, integración, funcional, rendimiento y aceptación. Cada trabajo ejecuta un solo archivo. No hay una suite de RF agregada ni se usa `continue-on-error` para ocultar fallos.

Los cambios en código, pruebas, contexto o lanzador activan los workflows relacionados por `push` o `pull_request`. `workflow_dispatch` permite lanzarlos desde la pestaña Actions. El workflow adicional `pruebas-reportes.yml` prueba el propio lanzador: comprueba que un fallo real siga fallando y que genere reportes útiles.

En cada trabajo:

1. Se instala el runtime y, cuando se necesitan, las dependencias.
2. Se ejecuta la categoría individual con su contexto.
3. Se publica su resumen de métricas con `if: always()`.
4. Se adjuntan JSON, Markdown, JUnit y log como un artefacto de nombre único por RF, categoría e intento, retenido 14 días.

Si la instalación falla antes de iniciar la prueba, el resumen lo indica: no se inventa un resultado aprobado. Una categoría vacía o completamente omitida tampoco acredita el requisito y devuelve un código no cero. Una cancelación forzada puede interrumpir la escritura del reporte; la salida que haya recogido Actions sigue disponible en el trabajo.

## Configuración local

`RF_RESULTS_DIR` permite elegir otra carpeta de resultados al ejecutar localmente. Si no se configura se usa `test-results/` dentro de esta aplicación. Los workflows usan ese destino predeterminado para guardar artefactos. No se necesitan credenciales ni variables de conexión reales.

## Interpretación de tiempos y recursos

Web cronometra la invocación del motor hijo; escritorio cronometra desde la preparación y el descubrimiento de la suite. El arranque del intérprete anterior al código del lanzador no está incluido en esa medición de escritorio.

El tiempo total del lanzador incluye la preparación del motor y la ejecución del archivo, pero no la instalación de dependencias de CI ni la escritura final de los reportes. El tiempo de cada caso se informa aparte. No debe compararse el tiempo total con el límite interno de una microprueba: miden intervalos diferentes.

Web obtiene los resultados desde eventos nativos de Node y mide recursos en Linux con GNU time. Escritorio obtiene los resultados desde unittest y mide recursos Unix con getrusage de SELF y CHILDREN. Las mediciones incluyen sobrecarga del runtime y pueden variar por equipo, caché y concurrencia del runner. La memoria es un pico por proceso; no es memoria total del equipo, heap de JavaScript ni suma del árbol.

El JSON contiene `schemaVersion`, `context`, `status`, `exitCode`, `counts`, `cases`, `metrics`, `environment` y marcas de inicio/fin. El log añade una línea `@@RF_REPORT` para que el panel local recupere esas métricas sin interpretar mensajes humanos. Esa línea se oculta en la consola visual y el panel ofrece el JSON para descarga.

## Subida al repositorio

Los workflows y lanzadores están dentro de este repositorio y no necesitan archivos de la carpeta padre. Hay que subir el contexto, el lanzador, las pruebas RF, los soportes y los workflows juntos. Los archivos `.env`, bases de datos, resultados y claves de ejecución no forman parte de la subida.

Los repositorios web y escritorio son distintos. Subir únicamente el repositorio padre con sus referencias Git no sube los cambios internos de ambos proyectos. La ejecución remota solo puede confirmarse después de publicar los cambios y revisar sus trabajos en Actions; una validación local no afirma que GitHub ya los haya ejecutado.

Referencias del formato de métricas y artefactos: [GNU time](https://www.gnu.org/software/time/manual/time.pdf), [getrusage](https://docs.python.org/3/library/resource.html#resource.getrusage), [artefactos de GitHub Actions](https://docs.github.com/en/actions/tutorials/store-and-share-data).
