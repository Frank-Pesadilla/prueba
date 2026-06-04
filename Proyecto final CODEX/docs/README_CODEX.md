# Editor Codex — Analizador Sintáctico

> **Nota (Fase 6 / Fase 13):** la interfaz del proyecto se presenta como **LexiK**. Documentación y ejecución actuales: [`README_LEXIK.md`](README_LEXIK.md) — comando principal `python lexik.py`. El mini-lenguaje sigue siendo **Codex**; LexiK es el laboratorio que lo analiza.

## Descripción general

**Editor Codex** (ahora con interfaz **LexiK**) es una aplicación de escritorio en Python que implementa un **mini-lenguaje educativo** llamado **Codex**. El programa permite escribir código en un editor, ejecutar el pipeline de análisis y visualizar tokens, árbol sintáctico (AST) y mensajes de la consola integrada.

No es un compilador industrial completo: es un **prototipo académico** orientado a demostrar las fases principales de un compilador (léxico, sintáctico, semántico e interpretación parcial).

## Objetivo académico

- Mostrar el flujo típico de un compilador sobre un lenguaje controlado.
- Construir y visualizar un **AST** a partir del código fuente.
- Aplicar **análisis semántico básico** (tabla de símbolos y tipos).
- Ofrecer una **interpretación limitada** para programas de demostración.
- Documentar de forma honesta el alcance y las limitaciones del proyecto.

## Tecnologías usadas

| Tecnología | Uso |
|------------|-----|
| **Python 3** (probado en 3.11) | Lenguaje de implementación |
| **Tkinter** (`tk`, `ttk`, `scrolledtext`, `font`) | Interfaz gráfica (biblioteca estándar) |
| **`re`** | Análisis léxico por expresiones regulares |
| Sin dependencias externas (`pip`) | Proyecto autocontenido |

## Comando de ejecución

Desde la carpeta del proyecto:

```powershell
cd "c:\Users\franc\prueba\Proyecto final CODEX"
python analizador_sintactico_codex_final.py
```

**Ejecución actual (LexiK):** `python lexik.py` — ver `README_LEXIK.md`.

En la ventana LexiK, escribir código en el editor y pulsar **Ejecutar análisis**. Este documento conserva el nombre histórico *Editor Codex*; el comando `python analizador_sintactico_codex_final.py` sigue siendo válido (legacy).

## Flujo del sistema

```
Código fuente (editor)
        ↓
Análisis léxico (tokenizar)
        ↓
Análisis sintáctico (AnalizadorSintactico → AST)
        ↓
Análisis semántico (AnalizadorSemantico)
        ↓
Evaluación / interpretación (Evaluador), solo si no hay errores sintácticos ni semánticos
        ↓
Salida en consola de la GUI
```

**Regla actual (Fase 2):** si existen errores sintácticos, no se ejecuta el evaluador y se muestra *Evaluación omitida por errores sintácticos.* Si existen errores semánticos, tampoco se ejecuta y se muestra *Evaluación omitida por errores semánticos.*

## Archivos principales

| Archivo | Función |
|---------|---------|
| `analizador_sintactico_codex_final.py` | Punto de entrada: definición de tokens, función `tokenizar`, clase `AnalizadorSintactico`, GUI `CodexEditor` y orquestación del pipeline en `analizar_codigo()`. |
| `analizador_semantico.py` | Clase `AnalizadorSemantico`: tabla de símbolos, validación de declaraciones/asignaciones y recorrido parcial del AST. |
| `evaluador.py` | Clase `Evaluador`: interpretación parcial (memoria de variables y salida de `mostrar`). |

## Alcance real del proyecto

**Sí implementa (de forma educativa):**

- Tokenización y listado de tokens en la GUI.
- Parser descendente con AST en diccionarios anidados.
- Visualización del AST en formato árbol (una sola vez por análisis).
- Errores sintácticos con línea y columna.
- Semántica básica: redeclaración, variables no declaradas, compatibilidad de tipos simple.
- Interpretación para un **subconjunto**: declaraciones, asignaciones, `mostrar`, `si`/`sino`, `mientras`.

**Parsea el AST pero con soporte limitado en semántica/evaluación:**

- `para`, `según`, funciones, `leer`, `intentar`/`capturar`, arreglos literales, etc. (ver documentos de gramática y pruebas).

## Limitaciones conocidas

- No genera código objeto ni bytecode.
- El léxico **no emite token de error** para caracteres inválidos (los ignora avanzando un carácter).
- Números con coma decimal (`3,14`) se detectan internamente pero **no** aparecen como token en la GUI.
- Palabras `pedir` y `lanzar` están en el léxico pero **no** tienen regla en el parser.
- La ejecución **no** cubre todas las estructuras que el parser reconoce.
- Un solo ámbito global de variables (sin bloques anidados en la tabla de símbolos).
- Recuperación ante error sintáctico: el parser puede continuar y producir un AST parcial.

## Respaldo de referencia

Copia de seguridad de los `.py` principales (pre-mejoras documentadas en bitácora):

`c:\Users\franc\prueba\Proyecto final CODEX_backup_20260604_034330`

## Documentación relacionada

- `LENGUAJE_CODEX.md` — léxico y ejemplos.
- `GRAMATICA_BNF.md` — gramática reconocida por el parser.
- `SEMANTICA_Y_PRUEBAS.md` — reglas semánticas y casos de demo.
- `BITACORA_CAMBIOS.md` — historial de fases de estabilización.
- `README_LEXIK.md` — identidad LexiK e interfaz actualizada.
