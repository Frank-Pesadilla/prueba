# Gramática BNF — Lenguaje Codex

Gramática derivada de los comentarios y métodos de `AnalizadorSintactico` en `analizador_sintactico_codex_final.py`. Describe lo que el **parser implementa**, no un lenguaje ideal completo.

**Convenciones:** no terminales entre `< >`; terminales entre comillas; `ε` = cadena vacía.

**Precedencia de expresiones (implementada por niveles):**

1. `expresion` → `expresion_logica`
2. `expresion_logica` → `expresion_comparacion` con `y` | `o` a la izquierda repetida
3. `expresion_comparacion` → `expresion_aritmetica` con operadores `==`, `!=`, `<=`, `>=`, `<`, `>`
4. `expresion_aritmetica` → `termino` con `+` | `-`
5. `termino` → `factor` con `*`, `/`, `%`, `**`
6. `factor` → unario `no`, paréntesis, o `valor`

---

## Programa y bloques

```bnf
<programa>          ::= { <sentencia> }

<bloque>            ::= <sentencia>
                      | "{" <bloque_sentencias> "}"

<bloque_sentencias> ::= { <sentencia> }
```

*En código, un bloque de una sentencia se representa en el AST como `{ "tipo": "bloque", "sentencias": [ ... ] }`.*

---

## Sentencias

```bnf
<sentencia>         ::= <declaracion>
                      | <asignacion>
                      | <llamada_funcion>
                      | <estructura_control>
                      | <definicion_funcion>
                      | <entrada_salida>
                      | <manejo_excepciones>
                      | <retorno>
```

**No son `<sentencia>` válidas (aunque el léxico las reconozca):** `pedir(...)`, `lanzar ...` → el parser reporta *Sentencia inválida*.

---

## Declaraciones y asignaciones

```bnf
<declaracion>       ::= <tipo_dato> <identificador>
                      | <tipo_dato> <identificador> "=" <expresion>

<asignacion>        ::= <identificador> "=" <expresion>

<tipo_dato>         ::= "entero" | "decimal" | "texto" | "booleano" | "caracter"
                      | "arreglo" | "lista" | "diccionario"
```

*Si un identificador va seguido de `=`, se trata como asignación; si va seguido de `(`, como llamada a función.*

---

## Entrada y salida

```bnf
<entrada_salida>    ::= <entrada> | <salida>

<entrada>           ::= "leer" "(" <identificador> ")"

<salida>            ::= "mostrar" "(" <expresion> ")"
```

---

## Estructuras de control

```bnf
<estructura_control> ::= <condicional_si>
                       | <condicional_segun>
                       | <ciclo_mientras>
                       | <ciclo_para>
                       | <ciclo_hacer_mientras>

<condicional_si>    ::= "si" <expresion> ":" <bloque> [ <sino_opcional> ]

<sino_opcional>     ::= "sino" ":" <bloque>

<condicional_segun> ::= "según" <expresion> ":" { <caso> } [ <defecto_opcional> ]

<caso>              ::= "caso" <expresion> ":" <bloque>

<defecto_opcional>  ::= "defecto" ":" <bloque>

<ciclo_mientras>    ::= "mientras" <expresion> ":" <bloque>

<ciclo_para>        ::= "para" <identificador> "en" <rango> ":" <bloque>

<rango>             ::= <expresion>
                      | "rango" "(" <expresion> ")"
                      | "rango" "(" <expresion> "," <expresion> ")"
                      | "rango" "(" <expresion> "," <expresion> "," <expresion> ")"

<ciclo_hacer_mientras> ::= "hacer mientras" <expresion> ":" <bloque>
```

---

## Funciones

```bnf
<definicion_funcion> ::= "funcion" <identificador> "(" [ <parametros> ] ")" ":" <bloque>

<parametros>        ::= <parametro> { "," <parametro> }

<parametro>         ::= <identificador> [ ":" <tipo_dato> ]

<llamada_funcion>   ::= <identificador> "(" [ <argumentos> ] ")"

<argumentos>        ::= <expresion> { "," <expresion> }
```

---

## Excepciones y retorno

```bnf
<manejo_excepciones> ::= "intentar" ":" <bloque> "capturar" <identificador> ":" <bloque>

<retorno>           ::= "retornar" [ <expresion> ]
```

---

## Expresiones, operadores y valores

```bnf
<expresion>         ::= <expresion_logica>

<expresion_logica>  ::= <expresion_comparacion> { ( "y" | "o" ) <expresion_comparacion> }

<expresion_comparacion> ::= <expresion_aritmetica> { <operador_comparacion> <expresion_aritmetica> }

<operador_comparacion> ::= "==" | "!=" | "<=" | ">=" | "<" | ">"

<expresion_aritmetica> ::= <termino> { ( "+" | "-" ) <termino> }

<termino>           ::= <factor> { ( "*" | "/" | "%" | "**" ) <factor> }

<factor>            ::= "no" <factor>
                      | "(" <expresion> ")"
                      | <valor>

<valor>             ::= <numero> | <cadena> | <booleano> | <arreglo> | <identificador> | <llamada_funcion>

<arreglo>           ::= "[" [ <elementos> ] "]"

<elementos>         ::= <expresion> { "," <expresion> }
```

**Operadores aritméticos en terminales:** `"+"`, `"-"`, `"*"`, `"/"`, `"%"`, `"**"`.

**Operadores lógicos:** `"y"`, `"o"`, `"no"` (unario en `factor`).

---

## Símbolos léxicos auxiliares

```bnf
<identificador>     ::= letra ( letra | dígito | "_" )*

<numero>            ::= dígitos | dígitos "." dígitos

<cadena>            ::= "..."   /* comillas dobles */

<booleano>          ::= "verdadero" | "falso"
```

---

## Cobertura del parser vs. otras fases

| Estructura | ¿Parser (AST)? | ¿Semántica? | ¿Evaluador? |
|------------|----------------|-------------|-------------|
| `declaracion`, `asignacion` | Sí | Parcial | Sí |
| `mostrar` | Sí | Recorre expr. | Sí |
| `leer` | Sí | No específica | No |
| `si` / `sino` | Sí | Recorre bloques | Sí |
| `mientras` | Sí | Recorre bloques | Sí |
| `para`, `rango` | Sí | Recorre rango/bloque | No |
| `según`, `caso`, `defecto` | Sí | No | No |
| `funcion`, `retornar` | Sí | `pass` en función | No |
| `intentar` / `capturar` | Sí | No | No |
| `llamada_funcion` | Sí | Limitada | No |
| `pedir`, `lanzar` | **No** | — | — |

---

## Notas académicas

- El parser usa **recuperación simple**: si una sentencia falla, avanza un token para evitar ciclo infinito; puede generarse un AST **parcial**.
- Los comentarios `# ...` se eliminan en la fase léxica (no aparecen en el flujo del parser).
- Esta BNF refleja el diseño del proyecto; no debe presentarse como estándar formal completo del lenguaje Codex.
