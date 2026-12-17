# PE2DD

La instalación local está en `/home/deck/QuackedGames/PE2DD`. `jugar.sh` abre `pe2.exe` con Proton y los dos CHD USA. `PE2_HOME` apunta a `datos`. El mod activo está en `datos/mods/pe2dd-4x`.

## Código base

PE2DD usa **PE2PC 0.9.3**, del repositorio [Snaity-CORE/pe2-pc-port](https://github.com/Snaity-CORE/pe2-pc-port), en el [commit `17bc0f303`](https://github.com/Snaity-CORE/pe2-pc-port/commit/17bc0f3035c1b645c75a4258086526d5dbae0102). La compilación instalada incorpora ocho cambios locales de cámara, máscaras y renderizado. El código modificado está en [`pe2-pc-port` de `MrXploder/pe2dd-mod`](https://github.com/MrXploder/pe2dd-mod/tree/main/pe2-pc-port). La verificación del ejecutable y los pasos de compilación están en [Código fuente de PE2DD](https://github.com/MrXploder/pe2dd-mod/blob/main/docs/codigo-fuente-pe2dd.md).

El 17 de diciembre de 2026 se añadieron cambios locales en `mods/movies.rs` y `runtime/gpu/mod.rs` para reducir el parpadeo de fondos animados al esperar el fotograma remasterizado. El usuario confirmó que esta corrección eliminó el fotograma antiguo. Se añadió precarga de tres fotogramas y una caché de hasta ocho, con reutilización de las parejas inversas declaradas en `movies/reverse-pairs.tsv`, para evitar los tirones al recorrer Akropolis. El checkout compilado y sus respaldos están en `/home/deck/Documents/Codex/2026-12-11/si/work/pe2-pc-port-camera`; bitácoras en `backups/akropolis-backdrop-2026-12-17/bitacora.md` y `backups/akropolis-prefetch-2026-12-17/bitacora.md`. El SHA-256 del ejecutable instalado es `d82e1e234dae61a62dc9817ba02bb9949c55e25102ac04d9a856c1bbe0a72897`. La mejora de fluidez requiere prueba en partida.

## Fondos estáticos

- El volcado original está organizado como `dumps/backgrounds/rooms/<zona>/<sala>/<ID>.png`. Se puede regenerar con `pe2.exe --extract backgrounds,textures` y los dos CHD. Para pruebas, usar un directorio de datos y un prefijo aislados.
- El nombre `<ID>.png` enlaza el mod con el fondo. `datos/background-places.tsv` registra lugar, bloque y huella. Contrastar el índice de cámara con el catálogo antes de sustituir un PNG.
- La copia final para fondos nuevos es PNG 4:3 de 2560 × 1920. La edición con ImageGen se limita a cambios tonales y de definición. Mostrar la superposición como comparación informativa.
- Preparar el fondo en un mod de prueba. Generar máscaras con `--camera-pieces-from-backgrounds <mod de fondos> <mod de salida> <disco1> <disco2>` y verificar con `--mod-check`. Cotejar los archivos instalados con los comprobados. Las pruebas en partida quedan fuera del flujo.
- Mostrar original, edición y superposición para que el usuario decida la aprobación visual. Tras su aprobación, comprobar el fondo y las máscaras e instalar con respaldo. Registrar cada verificación en la bitácora.
- Nunca revisar ni evaluar por iniciativa propia las imágenes generadas por ImageGen. Hacer la revisión visual solo cuando el usuario la solicite expresamente.

## Regla de procesamiento

La escala objetivo de fondos nuevos es 8× (2560 × 1920). Usar `PE2_SCALE=8` en el entorno de prueba. La configuración de la instalación activa está a 8×.
Procesar cada ID una sola vez. Aplicar cambios de prompt o resolución a IDs nuevos. Priorizar cámaras jugables. Mostrar la comparación y el porcentaje después de cada revisión.
No usar Lanczos en fondos, videos ni comparaciones visuales de PE2DD.
Si ImageGen rechaza una solicitud, registrar el rechazo y restaurar el PNG original por la vía alternativa aprobada: RealBasicVSR 4× (los mismos pesos EMA y ajustes del lote de videos, cinco copias del fotograma original y salida del fotograma central) seguido de SwinIR-S 2× hasta 2560 × 1920. Usar la GPU optimizada con `HSA_OVERRIDE_GFX_VERSION=10.3.0`, `HSA_ENABLE_SDMA=0` y `MIOPEN_FIND_MODE=2`; verificar la integridad de cada bloque y recuperar en CPU si hace falta. Mostrar original, resultado y comparación para aprobación visual antes de generar máscaras e instalar. Conservar el ID y registrar el método y los errores en la bitácora.

## Procedimiento de extracción a instalación

1. **Extraer los originales.** Reutilizar el volcado de los dos CHD USA si ya existe. Si falta, ejecutar con Proton `pe2.exe --extract backgrounds,textures <disco1> <disco2>` en un directorio de trabajo separado, con `PE2_HOME` y `STEAM_COMPAT_DATA_PATH` propios, `PE2_MODS=0` y `PE2_SCALE=8`. Pasar a `pe2.exe` rutas de Windows (por ejemplo, `Z:/home/deck/…`). Conservar `dumps/backgrounds/rooms/<zona>/<sala>/<ID>.png` como fuente.
2. **Inventariar la zona.** Cruzar cada PNG con `datos/background-places.tsv` por lugar y bloque. Comparar con el mod activo y los manifiestos de lotes anteriores. Anotar los IDs pendientes, los ya procesados y cualquier error. Si se reparte el trabajo, preparar listas sin cruces y conservar una sola entrada por ID. Tras una interrupción, cotejar las salidas y los registros antes de asignar de nuevo un ID.
3. **Editar con ImageGen.** Usar el PNG original como entrada directa y pedir solo ajustes tonales y de definición. Conservar el encuadre 4:3, la geometría, los objetos y la iluminación de la escena. Guardar cada salida con su ID y en su resolución nativa fuera del mod activo. Registrar por ID las llamadas que fallaron.
4. **Obtener aprobación.** Poner a disposición del usuario el original, la edición y la superposición informativa según lo que pida para la entrega. La revisión visual de los resultados corresponde al usuario salvo solicitud expresa. Fijar un manifiesto con los PNG aprobados y dejar aparte los resultados que lleguen después de ese recuento.
5. **Preparar el mod aislado a 8×.** Copiar al mod de prueba únicamente los IDs aprobados. Si ImageGen entregó otra resolución 4:3, reescalar a 2560 × 1920 con un método que preserve la definición y conservar por separado la salida nativa. Usar un `PE2_HOME` de prueba con acceso al volcado y `PE2_SCALE=8`.
6. **Generar y verificar las máscaras.** Ejecutar `pe2.exe --camera-pieces-from-backgrounds <mod de fondos> <mod de salida> <disco1> <disco2>` y luego `pe2.exe --mod-check <mod de prueba> <directorio del informe>`. Si Proton se cierra con un lote grande, dividir el mod de prueba y verificar cada grupo. Cotejar los nombres, la escala y la cobertura del informe con el manifiesto aprobado. Resolver los errores `!!` y las máscaras activas sin reemplazo verificado antes de instalar.
7. **Respaldar, instalar y cotejar.** Respaldar todos los fondos y máscaras que se vayan a sustituir. Copiar exclusivamente los archivos verificados a `datos/mods/pe2dd-4x/backgrounds` y `datos/mods/pe2dd-4x/textures-by-camera`, usando los nombres que espera el mod activo. Cotejar por SHA-256 los archivos instalados con el mod de prueba y restaurar desde el respaldo si una sustitución falla.
8. **Cerrar la bitácora.** Registrar el manifiesto aprobado, los errores y exclusiones, el informe de `--mod-check`, la ubicación del respaldo, el cotejo de huellas y los porcentajes a 8× de la zona y del total. Las pruebas en partida quedan fuera de este procedimiento.
