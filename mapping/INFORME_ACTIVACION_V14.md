# V14 — Matriz de activación documental JP-ES

Base de trabajo: commit f5f44014b0bfd557509d74ff332a754578141b9b. Fuentes: guiones JP y ES consolidados, interlocutores V12, clasificación V9 y ejemplos V13. Cruce por sección, archivo, registro, evento y offset; no por ID solo.

## Resultado comprobado en esta revisión

```json
{
  "bloques": 1704,
  "base": 1584,
  "dlc": 120,
  "intervenciones": 5718,
  "coincidencias_jp_es": 1704,
  "extra_v9": 1092,
  "ejemplos_v13_cruzados": 10,
  "estados": {
    "FILTRO_LOCAL_EJEMPLO_V13": 10,
    "CONTEXTO_NARRATIVO": 485,
    "CONTEXTO_V9": 985,
    "FASE_CANDIDATA_V9": 102,
    "BINARIO_ESTATICO_HEREDADO": 2,
    "DLC_HIPOTESIS_TEXTUAL": 65,
    "DLC_MARCADOR_DEMO": 7,
    "DLC_VARIANTE_TRIBUNAL_TEXTUAL": 48
  },
  "dlc_estados": {
    "DLC_HIPOTESIS_TEXTUAL": 65,
    "DLC_MARCADOR_DEMO": 7,
    "DLC_VARIANTE_TRIBUNAL_TEXTUAL": 48
  },
  "validacion_dinamica_nueva": 0
}
```

Se genera una fila por cada uno de los 1704 bloques, con anclajes exactos JP/ES y número de intervenciones. Los 120 DLC quedan documentados por fase y variante textual, incluidos Almaz/Sapphire, Dark Eclair/Priere y Ash/Marona. Se separan las propuestas de visita, respuestas favorables, conversaciones de Holt, propuestas de armas y demos. En las 48 sentencias se distinguen juez, familia de sentencia y cuatro situaciones del acusado y acompañantes; los umbrales y la diferencia de sufijo 1/2 de familia 0 no están demostrados. La presencia de un personaje en diálogo no prueba por sí sola un predicado de inventario.

Se conservan explícitamente las dos condiciones estáticas documentadas en V9 y los ejemplos V13 que coinciden por clave. Las listas A/B vacías se interpretan únicamente como vacías cuando el estado de la fila indica un ejemplo V13; en los demás casos significan no importadas, no ausencia de filtro. El 92,96 % de cobertura binaria de V13 es un resultado heredado, no repetido aquí. No se pudo reabrir el ZIP, ISO, EDAT ni emulador en el entorno de esta revisión; no se confirma la extracción DLC anunciada durante la sesión interrumpida. No hay nueva comprobación de binarios ni prueba dinámica. No se modifica el guion ni la ISO.

## Criterio de cierre real

1. Recuperar las tablas completas V13 y reproducir la extracción por revisión de DLC.
2. Asociar los 613 indicadores de V13 a sus lecturas/escrituras, verificar polaridad y orden del selector.
3. Resolver los llamadores externos para todos los registros sin filtro, incluyendo mapas, NPC, menús, juicio, asamblea y Mundo de Objetos.
4. Verificar las hipótesis por condición positiva y negativa en el ejecutable y PPSSPP.
5. Marcar una fila como cerrada únicamente cuando se documente el predicado y su evidencia, o se demuestre que no es alcanzable. La matriz de pendientes mantiene todas las filas hasta esa certificación.

Cobertura documental: 1704/1704. Identificación integral de activación: no certificada al 100 %. Los números de revisión no cambian el criterio de aceptación.
