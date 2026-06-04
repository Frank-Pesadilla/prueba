# Semántica y pruebas — Proyecto LexiK

## Tabla de símbolos

Implementada en `AnalizadorSemantico` como un diccionario Python:

```text
tabla_simbolos : { nombre_variable → tipo_declarado }
```

| Aspecto | Comportamiento actual |
|---------|----------------------|
| Ámbito | **Global único** para todo el programa |
| Inserción | Al procesar una `declaracion` exitosa |
| Consulta | En `asignacion` y al inferir tipo de un `identificador` en expresiones |
| Funciones / parámetros | **No** se registran en la tabla |
| Variable de `para` | **No** se declara automáticamente en la tabla |

---

## Reglas semánticas implementadas

| Regla | Descripción breve |
|-------|-------------------|
| R1 | No redeclarar una variable en el mismo ámbito |
| R2 | No usar en asignación una variable no declarada |
| R3 | Compatibilidad de tipos en inicialización y asignación |
| R4 | Promoción implícita: `entero` → `decimal` |
| R5 | Recorrido de expresiones en `si`, `para`, `mientras`, `mostrar`, `retornar` (sin validar tipo de condición) |

### R1 — No redeclarar variables

Al analizar `declaracion`, si el identificador ya existe en `tabla_simbolos`:

```text
Error: Variable 'nombre' ya declarada.
```

### R2 — No usar variables no declaradas

En `asignacion`, si el identificador no está en la tabla:

```text
Error: Variable 'nombre' no ha sido declarada.
```

### R3 — Compatibilidad de tipos

En declaración con inicialización y en asignación, se compara el tipo de la variable con el tipo inferido de la expresión. Si no son compatibles:

```text
Error: No se puede asignar un valor de tipo 'X' a la variable 'Y' (nombre).
```

Tipos inferidos en expresiones: literales (`entero`, `decimal`, `texto`, `booleano`), `arreglo` literal, identificadores conocidos; expresiones binarias con tipos distintos → `"desconocido"`.

### R4 — Promoción entero → decimal

En `tipos_compatibles`:

- `tipo_var == tipo_valor` → válido.
- `tipo_var == "decimal"` y `tipo_valor == "entero"` → válido.
- Cualquier otro par → inválido.

---

## Limitaciones semánticas conocidas

- No valida que condiciones de `si`/`mientras` sean `booleano`.
- No analiza cuerpos de `definicion_funcion` (bloque `pass`).
- No valida `según`, `intentar`, `leer`, llamadas a función.
- Tipos `caracter`, `lista`, `diccionario` casi sin reglas específicas.
- Sin detección de variables no declaradas **en expresiones** (solo en asignación directa).
- Sin ámbitos anidados ni tabla para parámetros.
- Errores en una sola pasada; no hay recuperación semántica formal.

---

## Flujo de evaluación (Fase 2)

El evaluador en `evaluador.py` solo se invoca desde la GUI si:

1. `errores_sintacticos` está vacío, **y**
2. `errores_semanticos` está vacío.

Mensajes si se omite la evaluación:

- *Evaluación omitida por errores sintácticos.*
- *Evaluación omitida por errores semánticos.*

---

## Casos de prueba para demo

### a) Programa válido

**Código:**

```text
entero a = 10
entero b = 5
mostrar(a + b)
si a > b:
    mostrar(1)
sino:
    mostrar(0)
```

**Resultado esperado:**

| Fase | Resultado |
|------|-----------|
| Análisis léxico | Lista visible en pestaña **Análisis léxico** (tipos, lexemas) |
| Sintáctico | Mensaje: *Fase sintáctica completada sin errores.* |
| AST | Árbol visible **una sola vez** en pestaña **AST sintáctico** |
| Semántico | *Fase semántica completada sin errores.* |
| Evaluador | Ejecuta; consola: `15` y `1` (cada uno en su línea) |

---

### b) Error sintáctico (botón «Cargar error sintáctico»)

**Qué demuestra:** estructura `si`/`sino` más realista; falla por **falta de `:`** tras la condición (regla concreta del mini-lenguaje).

**Código:**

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

**Resultado esperado:**

| Fase | Resultado |
|------|-----------|
| Sintáctico | Error, p. ej. *Se esperaba ':', se encontró '{'* (línea del bloque tras la condición) |
| Evaluador | **No** ejecuta |
| Consola | *Evaluación omitida por errores sintácticos.* |
| Salida numérica | No debe aparecer `100`, `0` ni otra salida de `mostrar` |

---

### c) Error semántico (botón «Cargar error semántico»)

**Qué demuestra:** uso de variable **no declarada** en asignación (`total`); la sintaxis es válida, falla la fase semántica.

**Código:**

```text
entero saldo = 100
total = saldo + 50
mostrar(total)
```

**Resultado esperado:**

| Fase | Resultado |
|------|-----------|
| Sintáctico | Sin errores |
| Semántico | *Error: Variable 'total' no ha sido declarada.* |
| Evaluador | **No** ejecuta |
| Consola | *Evaluación omitida por errores semánticos.* |
| Salida | **No** debe imprimir ningún resultado |

**Caso alternativo (tipos):** `a = "hola"` en variable `entero` también es válido para demo de incompatibilidad de tipos; el botón actual prioriza *variable no declarada* por ser más didáctico en defensa.

---

### d) Ejemplo de tokens (fragmento)

**Código:** `entero x = 5`

**Tokens esperados (orden aproximado):**

| # | Lexema | Tipo |
|---|--------|------|
| 1 | `entero` | `TIPO_DATO` |
| 2 | `x` | `IDENTIFICADOR` |
| 3 | `=` | `ASIGNACION` |
| 4 | `5` | `NUMERO` |

Útil para demostrar la fase léxica en la pestaña **Análisis léxico** sin ejecutar el evaluador.

---

### e) Ejemplo avanzado (defensa — botón «Ejemplo avanzado»)

**Código:**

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

**Conceptos demostrados:** declaraciones múltiples, ciclo `mientras`, comparación, bloque con llaves `{ }`, asignaciones acumulativas, aritmética y `mostrar`.

**Resultado esperado:**

| Fase | Resultado |
|------|-----------|
| Sintáctico / Semántico | Sin errores |
| Evaluador | Salida: `6` (suma 3 + 2 + 1) |

**Advertencia para defensa:** en Codex, un `mientras` sin llaves solo incluye **una** sentencia en el cuerpo del ciclo. Para varias instrucciones (p. ej. acumular y decrementar), use **llaves** `{ ... }`; de lo contrario el evaluador puede no decrementar el contador y el ciclo no termina.

**Uso en GUI:** pulsar **Ejemplo avanzado** → **Ejecutar análisis** (el botón no ejecuta solo).

---

## Interpretación: alcance del evaluador

Aunque el programa pase semántica y sintaxis, el evaluador solo ejecuta de forma fiable:

- `declaracion`, `asignacion`, `mostrar`
- `si` / `sino`
- `mientras`

Operadores soportados en evaluación: `+ - * / == != < > <= >= y o` (no `%`, `**`, unario `no`).

Para la demo académica, usar el **programa válido (a)** como script principal.

---

## Comandos de verificación

```powershell
cd "c:\Users\franc\prueba\Proyecto final CODEX"
python lexik.py
```

*Comando legacy:* `python analizador_sintactico_codex_final.py`

Pegar cada caso → **Ejecutar análisis** → revisar Análisis léxico, AST sintáctico y Resultado del análisis.
