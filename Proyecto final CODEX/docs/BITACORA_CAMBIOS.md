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

## Estado al cierre de bitácora

Proyecto **estable para demo básica** del subconjunto documentado en `SEMANTICA_Y_PRUEBAS.md`, con limitaciones explícitas y respaldo disponible para reversión manual si fuera necesario.
