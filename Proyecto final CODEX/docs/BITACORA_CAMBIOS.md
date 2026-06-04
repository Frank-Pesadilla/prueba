# Bitácora de cambios — Proyecto Codex

## Fecha

**04/06/2026**

## Contexto

Estabilización del proyecto final de la materia **Compiladores** para presentación universitaria. El equipo priorizó mejoras de **bajo riesgo** sobre el archivo principal de la GUI y el pipeline, sin alterar la gramática ni el léxico.

---

## Fase 0 — Diagnóstico

**Actividad:** revisión técnica del repositorio sin modificar código fuente.

**Hallazgos principales:**

- Proyecto funcional como mini-compilador educativo con Tkinter.
- AST amplio en el parser; semántica e interpretación más reducidas.
- Duplicación del árbol en la GUI, errores semánticos sin saltos de línea, evaluador ejecutándose con errores previos.
- Respaldo inexistente al inicio de las mejoras.

**Entregable:** informe de diagnóstico (conversación de revisión) con riesgos y recomendaciones priorizadas.

---

## Fase 1 — Mejoras de bajo riesgo

**Objetivo:** mejorar claridad de la demo sin refactor.

| # | Cambio | Justificación académica |
|---|--------|-------------------------|
| 1 | Una sola llamada a `formatear_ast()` en `analizar_codigo()` | El AST debe mostrarse una vez; duplicar confunde en la evaluación del compilador. |
| 2 | Errores semánticos con `"\n".join(...)` | Legibilidad de mensajes; buena práctica de reporte de errores. |
| 3 | Evaluador condicionado a **cero** errores sintácticos | Respeta el orden léxico → sintáctico → semántico → ejecución. |
| 4 | Salida del evaluador con `linea + "\n"` | Salida de `mostrar` interpretable línea por línea. |
| 5 | Errores sintácticos mostrados **antes** del análisis semántico | Coherencia del flujo en consola (ajuste mínimo ligado al punto 3). |

**Archivos modificados:**

- `analizador_sintactico_codex_final.py`

**Archivos no modificados:**

- `analizador_semantico.py`
- `evaluador.py`

**Respaldo creado:**

`c:\Users\franc\prueba\Proyecto final CODEX_backup_20260604_034330`

---

## Fase 2 — Bloqueo de evaluación con errores semánticos

**Objetivo:** evitar salida engañosa del intérprete cuando falla el chequeo de tipos.

**Cambio:**

```text
if not errores_sintacticos and not errores_semanticos:
    ejecutar Evaluador
elif errores_sintacticos:
    mensaje: Evaluación omitida por errores sintácticos.
elif errores_semanticos:
    mensaje: Evaluación omitida por errores semánticos.
```

**Justificación académica:** la ejecución es la última fase; no debe correr si la semántica rechazó el programa (p. ej. asignar `texto` a `entero`). Prioridad `elif` evita mensajes duplicados si hay ambos tipos de error (solo se informa omisión por sintaxis).

**Archivos modificados:**

- `analizador_sintactico_codex_final.py` (solo método `analizar_codigo()`)

**Archivos no modificados:**

- `analizador_semantico.py`
- `evaluador.py`

**Pruebas validadas (pipeline):**

- Programa válido → salida `15`, `1`.
- Error sintáctico → sin evaluación + mensaje de omisión sintáctica.
- Error semántico → sin `"hola"` + mensaje de omisión semántica.

---

## Qué no se tocó (para no romper la demo)

| Elemento | Motivo |
|----------|--------|
| Lista global `tokens` y orden de regex | Cambios léxicos de alto impacto |
| Gramática / métodos del parser | Riesgo de regresión sintáctica |
| Código muerto en `valor()` | No prioritario; podría reactivar ramas antiguas |
| `analizador_semantico.py`, `evaluador.py` | Alcance acotado a orquestación en GUI |
| Dependencias externas | Proyecto debe correr solo con stdlib |
| Renombrado de archivos | Estabilidad de rutas y entrega |

---

## Fase 3 — Documentación (esta bitácora ampliada)

**Actividad:** creación de carpeta `docs/` con documentación Markdown para presentación.

**Sin cambios** en código Python fuente.

**Archivos creados:**

- `docs/README_CODEX.md`
- `docs/LENGUAJE_CODEX.md`
- `docs/GRAMATICA_BNF.md`
- `docs/SEMANTICA_Y_PRUEBAS.md`
- `docs/BITACORA_CAMBIOS.md`

---

## Fase 6 — Personalización visual e identidad LexiK

**Fecha:** 04/06/2026 (continuación)

**Objetivo:** adaptar la presentación del proyecto con identidad propia (**LexiK**) sin alterar gramática, tokens, parser ni comportamiento de las pruebas de demo.

**Cambios en `analizador_sintactico_codex_final.py` (solo GUI y textos):**

| Cambio | Detalle |
|--------|---------|
| Título de ventana | LexiK - Laboratorio de Análisis Léxico, Sintáctico y Semántico |
| Encabezado | Marca LexiK + subtítulo del curso de Compiladores |
| Botón | Ejecutar análisis |
| Pestañas | Análisis léxico, AST sintáctico |
| Consola | Etiqueta *Resultado del análisis* |
| Mensajes de éxito | Fase sintáctica / semántica completada sin errores. |
| Paleta de colores | Tema oscuro azul/gris (legibilidad académica) |

**Documentación:**

- Nuevo `docs/README_LEXIK.md`
- Actualización de `README_CODEX.md` (nota de adaptación, sin borrar historia)
- Referencias de pruebas en `SEMANTICA_Y_PRUEBAS.md` alineadas a la UI LexiK

**Justificación académica:** diferenciar el entorno de laboratorio del mini-lenguaje subyacente (Codex), mejorar claridad para el jurado o docente y mantener trazabilidad (no se afirma desarrollo desde cero).

**No modificado:** `analizador_semantico.py`, `evaluador.py`, lista `tokens`, gramática, lógica de `analizar_codigo()` salvo cadenas de texto visibles.

---

## Fase 7 — Mejora de experiencia visual, reorganización de interfaz y herramientas de demo

**Fecha:** 04/06/2026 (continuación)

**Objetivo:** interfaz más profesional y útil para exposición académica, sin modificar léxico, gramática, parser, semántica ni evaluador.

**Cambios en `analizador_sintactico_codex_final.py` (solo GUI):**

| Mejora | Detalle |
|--------|---------|
| Layout | Encabezado en 3 líneas; `PanedWindow` horizontal (editor ~42%) y vertical en panel derecho (notebook ~58%, consola ~42%) |
| Barra de herramientas | Ejecutar análisis, cargar 3 ejemplos probados, limpiar editor |
| Editor | Fuente Consolas 11, más padding, borde sutil, texto inicial orientativo |
| Consola | Secciones visuales por fase; tags de color (éxito, error, info); más altura |
| Notebook | Pestañas con estilo `TNotebook.Tab`; columnas Treeview con encabezados |
| Estado | Indicador: listo / analizando / análisis completado / errores detectados |
| Ejemplos embebidos | Constantes `EJEMPLO_VALIDO`, `EJEMPLO_SINTACTICO`, `EJEMPLO_SEMANTICO` |

**Botones de ejemplo:** insertan el código en el editor y actualizan numeración de líneas; **no** ejecutan el análisis automáticamente (el usuario pulsa «Ejecutar análisis»).

**No modificado:** tokens, `AnalizadorSintactico`, `analizador_semantico.py`, `evaluador.py`, mensajes literales de fases y omisión de evaluación.

---

## Fase 9 — Adición de ejemplo avanzado para defensa técnica

**Fecha:** 04/06/2026 (continuación)

**Objetivo:** botón en la barra de herramientas que carga un programa probado (`mientras` + acumulador) para la exposición ante docente.

**Cambios:**

- Constante `EJEMPLO_AVANZADO` en `CodexEditor`.
- Botón **Ejemplo avanzado** (solo carga editor; no ejecuta análisis automático).
- Método `cargar_ejemplo_avanzado()` reutiliza `cargar_ejemplo()` con estado *ejemplo avanzado cargado*.
- Parámetro opcional `estado` en `cargar_ejemplo()` para mensajes de barra de estado.
- Documentación en `SEMANTICA_Y_PRUEBAS.md` (caso e) ejemplo avanzado).

**Salida esperada al ejecutar análisis:** `6`.

**No modificado:** tokens, parser, `analizar_codigo()`, `analizador_semantico.py`, `evaluador.py`.

---

## Fase 10 — Mejora de ejemplos sintácticos y semánticos para defensa técnica

**Fecha:** 04/06/2026 (continuación)

**Objetivo:** ejemplos de error más completos y defendibles (contexto `saldo`/`retiro`, `si`/`sino` con bloques) sin tocar el compilador.

**Cambios:**

- `EJEMPLO_SINTACTICO`: `si saldo >= retiro` sin `:` antes del bloque `{` → error *Se esperaba ':', se encontró '{'*.
- `EJEMPLO_SEMANTICO`: `total = saldo + 50` sin declarar `total` → *Variable 'total' no ha sido declarada.*
- Actualización de `SEMANTICA_Y_PRUEBAS.md` (casos b y c).

**Validación:** ambos omiten evaluación; mensajes estables en pruebas de consola.

**No modificado:** parser, tokens, semántica, evaluador, `analizar_codigo()`.

---

## Fase 11 — Microajuste visual final para defensa técnica

**Fecha:** 04/06/2026 (continuación)

**Objetivo:** reforzar claridad del pipeline del compilador en la GUI sin alterar lógica de análisis ni ejemplos validados.

**Cambios en `analizador_sintactico_codex_final.py` (solo presentación):**

| Elemento | Detalle |
|----------|---------|
| Etiqueta de flujo | *Flujo: Código fuente → Léxico → Sintáctico → Semántico → Evaluación* (bajo encabezado) |
| Resumen post-análisis | Etiqueta `resumen_label` con contadores de tokens y errores |
| Consola | Línea final de resumen (tag `info`); separadores por fase sin cambiar mensajes |
| Barra de herramientas | Mayor espaciado entre botones (`padx=8`) |
| Estado | Sin cambio de textos (`listo`, `ejemplo avanzado cargado`, `análisis completado`, `errores detectados`) |
| Limpiar editor | Borra también el resumen numérico |

**No modificado:** tokens, parser, semántica, evaluador, constantes `EJEMPLO_*`, textos de fases y omisión de evaluación.

---

## Fase 13 — Migración de identidad principal a LexiK mediante lanzador y actualización documental

**Fecha:** 04/06/2026 (continuación)

**Objetivo:** identidad de ejecución y documentación alineada a **LexiK** sin renombrar archivos ni carpeta, ni alterar el compilador.

**Cambios:**

| Elemento | Detalle |
|----------|---------|
| `lexik.py` | Lanzador que importa `CodexEditor` desde `analizador_sintactico_codex_final.py` |
| Comando principal | `python lexik.py` en README_LEXIK, GUIA_RAPIDA_DEMO, DEFENSA_FINAL_LEXIK, SEMANTICA_Y_PRUEBAS |
| Comando legacy | `python analizador_sintactico_codex_final.py` documentado como alternativa compatible |
| GUI | Texto inicial del editor prioriza LexiK / mini-lenguaje |
| `SEMANTICA_Y_PRUEBAS.md` | Título del proyecto: Proyecto LexiK |
| `MAPA_CODIGO_LEXIK.md` | Entrada `lexik.py` en sección GUI |

**No modificado:** parser, tokens, semántica, evaluador, nombre de `analizador_sintactico_codex_final.py`, carpeta `Proyecto final CODEX`, `README_CODEX.md` (salvo redirección existente), `LENGUAJE_CODEX.md`, carpeta backup, menciones históricas en fases 0–12.

**Justificación académica:** comando memorable para defensa y entrega; trazabilidad Codex preservada en bitácora y documentos históricos.

---

## Estado al cierre de bitácora

Proyecto **estable para demo básica** del subconjunto documentado en `SEMANTICA_Y_PRUEBAS.md`, con identidad **LexiK** (Fase 13) y limitaciones explícitas. Respaldo disponible para reversión manual si fuera necesario.
