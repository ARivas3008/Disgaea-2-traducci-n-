# Requisitos permanentes de distribución del parche (Windows)

Aplicables a todas las versiones entregadas al usuario, incluidas candidatas y versiones definitivas.

- Entregar un único ejecutable autónomo `.exe` para Windows con los deltas y recursos necesarios integrados. No exigir Python, Java, .NET instalado por separado, bibliotecas, comandos, terminal, scripts BAT, descargas adicionales ni extracción manual de archivos auxiliares. No requerir privilegios de administrador.
- Interfaz gráfica en español; selector nativo de archivos mediante el Explorador de Windows para elegir la ISO japonesa original ULJS00183 y, cuando corresponda, los DLC originales. Selector nativo de destino o destino predeterminado junto a la ISO, con nombre nuevo y sin sobrescribir originales. Un botón Aplicar parche; detección y validación automática de versión, tamaño y SHA-256 de los archivos. No solicitar datos técnicos ni pasos de configuración al usuario.
- Mostrar versión, alcance real, progreso de aplicación y verificación, resultado y errores comprensibles. Conservar los originales; gestionar archivos temporales y evitar publicar salidas incompletas. Verificar hashes de destino y distinguir claramente una candidata parcial de una versión integral.
- La única intervención necesaria del usuario es seleccionar los archivos originales y, si lo desea, la ubicación de salida, y pulsar Aplicar. No incluir ISO ni DLC comerciales originales.
- V90-P09 es la referencia editorial definitiva. Mantener la terminología gráfica de Axel y los créditos sin cambios conforme a la decisión del usuario.
- Antes de declarar una entrega lista, comprobar el ejecutable autónomo y su interfaz en Windows (o entorno Windows compatible), selección de archivos, rechazo de originales incompatibles, aplicación y validación final, sin dependencias externas. Los scripts internos y ZIP de desarrollo no sustituyen al ejecutable de distribución. Informar las pruebas que no se hayan podido realizar.
