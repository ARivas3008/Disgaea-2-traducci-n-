# A09AK — reserva dinámica del selector de creación (candidata experimental)

Base acumulativa: A09AJ reconstruida y autenticada; misma ISO japonesa ULJS00183 original. Se preserva la corrección del zombi, el maestro, los 117 textos de ayuda de las 39 familias, 234 rangos, sprites, paletas, audio, TALK y DLC. No se reintroduce texto anterior, no se aplica ninguna decisión editorial en este parche técnico.

## Límite real encontrado

1. Banco extendido: 112 bytes por ranura, incluido NUL (hasta 111 bytes útiles). El lector carga 0x70 bytes a un buffer de 0x70 y verifica terminador; esa capacidad no es un límite de renderizado.
2. Cola de dibujo: el consumidor de primitivas en ELF +0x2E75C compara el contador global 0x08AE6A8C con 0x384 = **900** y retorna sin reservar una entrada si se alcanza. El array comienza en 0x08AE324C y su inicialización +0x2EFFC limpia 0x3840 bytes: 900 entradas de 16 bytes. No ampliar ese contador sin reubicar el array.
3. Arena doble: +0x2EF90 y +0x2EFC0 solicitan 0x10000 bytes **64 KiB** por arena; los registros de cursor y final están en 0x08AE6A90 y siguientes. El generador de glifos (ELF +0x303CC) prepara una primitiva de 0x48 = **72 bytes** y llama al consumidor +0x2E75C. El juego comparte estas arenas entre texto y otros elementos. En PPSSPP 1.20.4, partida normal aportada, se leyó el bloque de contadores/arena en RAM: contador 61, base 0x08D661A0, cursor 0x08D67F6C y último límite 0x08D7619C. Esto confirma que el tamaño se corresponde con una arena de 64 KiB; esa lectura es del poblado, no del selector.
4. El selector nativo A09AJ (ELF 0x130364–0x130604) llama 15 veces al mismo renderizador: tres líneas y cinco pasadas por cada línea (cuerpo y cuatro bordes). Los espacios y algunos controles pueden no requerir una primitiva. No existe un límite universal certificado de 56 ni 66 bytes por línea. El máximo ideal de 180 glifos para cinco pasadas y 900 entradas supone cero otros elementos, lo que no ocurre en el juego.
5. Longitudes conjuntas: zombi A09AI 175 bytes, A09AJ 165; 2240: 191, 1180: 183. Por tanto, el riesgo se determina por el trabajo combinado, no por cada descripción. Los resultados anteriores de 56 bytes quedan como triaje histórico, no como límite real.

La hipótesis de saturación explica la pérdida de la figura al agotarse las entradas antes de enviar otros elementos, y concuerda con la prueba histórica del zombi. No se midió el contador en el fotograma exacto del fallo original, por lo que no se presenta como prueba visual causal definitiva.

## Corrección

Un único bloque de 672 bytes en el selector, no una ampliación global de memoria: dibuja primero el cuerpo de las tres líneas en sus posiciones, fuente, color y profundidad originales. Mide el coste real de esa pasada por diferencia de contador y cursor. Solo realiza pares de contorno simétricos si las dos pasadas completas caben y dejan una reserva de 180 entradas y 16 KiB para los demás dibujos. La reserva es una decisión conservadora del parche, no un límite impuesto por el juego. Con margen se conservan cinco pasadas; con presión se conservan tres o solo el cuerpo, evitando gastar el resto en el contorno. No se pretende cambiar la tipografía ni el texto. En clases de mucha carga puede variar ligeramente el contorno visual. Al limitar solo el contorno y ordenar los cuerpos primero, no se garantiza un fotograma cuya carga ya estuviera agotada antes del selector; ese caso exigiría diagnóstico separado.

Todas las instrucciones están contenidas en el bloque original, con marco temporal y restauración de registros preservados. No se modifican la cola global, el asignador, los demás consumidores, las tablas, el banco de textos ni las secuencias de animación. No se reescriben traducciones aprobadas.

## Evidencia y reproducción

- build_a09ak.py: genera xdelta acumulativo, verifica hashes JP/A09AJ, identidad de ventanas VCDIFF y ubicación exacta del único cambio. Comprueba la ISO resultante.
- test_a09ak.py: interpreta las instrucciones MIPS emitidas con un sustituto controlado del renderizador nativo, comprueba coordenadas, fuente, capa, color, registros, stack, límites y contornos completos. 289 pruebas, 39 clases, costes conservadores de todos sus bytes, zombi previo y presión artificial sobre la arena y cola. No es una prueba visual del motor real.
- verify_a09ak.py: comparación de bytes de ISO completas, valida perfil y los 117 campos idénticos por ID. Los 28 campos marcados por el antiguo límite se conservan; no son motivo automático de truncado.
- build_qa.json, profile_qa.json, instruction_qa_summary.json e instruction_cases.csv: resultados reproducibles.

Desde el directorio a09ak, junto al directorio de auditoría anterior:
```sh
python3 build_a09ak.py JP.iso A09AJ.xdelta A09AK.xdelta --iso A09AK.iso
python3 test_a09ak.py ../creation_selector_inventory.csv instruction_qa.json
python3 verify_a09ak.py JP.iso A09AJ.iso A09AK.iso --json profile_qa.json
```

Para reconstruir A09AJ, usar su generador autenticado anterior sobre A09AI + JP. Para aplicar el producto final al juego, **A09AK.xdelta se aplica directamente a la ISO JP original**, no a A09AJ ni a una ISO europea/USA. SHA-256 del xdelta: 54769483db82ed1d630f09395dc12ec4e8844a29d76e68c8e4502c3e9be8a8e4. Tamaño 89 206 254 bytes. No se publican imágenes ISO comerciales ni recursos originales.

## QA pendiente

Se ejecutó PPSSPP v1.20.4 con el acumulado A09AJ y una partida normal, llegando al poblado; los savestates anteriores son incompatibles (versión de SaveStart distinta). No se alcanzó a probar visualmente A09AK en el selector completo, incluidas las seis familias prioritarias y el robot de copia. Debe probarse navegación repetida, aparición de sprite y legibilidad de los tres campos, y la reserva de la cola en condiciones reales, con y sin DLC activos. Estado: **experimental**, perfil binario y pruebas de instrucciones satisfactorios; no certificación de jugabilidad.
