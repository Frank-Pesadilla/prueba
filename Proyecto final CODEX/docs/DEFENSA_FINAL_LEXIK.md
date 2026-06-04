# Defensa final — LexiK

Documento maestro para la presentación del proyecto final de **Compiladores**.  
**Versión:** cierre Fase 11 · **Sin cambios de código** en esta fase.

---

## A. Resumen ejecutivo del proyecto

### Qué es LexiK

**LexiK** (*Laboratorio de Análisis Léxico, Sintáctico y Semántico*) es una aplicación de escritorio en Python con interfaz **Tkinter** que analiza programas escritos en el **mini-lenguaje educativo Codex** (sintaxis en español). LexiK es el **entorno de laboratorio**; Codex es el lenguaje de demostración.

### Qué problema académico resuelve

Permite **visualizar y explicar** las fases principales de un compilador sobre un lenguaje controlado: del texto fuente a tokens, AST, validación de tipos básica e interpretación parcial, sin necesidad de herramientas industriales.

### Qué fases de compilador demuestra

| Fase | Implementación en LexiK |
|------|-------------------------|
| Análisis léxico | Lista `tokens` + `tokenizar()` |
| Análisis sintáctico | `AnalizadorSintactico` → AST (diccionarios) |
| Análisis semántico | `AnalizadorSemantico` + tabla de símbolos |
| Evaluación (interpretación) | `Evaluador` parcial, solo si no hay errores |

### Qué NO es LexiK

- No es un **compilador completo** (no genera código máquina ni bytecode optimizado).
- No es un **IDE profesional** ni un producto comercial.
- No garantiza ejecución de **todas** las estructuras que el parser reconoce.
- No sustituye un compilador real (GCC, LLVM, etc.).

---

## B. Flujo del sistema

```
┌─────────────────┐
│  Código fuente  │  Editor LexiK (Codex)
└────────┬────────┘
         ▼
┌─────────────────┐
│ Análisis léxico │  tokenizar() → lista de Token
└────────┬────────┘
         ▼
┌─────────────────┐
│Análisis sintáct.│  AnalizadorSintactico → AST
└────────┬────────┘
         ▼
┌─────────────────┐
│Análisis semántico│  AnalizadorSemantico → errores / tabla
└────────┬────────┘
         ▼
┌─────────────────┐
│ Evaluación      │  Evaluador (solo sin errores previos)
└────────┬────────┘
         ▼
   Consola + pestañas (tokens, AST, resultado)
```

**Regla de oro:** si hay errores **sintácticos** o **semánticos**, la evaluación se **omite** para no mostrar resultados engañosos.

---

## C. Orden exacto de demo (10 pasos)

| Paso | Acción | Qué decir / mostrar |
|------|--------|---------------------|
| 1 | Ejecutar `python analizador_sintactico_codex_final.py` | “Este es LexiK, nuestro laboratorio de compiladores para Codex.” |
| 2 | Señalar etiqueta de **flujo** y barra de estado | “El flujo es léxico → sintáctico → semántico → evaluación.” |
| 3 | Clic en **Ejemplo avanzado** | “Cargamos un programa con `mientras`, acumulador y bloques.” |
| 4 | Clic en **Ejecutar análisis** | “Se ejecutan las fases en orden.” |
| 5 | Recorrer **Análisis léxico**, **AST sintáctico**, consola | Tokens, árbol, fases OK, resumen numérico, salida **6**. |
| 6 | Clic en **Cargar error sintáctico** → **Ejecutar análisis** | Error por falta de `:` en el `si`; evaluación omitida. |
| 7 | Leer mensaje del parser en consola | “El sintáctico exige `:` antes del bloque.” |
| 8 | Clic en **Cargar error semántico** → **Ejecutar análisis** | Variable `total` no declarada; sin salida numérica. |
| 9 | Explicar **tabla de símbolos** | “Solo variables declaradas con `entero`, etc., entran a la tabla.” |
| 10 | Si pregunta evidencia | Abrir `docs/BITACORA_CAMBIOS.md` y `MAPA_CODIGO_LEXIK.md`. |

**Tiempo sugerido:** 5–7 minutos de exposición + demo en vivo.

---

## D. Ejemplos finales de demo

### Ejemplo avanzado (salida **6**)

```text
entero contador = 3
entero suma = 0
mientras contador > 0:
    {
        suma = suma + contador
        contador = contador - 1
    }
mostrar(suma)
```

**Qué demuestra:** declaraciones, ciclo `mientras`, comparación, bloque `{ }`, aritmética, `mostrar`.  
**Salida:** `6` porque suma 3 + 2 + 1.  
**Defensa oral:** “Sin llaves, el `mientras` solo incluye una sentencia en el cuerpo; por eso usamos bloque explícito.”

---

### Error sintáctico

```text
entero saldo = 100
entero retiro = 30

si saldo >= retiro
    {
        mostrar(saldo)
    }
sino:
    {
        mostrar(0)
    }
```

**Problema:** falta **`:`** después de `si saldo >= retiro`.  
**Mensaje típico:** `Error sintáctico en línea 5, columna 5: Se esperaba ':', se encontró '{'`  
**Evaluación:** omitida (*Evaluación omitida por errores sintácticos*).

---

### Error semántico

```text
entero saldo = 100
total = saldo + 50
mostrar(total)
```

**Problema:** `total` **no está declarada** → no está en la tabla de símbolos.  
**Mensaje típico:** `Error: Variable 'total' no ha sido declarada.`  
**Evaluación:** omitida; **no** debe imprimirse ningún resultado.

---

## E. Mapa técnico del código (resumen)

| Parte | Archivo | Clase / función | Qué hace | Cómo explicarlo |
|-------|---------|-----------------|----------|-----------------|
| Tokens | `analizador_sintactico_codex_final.py` | Lista `tokens` (~l.6) | Patrones regex del léxico | “Vocabulario del lenguaje” |
| Tokenizar | mismo | `tokenizar()` (~l.717) | Texto → `Token` | “Primera fase: dividir el código” |
| Token | mismo | `Token` (~l.22) | tipo, valor, línea, columna | “Cada lexema con posición para errores” |
| Parser | mismo | `AnalizadorSintactico` (~l.32) | AST descendente | “Segunda fase: estructura del programa” |
| Programa | mismo | `programa()` | Raíz del AST | “Lista de sentencias del archivo” |
| Sentencia | mismo | `sentencia()` | Despacho | “Decide si es declaración, si, etc.” |
| Declaración | mismo | `declaracion()` | `tipo id [= expr]` | “Introduce variable en el programa” |
| Asignación | mismo | `asignacion()` | `id = expr` | “Modifica valor” |
| Expresión | mismo | `expresion()` … `factor()` | Precedencia de operadores | “Árbol de expresiones en el AST” |
| Error sint. | mismo | `error()` | Mensaje con posición | “Reporte localizado” |
| AST GUI | mismo | `formatear_ast()` | Texto árbol | “Visualización pedagógica” |
| Orquestación | mismo | `CodexEditor.analizar_codigo()` | Pipeline GUI | “Un botón enlaza todas las fases” |
| Semántica | `analizador_semantico.py` | `AnalizadorSemantico` | Recorrido AST | “Tercera fase: reglas de tipos” |
| Tabla | mismo | `tabla_simbolos` | nombre → tipo | “Memoria de declaraciones” |
| Decl. sem. | mismo | `analizar_declaracion()` | Redeclaración, init | “Registra y valida tipo inicial” |
| Asig. sem. | mismo | `analizar_asignacion()` | No declarada, tipos | “Uso correcto de variables” |
| Tipos expr. | mismo | `obtener_tipo_expresion()` | Inferencia simple | “Deduce tipo de literales y expresiones” |
| Compatibilidad | mismo | `tipos_compatibles()` | Igualdad + entero→decimal | “Promoción mínima” |
| Evaluador | `evaluador.py` | `Evaluador` | Interpretación | “Cuarta fase, solo si todo pasó” |
| Ejecutar | mismo | `ejecutar()` | Recorre programa | “Simula ejecución” |
| Sentencias | mismo | `ejecutar_sentencia()` | dispatch | “mostrar, si, mientras…” |
| Bloqueo eval. | `analizador_sintactico_codex_final.py` | `analizar_codigo()` condicional | Sin syn/sem → eval | “No ejecutamos código inválido” |

*Mapa ampliado:* ver `MAPA_CODIGO_LEXIK.md`.

---

## F. Preguntas probables de la docente (con respuestas)

**1. ¿Este proyecto es un compilador completo?**  
No. Es un **laboratorio educativo** que implementa fases seleccionadas de un compilador sobre un mini-lenguaje, con interpretación parcial.

**2. ¿Dónde está el analizador léxico?**  
En `analizador_sintactico_codex_final.py`: lista `tokens` y función `tokenizar()`.

**3. ¿Dónde está el parser?**  
Clase `AnalizadorSintactico` en el mismo archivo (análisis descendente).

**4. ¿Qué es el AST?**  
Árbol de sintaxis abstracta: estructura en diccionarios con clave `"tipo"` y hijos (sentencias, expresiones).

**5. ¿Dónde se genera el AST?**  
En métodos como `programa()`, `declaracion()`, `expresion_logica()`, etc., dentro de `AnalizadorSintactico`.

**6. ¿Dónde está la tabla de símbolos?**  
En `AnalizadorSemantico`, atributo `tabla_simbolos` (diccionario Python).

**7. ¿Dónde se validan los tipos?**  
En `analizar_declaracion()`, `analizar_asignacion()` y `tipos_compatibles()`.

**8. ¿Dónde se detecta una variable no declarada?**  
En `analizar_asignacion()` cuando el identificador no está en `tabla_simbolos`.

**9. ¿Por qué se omite la evaluación con errores?**  
Por coherencia del pipeline: no tiene sentido ejecutar un programa sintácticamente inválido o semánticamente rechazado (Fases 2 y 11 del proyecto).

**10. ¿Qué estructuras reconoce pero no ejecuta completamente?**  
`para`, `según`, funciones, `leer`, `intentar`/`capturar`, arreglos; operadores `%`, `**`, unario `no` en evaluación.

**11. ¿Qué cambios realizó usted?**  
Revisión técnica, estabilización del pipeline, interfaz LexiK, ejemplos de defensa, contadores, documentación y bitácora (Fases 0–11 en `BITACORA_CAMBIOS.md`).

**12. ¿Partió de una base o lo hizo desde cero?**  
Ver sección **G** (respuesta honesta).

**13. ¿Qué limitaciones tiene?**  
Tabla global sin ámbitos, léxico silencioso en caracteres inválidos, parser con recuperación simple, evaluador reducido. Ver `LENGUAJE_CODEX.md` y sección **H**.

**14. ¿Qué mejoraría en el futuro?**  
Tokens de error léxico, ámbitos en funciones/bloques, ejecutar `para`, validar tipo de condiciones `booleano`, generación de código o bytecode didáctico.

---

## G. Respuesta honesta sobre la base del proyecto

> Partí de una **base funcional** del mini-lenguaje Codex (léxico, parser, semántica básica y evaluador en Python). Sobre esa base realicé **revisión técnica**, **estabilización del flujo** (árbol único, errores legibles, evaluación condicionada), **personalización visual** bajo la identidad **LexiK**, **mejora y validación de ejemplos** para la defensa, **documentación** en `docs/` y **preparación de la exposición**. Los cambios quedan registrados en `BITACORA_CAMBIOS.md` (Fases 0 a 11). No afirmo haber diseñado un compilador industrial desde cero; presento un **entorno académico** que demuestra las fases principales con honestidad sobre el alcance.

---

## H. Qué NO prometer

- No decir que **compila a código máquina** o produce ejecutables nativos.
- No decir que **ejecuta todo el lenguaje** definido en la gramática.
- No demostrar en vivo: `para`, **funciones**, `pedir`, `lanzar`, `según`, **arreglos** (parsean parcialmente; evaluación inestable o ausente).
- No prometer **ámbitos locales** ni tabla de símbolos por bloque.
- No prometer **detección perfecta** de errores léxicos (caracteres inválidos pueden ignorarse).
- No usar variable llamada **`y`** (conflicto con operador lógico `y` en el lexer).
- No usar `mientras` con **varias sentencias sin `{ }`** en demo de ejecución.

---

## I. Discurso de exposición (5–7 minutos)

### Introducción (≈45 s)

“Buenos días/tardes. Presento **LexiK**, un laboratorio de análisis léxico, sintáctico y semántico para el mini-lenguaje **Codex**, desarrollado en Python con Tkinter. El objetivo es mostrar cómo un compilador procesa código fuente en etapas, no entregar un compilador industrial completo.”

### Fases del sistema (≈1 min)

“Al pulsar **Ejecutar análisis**, el texto pasa por **tokenización** con expresiones regulares, luego el **parser descendente** construye un **AST** que vemos en pantalla. El **analizador semántico** usa una **tabla de símbolos** para declaraciones y tipos. Solo si no hay errores, el **evaluador** interpreta un subconjunto del lenguaje, por ejemplo `mostrar` y `mientras`.”

### Demo avanzada (≈1,5 min)

“Cargo el **ejemplo avanzado**: un ciclo que acumula la suma del contador. Observen la pestaña de tokens, el AST y la consola: fases completadas y salida **6**. Insisto en las **llaves** del `mientras` porque el lenguaje solo incluye una sentencia por bloque si no usamos `{ }`.”

### Error sintáctico (≈1 min)

“Ahora el **error sintáctico**: un `si`/`sino` realista pero **sin dos puntos** tras la condición. El parser reporta que esperaba `:` y encontró `{`. La **evaluación se omite**; no hay salida engañosa.”

### Error semántico (≈1 min)

“El **error semántico** usa `total` sin declarar. La sintaxis es correcta, pero la variable no está en la **tabla de símbolos**. El mensaje es explícito y tampoco se ejecuta el programa.”

### Cambios realizados (≈45 s)

“Sobre una base funcional trabajé estabilización, interfaz LexiK, ejemplos validados y documentación. Todo está en la **bitácora** por fases, desde diagnóstico hasta el microajuste visual con etiqueta de flujo y contadores.”

### Limitaciones (≈45 s)

“LexiK no genera código máquina, no ejecuta todas las estructuras del parser y usa una tabla global. Es un **mini-lenguaje educativo** para demostrar conceptos del curso.”

### Cierre (≈30 s)

“En resumen, LexiK integra léxico, sintaxis, semántica y evaluación parcial en un solo entorno visual. Quedo atenta/o a sus preguntas y puedo mostrar el código o la documentación en `docs/`. Gracias.”

---

## Documentación relacionada

| Archivo | Uso en defensa |
|---------|----------------|
| `GUIA_RAPIDA_DEMO.md` | Hoja rápida durante la exposición |
| `MAPA_CODIGO_LEXIK.md` | Mapa por fases para preguntas de código |
| `SEMANTICA_Y_PRUEBAS.md` | Casos de prueba detallados |
| `BITACORA_CAMBIOS.md` | Evidencia de trabajo realizado |
| `GRAMATICA_BNF.md` | Gramática reconocida |
| `README_LEXIK.md` | Identidad y ejecución |

**Respaldo de referencia:** `Proyecto final CODEX_backup_20260604_034330`
