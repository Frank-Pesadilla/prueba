# Lenguaje Codex (mini-lenguaje educativo)

## Descripción

**Codex** es un lenguaje de demostración con sintaxis inspirada en español. Está pensado para ejercicios de compiladores: palabras clave en castellano, tipos declarados explícitamente y estructuras de control con `:` y bloques (una sentencia o `{ ... }`).

Este documento describe lo que el **analizador léxico** reconoce en `analizador_sintactico_codex_final.py`. Que un lexema sea token válido **no** implica que el parser o el evaluador lo soporten por completo.

## Tipos de dato reconocidos (léxico)

| Tipo | Lexema |
|------|--------|
| Entero | `entero` |
| Decimal | `decimal` |
| Texto | `texto` |
| Booleano | `booleano` |
| Carácter | `caracter` |
| Arreglo | `arreglo` |
| Lista | `lista` |
| Diccionario | `diccionario` |

*Nota:* en análisis semántico y evaluación, los tipos más usados en la demo son `entero`, `decimal`, `texto` y `booleano`. Otros tipos pueden parsearse sin validación o ejecución completa.

## Palabras clave reconocidas (léxico)

`si`, `sino`, `pedir`, `para`, `mientras`, `hacer mientras`, `funcion`, `retornar`, `leer`, `mostrar`, `intentar`, `capturar`, `lanzar`, `según`, `caso`, `defecto`, `rango`, `en`.

### Palabras clave solo léxicas (no parsean como sentencia)

- **`pedir`**, **`lanzar`**: aparecen en el lexer; el parser no las enruta → error sintáctico si se usan como sentencia.

## Literales booleanos

`verdadero`, `falso` (categoría `BOOLEANO`, no `PALABRA_CLAVE`).

## Operadores

| Categoría | Símbolos / lexemas |
|-----------|-------------------|
| Aritméticos | `**`, `*`, `+`, `-`, `/`, `%` |
| Comparación | `==`, `!=`, `<=`, `>=`, `<`, `>` |
| Asignación | `=` |
| Lógicos | `y`, `o`, `no` (palabras) |

## Delimitadores

`( ) { } [ ] , ; :`

## Comentarios

Línea completa desde `#` hasta el fin de línea (no generan token).

## Tabla de tokens

| Categoría (tipo) | Ejemplo de lexema | Descripción |
|------------------|-------------------|-------------|
| `ESPACIO` | (espacios, tab) | Separadores; no se muestran en la GUI |
| `ERROR_NUMERO` | `3,14` | Coma como separador decimal; consumido pero no listado |
| `TIPO_DATO` | `entero` | Palabra reservada de tipo |
| `PALABRA_CLAVE` | `si`, `para`, `hacer mientras` | Control de flujo y utilidades |
| `BOOLEANO` | `verdadero` | Literal booleano |
| `OPERADOR_ARITMETICO` | `+`, `**` | Operaciones aritméticas |
| `OPERADOR_COMPARACION` | `==`, `<=` | Relacionales |
| `ASIGNACION` | `=` | Asignación (distinto de `==`) |
| `OPERADOR_LOGICO` | `y`, `no` | Lógicos en español |
| `DELIMITADOR` | `(`, `{`, `:` | Símbolos de agrupación y puntuación |
| `NUMERO` | `42`, `3.14` | Entero o decimal con punto |
| `CADENA` | `"hola"` | Cadena entre comillas dobles |
| `IDENTIFICADOR` | `contador`, `_x` | Nombre de variable o función |

## Lexemas válidos

- Identificadores: `[a-zA-Z_][a-zA-Z0-9_]*`
- Números enteros y decimales con **punto**: `\d+(\.\d+)?`
- Cadenas con comillas dobles y escapes `\\` dentro de la cadena
- Palabras reservadas y operadores según las tablas anteriores
- Comentarios con `#`

El lexer usa **orden fijo** de patrones: el primer `match` desde la posición actual gana (importante para `**` vs `*`, `==` vs `=`, etc.).

## Lexemas no válidos o tratamiento especial

| Caso | Comportamiento |
|------|----------------|
| Carácter suelto no reconocido (ej. `@`) | Se avanza 1 posición **sin** token ni mensaje en la pestaña Tokens |
| `3,14` (coma decimal) | Patrón `ERROR_NUMERO`; no aparece en la lista de tokens |
| `pedir`, `lanzar` como sentencia | Token válido; parser rechaza la sentencia |
| Identificador igual a palabra clave | La palabra clave tiene prioridad en el regex |

## Expresiones regulares principales (lexer)

Definidas en la lista global `tokens` de `analizador_sintactico_codex_final.py`:

| Patrón | Regex (resumen) |
|--------|-----------------|
| Espacio | `\s+` |
| Error numérico | `\d+,\d+` |
| Tipo de dato | `\b(entero\|decimal\|...\|diccionario)\b` |
| Palabra clave | `\b(si\|sino\|...\|en)\b` (incluye `hacer mientras`) |
| Booleano | `\b(verdadero\|falso)\b` |
| Operador aritmético | `(\*\*\|\*\|\+|\-|\/|\%)` |
| Comparación | `(==\|!=\|<=|>=|<|>)` |
| Asignación | `=` |
| Lógico | `(?<!\w)(y\|o\|no)(?!\w)` |
| Delimitador | `[\(\)\{\}\[\],;:]` |
| Número | `\b\d+(\.\d+)?\b` |
| Cadena | `"[^\n"\\]*(?:\\.[^\n"\\]*)*"` |
| Identificador | `[a-zA-Z_][a-zA-Z0-9_]*` |

## Ejemplos de código válido (léxico + parser)

**Declaración y salida:**

```text
entero x = 10
mostrar(x)
```

**Condicional:**

```text
entero a = 5
si a > 3:
    mostrar(a)
```

**Ciclo `para` con `rango` (parsea; evaluación limitada):**

```text
para i en rango(1, 3):
    mostrar(i)
```

**Función (parsea; semántica/evaluación limitadas):**

```text
funcion doble(n: entero):
    retornar n * 2
```

## Ejemplos de código inválido o problemático

**Error sintáctico (falta `:`):**

```text
entero a = 10
si a > 5
    mostrar(a)
```

**Error semántico (tipos incompatibles):**

```text
entero a = 10
a = "hola"
```

**Solo léxico — error al parsear:**

```text
pedir(5)
```

**Carácter inválido (léxico silencioso):**

```text
entero x = @
```

**Número con coma (no token útil en GUI):**

```text
entero x = 3,14
```
