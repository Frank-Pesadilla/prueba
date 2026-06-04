# Mapa del código — LexiK

Referencia técnica por **fases del compilador**.  
Mini-lenguaje **Codex** · entorno **LexiK** · Python 3 + Tkinter.

*Líneas aproximadas en `analizador_sintactico_codex_final.py` (archivo principal).*

---

## 1. Fase léxica

| Parte | Archivo | Clase / función | Qué hace | Explicación oral |
|-------|---------|-----------------|----------|------------------|
| Definición de tokens | `analizador_sintactico_codex_final.py` | Lista `tokens` (~l.6–20) | Pares (nombre, regex) en orden fijo | “Definimos el vocabulario: tipos, palabras clave, operadores” |
| Clase Token | mismo | `Token` (~l.22) | `tipo`, `valor`, `linea`, `columna` | “Cada lexema lleva posición para errores” |
| Tokenizar | mismo | `tokenizar(codigo)` (~l.717) | Recorre líneas, aplica regex, ignora `#` | “Primera pasada: de texto a lista de tokens” |

**Notas:** `ESPACIO` y `ERROR_NUMERO` no se muestran en la GUI. Caracteres no reconocidos se saltan sin token de error.

---

## 2. Fase sintáctica

| Parte | Archivo | Clase / función | Qué hace | Explicación oral |
|-------|---------|-----------------|----------|------------------|
| Parser | `analizador_sintactico_codex_final.py` | `AnalizadorSintactico` (~l.32) | Parser descendente recursivo | “Construye el AST según la gramática” |
| Programa | mismo | `programa()` (~l.76) | `{ "tipo": "programa", "sentencias": [...] }` | “Raíz: secuencia de sentencias” |
| Sentencia | mismo | `sentencia()` (~l.91) | Despacha por token actual | “Elige regla: declaración, si, mostrar…” |
| Declaración | mismo | `declaracion()` (~l.117) | `tipo id [= expr]` | “Nodo de declaración de variable” |
| Asignación | mismo | `asignacion()` (~l.150) | `id = expr` | “Nodo de asignación” |
| Asignación o llamada | mismo | `asignacion_o_llamada()` (~l.139) | Lookahead `=` o `(` | “Distingue asignar de llamar función” |
| Expresión | mismo | `expresion()` → `expresion_logica()` … `factor()` (~l.170+) | Precedencia operadores | “Árbol de expresiones por niveles” |
| Bloque | mismo | `bloque()`, `programa_bloque()` | Una sentencia o `{ ... }` | “Cuerpo de si, mientras, etc.” |
| Control | mismo | `condicional_si()`, `ciclo_mientras()`, … | Nodos `si`, `mientras`, `para`… | “Estructuras de control en el AST” |
| Error sintáctico | mismo | `error(mensaje)` (~l.39) | Acumula en `errores_sintacticos` | “Mensaje con línea y columna” |
| Coincidir | mismo | `coincidir()`, `coincidir_valor()` | Consume token esperado | “Mecanismo clásico del parser” |

**AST:** diccionarios anidados con clave `"tipo"`, no objetos de clases separadas.

---

## 3. Fase semántica

| Parte | Archivo | Clase / función | Qué hace | Explicación oral |
|-------|---------|-----------------|----------|------------------|
| Analizador | `analizador_semantico.py` | `AnalizadorSemantico` | Recorre AST del programa | “Segunda pasada: reglas de tipos y símbolos” |
| Entrada | mismo | `analizar()` | Itera `sentencias` del programa | “Punto de entrada semántico” |
| Tabla de símbolos | mismo | `self.tabla_simbolos` en `__init__` | `nombre → tipo_declarado` | “Registro de variables declaradas” |
| Declaración | mismo | `analizar_declaracion()` | Redeclaración; tipo de init | “Al declarar, validamos y registramos” |
| Asignación | mismo | `analizar_asignacion()` | No declarada; compatibilidad | “Al asignar, la variable debe existir y coincidir el tipo” |
| Recorrido | mismo | `analizar_si()`, `analizar_mientras()`, … | Analiza cuerpos y expresiones | “También revisamos bloques internos” |
| Inferencia | mismo | `obtener_tipo_expresion()` | Literales, ids, binarias | “Deducimos tipo de la expresión derecha” |
| Compatibilidad | mismo | `tipos_compatibles()` | Igualdad; `entero`→`decimal` | “Promoción mínima permitida” |
| Expresiones | mismo | `analizar_expresion()` | Recursión en binarias/unarias | “Recorremos el árbol de expresiones” |

**Limitación:** un solo ámbito global; funciones con `pass` en `definicion_funcion`; no exige `booleano` en condiciones.

---

## 4. Fase de evaluación (interpretación)

| Parte | Archivo | Clase / función | Qué hace | Explicación oral |
|-------|---------|-----------------|----------|------------------|
| Evaluador | `evaluador.py` | `Evaluador` | Interpreta AST | “Simula ejecución, no genera .exe” |
| Ejecutar | mismo | `ejecutar()` | Recorre sentencias del programa | “Punto de entrada del intérprete” |
| Sentencias | mismo | `ejecutar_sentencia()` | `declaracion`, `asignacion`, `mostrar`, `si`, `mientras` | “Solo un subconjunto del AST” |
| Memoria | mismo | `self.memoria` | Valores en tiempo de ejecución | “Variables en RAM del intérprete” |
| Salida | mismo | `self.salida` | Strings de `mostrar` | “Lo que vemos en consola” |
| Mostrar | mismo | rama `mostrar` en `ejecutar_sentencia` | Evalúa expr y `append` | “Imprime resultado de expresión” |
| Si | mismo | rama `si` | Condición + bloques si/sino | “Ejecuta una rama según verdad” |
| Mientras | mismo | rama `mientras` | Bucle según condición | “Repite mientras la condición sea verdadera” |
| Expresiones | mismo | `evaluar_expresion()` | `+ - * /`, comparaciones, `y`, `o` | “Operaciones soportadas en la demo” |

**No ejecuta (o parcial):** `para`, funciones, `leer`, `según`, `%`, `**`, unario `no`.

---

## 5. Interfaz gráfica (orquestación)

| Parte | Archivo | Clase / función | Qué hace | Explicación oral |
|-------|---------|-----------------|----------|------------------|
| Lanzador | `lexik.py` | `main` | Importa `CodexEditor` y abre Tk | “Comando recomendado: `python lexik.py`” |
| Aplicación | `analizador_sintactico_codex_final.py` | `CodexEditor` (~l.749) | Ventana LexiK | “Módulo principal; une editor, pestañas y consola” |
| Pipeline | mismo | `analizar_codigo()` (~l.1089+) | tokenizar → parse → sem → eval | “Un botón ejecuta todas las fases” |
| Visualizar AST | mismo | `formatear_ast()` | Texto tipo árbol | “Mostramos el AST para la docente” |
| Ejemplos | mismo | `EJEMPLO_*`, `cargar_ejemplo()` | Carga código en editor | “Demos reproducibles” |
| Estado | mismo | `_actualizar_estado()` | Barra de estado | “Feedback: listo, errores, completado” |
| Resumen | mismo | `_actualizar_resumen()` | Contadores tokens/errores | “Resumen numérico post-análisis” |
| Bloqueo evaluación | mismo | condicional en `analizar_codigo()` | `if not syn and not sem: Evaluador` | “No interpretamos código inválido” |
| Secciones consola | mismo | `_consola_seccion()` | Separadores por fase | “Organizamos la salida sin cambiar la lógica” |

**Punto de bloqueo explícito (~l.1130+):**

```text
if not analizador.errores_sintacticos and not errores_semanticos:
    → Evaluador
elif errores_sintacticos:
    → "Evaluación omitida por errores sintácticos."
elif errores_semanticos:
    → "Evaluación omitida por errores semánticos."
```

---

## 6. Documentación

| Archivo | Contenido |
|---------|-----------|
| `README_LEXIK.md` | Identidad, ejecución, alcance |
| `LENGUAJE_CODEX.md` | Léxico, ejemplos válidos/inválidos |
| `GRAMATICA_BNF.md` | Gramática del parser |
| `SEMANTICA_Y_PRUEBAS.md` | Reglas y casos de prueba |
| `BITACORA_CAMBIOS.md` | Fases 0–13 del proyecto |
| `DEFENSA_FINAL_LEXIK.md` | Guion y preguntas para defensa |
| `GUIA_RAPIDA_DEMO.md` | Hoja rápida en vivo |

---

## Diagrama de dependencias entre archivos

```
lexik.py  →  importa analizador_sintactico_codex_final.CodexEditor

analizador_sintactico_codex_final.py
    ├── tokenizar, Token, AnalizadorSintactico  (léxico + sintaxis)
    └── CodexEditor.analizar_codigo()
            ├── import analizador_semantico → AnalizadorSemantico
            └── import evaluador → Evaluador (condicional)

analizador_semantico.py   (solo AST, sin GUI)
evaluador.py              (solo AST, sin GUI)
```

---

## Alcance honesto

LexiK **integra** léxico, parser, semántica básica y evaluación parcial en un solo flujo visual. **No** reemplaza las fases de optimización, generación de código ni enlazado de un compilador completo.
