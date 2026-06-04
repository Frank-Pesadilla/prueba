# Guía rápida de demo — LexiK

Hoja para tener abierta durante la exposición. **No requiere modificar código.**

---

## Comando de ejecución

```powershell
cd "c:\Users\franc\prueba\Proyecto final CODEX"
python lexik.py
```

*Legacy (misma app):* `python analizador_sintactico_codex_final.py`

---

## Antes de empezar (30 s)

1. Cerrar otras ventanas que distraigan.
2. Verificar que la ventana dice **LexiK** y muestra la etiqueta de **flujo**.
3. Estado inicial: **Estado: listo**.

**Frase de apertura:**  
“LexiK analiza código Codex en cuatro fases: léxico, sintáctico, semántico y evaluación.”

---

## Secuencia de botones

| Orden | Botón | Luego | Qué debe verse |
|-------|-------|-------|----------------|
| 1 | **Ejemplo avanzado** | — | Código del `mientras` en el editor; estado *ejemplo avanzado cargado* |
| 2 | **Ejecutar análisis** | — | Tokens, AST, fases OK, salida **6**, resumen con contadores |
| 3 | **Cargar error sintáctico** | **Ejecutar análisis** | Error `Se esperaba ':'`; evaluación omitida |
| 4 | **Cargar error semántico** | **Ejecutar análisis** | Error `total` no declarada; sin salida |
| 5 | *(opcional)* **Cargar ejemplo válido** | **Ejecutar análisis** | Salida **15** y **1** (respaldo si piden “algo simple”) |
| 6 | **Limpiar editor** | — | Editor vacío; resumen borrado; estado *listo* |

---

## Qué decir en cada caso

### Ejemplo avanzado → salida 6

- “Declaramos `contador` y `suma`, repetimos mientras `contador > 0` y acumulamos.”
- “La salida **6** es 3+2+1; usamos llaves porque el cuerpo del `mientras` tiene dos sentencias.”

### Error sintáctico

- “Falta `:` después de `si saldo >= retiro`; el parser lo marca antes del `{`.”
- “Por eso no ejecutamos: primero sintaxis, luego semántica, al final evaluación.”

### Error semántico

- “`total` no fue declarada con `entero`, `decimal`, etc.; no está en la tabla de símbolos.”
- “La sintaxis está bien; falla la fase semántica.”

### Ejemplo válido básico (respaldo)

- “Programa simple: suma, condicional `si`/`sino`, salidas **15** y **1**.”

---

## Archivos para abrir si pide código

| Pregunta de la docente | Archivo | Ir aproximadamente |
|------------------------|---------|-------------------|
| Léxico / tokens | `analizador_sintactico_codex_final.py` | `tokens`, `tokenizar()` |
| Parser / AST | mismo | `AnalizadorSintactico`, `programa()` |
| Tabla de símbolos | `analizador_semantico.py` | `tabla_simbolos`, `analizar_asignacion()` |
| Evaluador | `evaluador.py` | `ejecutar()`, `mostrar` |
| Pipeline GUI | `analizador_sintactico_codex_final.py` | `analizar_codigo()` |
| Qué cambié | `docs/BITACORA_CAMBIOS.md` | Fases 1–11 |
| Gramática | `docs/GRAMATICA_BNF.md` | — |

---

## Frases de emergencia

| Situación | Qué decir |
|-----------|-----------|
| La ventana no abre | “Verifico Python 3.11 y Tkinter; ejecuto desde la carpeta del proyecto.” |
| Salida distinta a 6 | “Reviso que sea el ejemplo avanzado con llaves; vuelvo a cargar con el botón.” |
| Muchos errores en cascada | “El parser recupera avanzando tokens; recargo el ejemplo con el botón dedicado.” |
| Pregunta sobre `para`/funciones | “El parser los reconoce en el AST, pero la evaluación de esta versión es parcial; no los demuestro en vivo.” |
| ¿Compilador completo? | “Es un laboratorio educativo: demuestra fases, no genera código máquina.” |
| ¿Desde cero? | “Partí de base Codex funcional; estabilicé, personalicé LexiK y documenté en la bitácora.” |

---

## Checklist final (1 min antes)

- [ ] Aplicación abierta y estable  
- [ ] `GUIA_RAPIDA_DEMO.md` o `DEFENSA_FINAL_LEXIK.md` visible  
- [ ] Saber ubicar `analizar_codigo()` y `tabla_simbolos`  
- [ ] No usar identificador `y` en código escrito en vivo  

---

## Documento completo

Detalle, guion y preguntas: **`DEFENSA_FINAL_LEXIK.md`**
