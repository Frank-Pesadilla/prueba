# LexiK — Laboratorio de Análisis Léxico, Sintáctico y Semántico

## Identidad del proyecto

**LexiK** es la **adaptación académica con identidad propia** del laboratorio de compiladores basado en el mini-lenguaje **Codex**. No es un proyecto distinto desde cero: conserva el mismo núcleo léxico, gramatical, semántico y de evaluación, con cambios en la **interfaz**, los **textos visibles** y la **presentación** para el curso de Compiladores.

El lenguaje de programación de demostración sigue siendo **Codex** (sintaxis en español). LexiK es el nombre del **entorno de laboratorio** que lo analiza.

## Descripción general

Aplicación de escritorio en Python que permite escribir código Codex, ejecutar el pipeline de análisis y visualizar:

- **Análisis léxico** (lista de tokens)
- **AST sintáctico** (árbol en texto)
- **Resultado del análisis** (errores, fases completadas y salida del evaluador)

## Objetivo académico

- Demostrar el flujo léxico → sintáctico → semántico → evaluación.
- Presentar el trabajo con identidad clara (**LexiK**) sin ocultar el origen (**Codex**).
- Mantener un alcance honesto: mini-lenguaje educativo, no compilador industrial.

## Tecnologías

| Tecnología | Uso |
|------------|-----|
| Python 3 (3.11+) | Implementación |
| Tkinter | Interfaz gráfica (stdlib) |
| `re` | Análisis léxico |

Sin dependencias externas.

## Ejecución

```powershell
cd "c:\Users\franc\prueba\Proyecto final CODEX"
python lexik.py
```

En la ventana **LexiK**, escribir código y pulsar **Ejecutar análisis**.

**Comando alternativo (legacy):** `python analizador_sintactico_codex_final.py` — mismo comportamiento; se mantiene por compatibilidad con entregas anteriores.

## Interfaz (Fase 6)

| Elemento | Texto visible |
|----------|----------------|
| Título de ventana | LexiK - Laboratorio de Análisis Léxico, Sintáctico y Semántico |
| Subtítulo | Mini-lenguaje educativo en español para el curso de Compiladores |
| Botón principal | Ejecutar análisis |
| Pestaña léxica | Análisis léxico |
| Pestaña AST | AST sintáctico |
| Consola | Resultado del análisis |

**Mensajes de fase exitosa:**

- *Fase sintáctica completada sin errores.*
- *Fase semántica completada sin errores.*

**Omisión de evaluación** (sin cambio de lógica): mensajes por errores sintácticos o semánticos.

## Archivos principales

| Archivo | Función |
|---------|---------|
| `lexik.py` | **Lanzador** recomendado de la aplicación LexiK |
| `analizador_sintactico_codex_final.py` | Tokens, parser, GUI (`CodexEditor`), pipeline (módulo principal) |
| `analizador_semantico.py` | Análisis semántico |
| `evaluador.py` | Interpretación parcial |

*Los nombres de archivo Python no se renombraron para preservar rutas y estabilidad de la demo.*

## Documentación relacionada

- `README_CODEX.md` — referencia histórica al nombre original del editor.
- `LENGUAJE_CODEX.md` — especificación del mini-lenguaje Codex.
- `GRAMATICA_BNF.md`, `SEMANTICA_Y_PRUEBAS.md`, `BITACORA_CAMBIOS.md`

## Respaldo

`c:\Users\franc\prueba\Proyecto final CODEX_backup_20260604_034330`
