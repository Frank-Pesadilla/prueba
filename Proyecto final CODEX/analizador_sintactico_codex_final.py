import re
import tkinter as tk
from tkinter import ttk, scrolledtext, font

# Tokens del analizador léxico
tokens = [
    ('ESPACIO', r'\s+'),
    ('ERROR_NUMERO', r'\d+,\d+'),
    ('TIPO_DATO', r'\b(entero|decimal|texto|booleano|caracter|arreglo|lista|diccionario)\b'),
    ('PALABRA_CLAVE', r'\b(si|sino|pedir|para|mientras|hacer mientras|funcion|retornar|leer|mostrar|intentar|capturar|lanzar|según|caso|defecto|rango|en)\b'),
    ('BOOLEANO', r'\b(verdadero|falso)\b'),
    ('OPERADOR_ARITMETICO', r'(\*\*|\*|\+|\-|\/|\%)'),
    ('OPERADOR_COMPARACION', r'(==|!=|<=|>=|<|>)'),
    ('ASIGNACION', r'='),
    ('OPERADOR_LOGICO', r'(?<!\w)(y|o|no)(?!\w)'),
    ('DELIMITADOR', r'[\(\)\{\}\[\],;:]'),
    ('NUMERO', r'\b\d+(\.\d+)?\b'),
    ('CADENA', r'"[^\n"\\]*(?:\\.[^\n"\\]*)*"'),
    ('IDENTIFICADOR', r'[a-zA-Z_][a-zA-Z0-9_]*'),
]

class Token:
    def __init__(self, tipo, valor, linea, columna):
        self.tipo = tipo
        self.valor = valor
        self.linea = linea
        self.columna = columna
    
    def __repr__(self):
        return f"Token({self.tipo}, '{self.valor}', {self.linea}:{self.columna})"

class AnalizadorSintactico:
    def __init__(self, tokens_lista):
        self.tokens = tokens_lista
        self.posicion = 0
        self.errores_sintacticos = []
        self.token_actual = self.tokens[0] if tokens_lista else None
    
    def error(self, mensaje):
        if self.token_actual:
            error_msg = f"Error sintáctico en línea {self.token_actual.linea}, columna {self.token_actual.columna}: {mensaje}"
        else:
            error_msg = f"Error sintáctico al final del archivo: {mensaje}"
        self.errores_sintacticos.append(error_msg)
        print(error_msg)
    
    def avanzar(self):
        if self.posicion < len(self.tokens) - 1:
            self.posicion += 1
            self.token_actual = self.tokens[self.posicion]
        else:
            self.token_actual = None
    
    def coincidir(self, tipo_esperado):
        if self.token_actual and self.token_actual.tipo == tipo_esperado:
            token = self.token_actual
            self.avanzar()
            return token
        else:
            expected = tipo_esperado
            actual = self.token_actual.tipo if self.token_actual else "EOF"
            self.error(f"Se esperaba {expected}, se encontró {actual}")
            return None
    
    def coincidir_valor(self, valor_esperado):
        if self.token_actual and self.token_actual.valor == valor_esperado:
            token = self.token_actual
            self.avanzar()
            return token
        else:
            actual = self.token_actual.valor if self.token_actual else "EOF"
            self.error(f"Se esperaba '{valor_esperado}', se encontró '{actual}'")
            return None
    
    # <programa> ::= <sentencia> | <sentencia> <programa>
    def programa(self):
        nodo = {"tipo": "programa", "sentencias": []}
        
        while self.token_actual:
            sentencia = self.sentencia()
            if sentencia:
                nodo["sentencias"].append(sentencia)
            else:
                # Si no se puede parsear una sentencia, avanzar para evitar bucle infinito
                if self.token_actual:
                    self.avanzar()
        
        return nodo
    
    # <sentencia> ::= <declaracion> | <asignacion> | <estructura_control> | <llamada_funcion> | <definicion_funcion> | <entrada_salida> | <manejo_excepciones>
    def sentencia(self):
        if not self.token_actual:
            return None
            
        # Verificar tipo de sentencia basado en el token actual
        if self.token_actual.tipo == 'TIPO_DATO':
            return self.declaracion()
        elif self.token_actual.tipo == 'IDENTIFICADOR':
            # Podría ser asignación o llamada a función
            return self.asignacion_o_llamada()
        elif self.token_actual.tipo == 'PALABRA_CLAVE':
            if self.token_actual.valor in ['si', 'según', 'mientras', 'para', 'hacer mientras']:
                return self.estructura_control()
            elif self.token_actual.valor == 'funcion':
                return self.definicion_funcion()
            elif self.token_actual.valor in ['leer', 'mostrar']:
                return self.entrada_salida()
            elif self.token_actual.valor == 'intentar':
                return self.manejo_excepciones()
            elif self.token_actual.valor == 'retornar':
                return self.retorno()
        
        self.error(f"Sentencia inválida que comienza con {self.token_actual.tipo}")
        return None
    
    # <declaracion> ::= <tipo_dato> <identificador> | <tipo_dato> <identificador> "=" <expresion>
    def declaracion(self):
        nodo = {"tipo": "declaracion"}
        
        tipo = self.coincidir('TIPO_DATO')
        if not tipo:
            return None
        nodo["tipo_dato"] = tipo.valor
        
        identificador = self.coincidir('IDENTIFICADOR')
        if not identificador:
            return None
        nodo["identificador"] = identificador.valor
        
        # Verificar si hay inicialización
        if self.token_actual and self.token_actual.tipo == 'ASIGNACION':
            self.avanzar()
            expresion = self.expresion()
            if expresion:
                nodo["inicializacion"] = expresion
        
        return nodo
    
    def asignacion_o_llamada(self):
        # Mirar hacia adelante para decidir
        pos_temp = self.posicion + 1
        if pos_temp < len(self.tokens) and self.tokens[pos_temp].tipo == 'ASIGNACION':
            return self.asignacion()
        elif pos_temp < len(self.tokens) and self.tokens[pos_temp].valor == '(':
            return self.llamada_funcion()
        else:
            return self.asignacion()  # Por defecto intentar asignación
    
    # <asignacion> ::= <identificador> "=" <expresion>
    def asignacion(self):
        nodo = {"tipo": "asignacion"}

        identificador = self.coincidir('IDENTIFICADOR')
        if not identificador:
            return None

        nodo["identificador"] = {"valor": identificador.valor}

        asignacion_token = self.coincidir('ASIGNACION')
        if asignacion_token:
            nodo["asignacion"] = asignacion_token.valor

        expresion = self.expresion()
        if expresion:
            nodo["expresion"] = expresion

        return nodo
    
    # <expresion> ::= <valor> | <expresion> <operador> <expresion> | "(" <expresion> ")"
    def expresion(self):
        return self.expresion_logica()
    
    def expresion_logica(self):
        nodo = self.expresion_comparacion()
        
        while (self.token_actual and self.token_actual.tipo == 'OPERADOR_LOGICO' and 
               self.token_actual.valor in ['y', 'o']):
            operador = self.token_actual.valor
            self.avanzar()
            derecha = self.expresion_comparacion()
            nodo = {"tipo": "expresion_binaria", "operador": operador, "izquierda": nodo, "derecha": derecha}
        
        return nodo
    
    def expresion_comparacion(self):
        nodo = self.expresion_aritmetica()
        
        while self.token_actual and self.token_actual.tipo == 'OPERADOR_COMPARACION':
            operador = self.token_actual.valor
            self.avanzar()
            derecha = self.expresion_aritmetica()
            nodo = {"tipo": "expresion_binaria", "operador": operador, "izquierda": nodo, "derecha": derecha}
        
        return nodo
    
    def expresion_aritmetica(self):
        nodo = self.termino()
        
        while (self.token_actual and self.token_actual.tipo == 'OPERADOR_ARITMETICO' and 
               self.token_actual.valor in ['+', '-']):
            operador = self.token_actual.valor
            self.avanzar()
            derecha = self.termino()
            nodo = {"tipo": "expresion_binaria", "operador": operador, "izquierda": nodo, "derecha": derecha}
        
        return nodo
    
    def termino(self):
        nodo = self.factor()
        
        while (self.token_actual and self.token_actual.tipo == 'OPERADOR_ARITMETICO' and 
               self.token_actual.valor in ['*', '/', '%', '**']):
            operador = self.token_actual.valor
            self.avanzar()
            derecha = self.factor()
            nodo = {"tipo": "expresion_binaria", "operador": operador, "izquierda": nodo, "derecha": derecha}
        
        return nodo
    
    def factor(self):
        if not self.token_actual:
            return None
            
        # Operador unario "no"
        if self.token_actual.tipo == 'OPERADOR_LOGICO' and self.token_actual.valor == 'no':
            self.avanzar()
            operando = self.factor()
            return {"tipo": "expresion_unaria", "operador": "no", "operando": operando}
        
        # Paréntesis
        if self.token_actual.valor == '(':
            self.avanzar()
            expresion = self.expresion()
            self.coincidir_valor(')')
            return expresion
        
        return self.valor()
    
    # <valor> ::= <identificador> | <numero> | <cadena> | <booleano> | <arreglo> | <llamada_funcion>
    def valor(self):
        if not self.token_actual:
            return None

        if self.token_actual.tipo == 'NUMERO':
            valor_token = self.token_actual.valor
            self.avanzar()
            if '.' in valor_token:
                return {
                    "tipo": "valor",
                    "numero": {
                        "decimal": {
                            "valor": valor_token
                        }
                    }
                }
            else:
                return {
                    "tipo": "valor",
                    "numero": {
                        "entero": {
                            "valor": valor_token
                        }
                    }
                }

        elif self.token_actual.tipo == 'CADENA':
            valor = self.token_actual.valor
            self.avanzar()
            return {"tipo": "valor", "cadena": {"valor": valor}}

        elif self.token_actual.tipo == 'BOOLEANO':
            valor = self.token_actual.valor
            self.avanzar()
            return {"tipo": "valor", "booleano": {"valor": valor}}

        elif self.token_actual.valor == '[':
            arreglo = self.arreglo()
            return {"tipo": "valor", "arreglo": arreglo}

        elif self.token_actual.tipo == 'IDENTIFICADOR':
            if (self.posicion + 1 < len(self.tokens) and self.tokens[self.posicion + 1].valor == '('):
                llamada = self.llamada_funcion()
                return {"tipo": "valor", "llamada_funcion": llamada}
            else:
                valor = self.token_actual.valor
                self.avanzar()
                return {"tipo": "valor", "identificador": {"valor": valor}}

        self.error(f"Valor inválido: {self.token_actual.valor}")
        return None
            
        if self.token_actual.tipo == 'NUMERO':
            valor = self.token_actual.valor
            self.avanzar()
            return {"tipo": "numero", "valor": valor}
        
        elif self.token_actual.tipo == 'CADENA':
            valor = self.token_actual.valor
            self.avanzar()
            return {"tipo": "cadena", "valor": valor}
        
        elif self.token_actual.tipo == 'BOOLEANO':
            valor = self.token_actual.valor
            self.avanzar()
            return {"tipo": "booleano", "valor": valor}
        
        elif self.token_actual.valor == '[':
            return self.arreglo()
        
        elif self.token_actual.tipo == 'IDENTIFICADOR':
            # Verificar si es llamada a función o solo identificador
            if (self.posicion + 1 < len(self.tokens) and 
                self.tokens[self.posicion + 1].valor == '('):
                return self.llamada_funcion()
            else:
                valor = self.token_actual.valor
                self.avanzar()
                return {"tipo": "identificador", "valor": valor}
        
        self.error(f"Valor inválido: {self.token_actual.valor}")
        return None
    
    # <arreglo> ::= "[" <elementos> "]"
    def arreglo(self):
        nodo = {"tipo": "arreglo", "elementos": []}
        
        self.coincidir_valor('[')
        
        if self.token_actual and self.token_actual.valor != ']':
            elementos = self.elementos()
            if elementos:
                nodo["elementos"] = elementos
        
        self.coincidir_valor(']')
        return nodo
    
    # <elementos> ::= <expresion> | <expresion> "," <elementos>
    def elementos(self):
        elementos = []
        
        expresion = self.expresion()
        if expresion:
            elementos.append(expresion)
        
        while self.token_actual and self.token_actual.valor == ',':
            self.avanzar()
            expresion = self.expresion()
            if expresion:
                elementos.append(expresion)
        
        return elementos
    
    # <estructura_control> ::= <condicional> | <ciclo>
    def estructura_control(self):
        if self.token_actual.valor == 'si':
            return self.condicional_si()
        elif self.token_actual.valor == 'según':
            return self.condicional_segun()
        elif self.token_actual.valor == 'mientras':
            return self.ciclo_mientras()
        elif self.token_actual.valor == 'para':
            return self.ciclo_para()
        elif self.token_actual.valor == 'hacer mientras':
            return self.ciclo_hacer_mientras()
        
        return None
    
    # <si> ::= "si" <expresion> ":" <bloque> <sino>
    def condicional_si(self):
        nodo = {"tipo": "si"}

        self.coincidir_valor('si')
        condicion = self.expresion()
        if condicion:
            nodo["condicion"] = condicion

        self.coincidir_valor(':')

        bloque_si = self.bloque()
        if bloque_si:
            nodo["bloque_si"] = bloque_si

        if self.token_actual and self.token_actual.valor == 'sino':
            self.avanzar()
            self.coincidir_valor(':')
            bloque_sino = self.bloque()
            if bloque_sino:
                nodo["bloque_sino"] = bloque_sino

        return nodo
    
    # <segun> ::= "según" <expresion> ":" <casos> <defecto>
    def condicional_segun(self):
        nodo = {"tipo": "según", "casos": []}
        
        self.coincidir_valor('según')
        
        expresion = self.expresion()
        if expresion:
            nodo["expresion"] = expresion
        
        self.coincidir_valor(':')
        
        # Procesar casos
        while self.token_actual and self.token_actual.valor == 'caso':
            caso = self.caso()
            if caso:
                nodo["casos"].append(caso)
        
        # Procesar defecto
        if self.token_actual and self.token_actual.valor == 'defecto':
            self.avanzar()
            self.coincidir_valor(':')
            bloque_defecto = self.bloque()
            if bloque_defecto:
                nodo["defecto"] = bloque_defecto
        
        return nodo
    
    # <caso> ::= "caso" <expresion> ":" <bloque>
    def caso(self):
        nodo = {"tipo": "caso"}
        
        self.coincidir_valor('caso')
        
        expresion = self.expresion()
        if expresion:
            nodo["valor"] = expresion
        
        self.coincidir_valor(':')
        
        bloque = self.bloque()
        if bloque:
            nodo["bloque"] = bloque
        
        return nodo
    
    # <mientras> ::= "mientras" <expresion> ":" <bloque>
    def ciclo_mientras(self):
        nodo = {"tipo": "mientras"}

        self.coincidir_valor('mientras')
        condicion = self.expresion()
        if condicion:
            nodo["condicion"] = condicion

        self.coincidir_valor(':')
        bloque = self.bloque()
        if bloque:
            nodo["bloque"] = bloque

        return nodo
    
    # <para> ::= "para" <identificador> "en" <rango> ":" <bloque>
    def ciclo_para(self):
        nodo = {"tipo": "para"}

        self.coincidir_valor('para')
        variable = self.coincidir('IDENTIFICADOR')
        if variable:
            nodo["identificador"] = {"valor": variable.valor}

        self.coincidir_valor('en')
        rango = self.rango()
        if rango:
            nodo["rango"] = rango

        self.coincidir_valor(':')
        bloque = self.bloque()
        if bloque:
            nodo["bloque"] = bloque

        return nodo
    
    # <rango> ::= <expresion> | "rango" "(" <expresion> ")" | "rango" "(" <expresion> "," <expresion> ")" | "rango" "(" <expresion> "," <expresion> "," <expresion> ")"
    def rango(self):
        if self.token_actual and self.token_actual.valor == 'rango':
            nodo = {"tipo": "rango"}
            self.avanzar()
            self.coincidir_valor('(')
            
            inicio = self.expresion()
            if inicio:
                nodo["inicio"] = inicio
            
            if self.token_actual and self.token_actual.valor == ',':
                self.avanzar()
                fin = self.expresion()
                if fin:
                    nodo["fin"] = fin
                
                if self.token_actual and self.token_actual.valor == ',':
                    self.avanzar()
                    paso = self.expresion()
                    if paso:
                        nodo["paso"] = paso
            
            self.coincidir_valor(')')
            return nodo
        else:
            # Es una expresión simple
            return self.expresion()
    
    # <hacer_mientras> ::= "hacer mientras" <expresion> ":" <bloque>
    def ciclo_hacer_mientras(self):
        nodo = {"tipo": "hacer_mientras"}
        
        self.coincidir_valor('hacer mientras')
        
        condicion = self.expresion()
        if condicion:
            nodo["condicion"] = condicion
        
        self.coincidir_valor(':')
        
        bloque = self.bloque()
        if bloque:
            nodo["bloque"] = bloque
        
        return nodo
    
    # <bloque> ::= <sentencia> | "{" <programa> "}"
    def bloque(self):
        if self.token_actual and self.token_actual.valor == '{':
            self.avanzar()
            programa = self.programa_bloque()
            self.coincidir_valor('}')
            return programa
        else:
            # Bloque de una sola sentencia
            sentencia = self.sentencia()
            return {"tipo": "bloque", "sentencias": [sentencia] if sentencia else []}
    
    def programa_bloque(self):
        nodo = {"tipo": "bloque", "sentencias": []}
        
        while self.token_actual and self.token_actual.valor != '}':
            sentencia = self.sentencia()
            if sentencia:
                nodo["sentencias"].append(sentencia)
            else:
                if self.token_actual:
                    self.avanzar()
        
        return nodo
    
    # <definicion_funcion> ::= "funcion" <identificador> "(" <parametros> ")" ":" <bloque>
    def definicion_funcion(self):
        nodo = {"tipo": "definicion_funcion"}

        self.coincidir_valor('funcion')

        identificador = self.coincidir('IDENTIFICADOR')
        if identificador:
            nodo["identificador"] = {"valor": identificador.valor}

        self.coincidir_valor('(')
        parametros = self.parametros()
        nodo["parametros"] = {"lista": parametros if parametros else []}
        self.coincidir_valor(')')

        self.coincidir_valor(':')

        bloque = self.bloque()
        if bloque:
            nodo["bloque"] = bloque

        return nodo
    
    # <parametros> ::= <parametro> | <parametro> "," <parametros> | ε
    def parametros(self):
        parametros = []
        
        if self.token_actual and self.token_actual.tipo == 'IDENTIFICADOR':
            parametro = self.parametro()
            if parametro:
                parametros.append(parametro)
            
            while self.token_actual and self.token_actual.valor == ',':
                self.avanzar()
                parametro = self.parametro()
                if parametro:
                    parametros.append(parametro)
        
        return parametros
    
    # <parametro> ::= <identificador> | <identificador> ":" <tipo_dato>
    def parametro(self):
        if self.token_actual and self.token_actual.tipo == 'IDENTIFICADOR':
            nodo = {"tipo": "parametro"}
            identificador = self.token_actual.valor
            self.avanzar()
            nodo["nombre"] = identificador
            
            # Verificar si tiene tipo
            if self.token_actual and self.token_actual.valor == ':':
                self.avanzar()
                tipo = self.coincidir('TIPO_DATO')
                if tipo:
                    nodo["tipo_dato"] = tipo.valor
            
            return nodo
        
        return None
    
    # <llamada_funcion> ::= <identificador> "(" <argumentos> ")"
    def llamada_funcion(self):
        nodo = {"tipo": "llamada_funcion"}

        identificador = self.coincidir('IDENTIFICADOR')
        if identificador:
            nodo["identificador"] = {"valor": identificador.valor}

        self.coincidir_valor('(')

        argumentos = self.argumentos()
        nodo["argumentos"] = {"lista": argumentos if argumentos else []}

        self.coincidir_valor(')')

        return nodo
    
    # <argumentos> ::= <expresion> | <expresion> "," <argumentos> | ε
    def argumentos(self):
        argumentos = []
        
        if (self.token_actual and self.token_actual.valor != ')'):
            expresion = self.expresion()
            if expresion:
                argumentos.append(expresion)
            
            while self.token_actual and self.token_actual.valor == ',':
                self.avanzar()
                expresion = self.expresion()
                if expresion:
                    argumentos.append(expresion)
        
        return argumentos
    
    # <entrada_salida> ::= <entrada> | <salida>
    def entrada_salida(self):
        if self.token_actual.valor == 'leer':
            return self.entrada()
        elif self.token_actual.valor == 'mostrar':
            return self.salida()
        return None
    
    # <entrada> ::= "leer" "(" <identificador> ")"
    def entrada(self):
        nodo = {"tipo": "leer"}
        
        self.coincidir_valor('leer')
        self.coincidir_valor('(')
        
        identificador = self.coincidir('IDENTIFICADOR')
        if identificador:
            nodo["variable"] = identificador.valor
        
        self.coincidir_valor(')')
        
        return nodo
    
    # <salida> ::= "mostrar" "(" <expresion> ")"
    def salida(self):
        nodo = {"tipo": "mostrar"}
        
        self.coincidir_valor('mostrar')
        self.coincidir_valor('(')
        
        expresion = self.expresion()
        if expresion:
            nodo["expresion"] = expresion
        
        self.coincidir_valor(')')
        
        return nodo
    
    # <manejo_excepciones> ::= "intentar" ":" <bloque> "capturar" <identificador> ":" <bloque>
    def manejo_excepciones(self):
        nodo = {"tipo": "intentar_capturar"}
        
        self.coincidir_valor('intentar')
        self.coincidir_valor(':')
        
        bloque_intentar = self.bloque()
        if bloque_intentar:
            nodo["bloque_intentar"] = bloque_intentar
        
        self.coincidir_valor('capturar')
        
        identificador = self.coincidir('IDENTIFICADOR')
        if identificador:
            nodo["variable_excepcion"] = identificador.valor
        
        self.coincidir_valor(':')
        
        bloque_capturar = self.bloque()
        if bloque_capturar:
            nodo["bloque_capturar"] = bloque_capturar
        
        return nodo
    
    def retorno(self):
        nodo = {"tipo": "retornar"}
        
        self.coincidir_valor('retornar')
        
        if (self.token_actual and 
            self.token_actual.valor not in ['}', '\n'] and 
            self.token_actual.tipo != 'EOF'):
            expresion = self.expresion()
            if expresion:
                nodo["expresion"] = expresion
        
        return nodo

def tokenizar(codigo):
    """Convierte el código en una lista de tokens"""
    lineas = codigo.split('\n')
    lista_tokens = []
    
    for num_linea, linea in enumerate(lineas, start=1):
        pos = 0
        while pos < len(linea):
            # Saltar comentarios
            if linea[pos:pos+1] == '#':
                break
            
            token_encontrado = False
            for token_nombre, token_regex in tokens:
                regex = re.compile(token_regex)
                match = regex.match(linea, pos)
                if match:
                    valor = match.group()
                    
                    if token_nombre not in ['ESPACIO', 'ERROR_NUMERO']:
                        token = Token(token_nombre, valor, num_linea, pos + 1)
                        lista_tokens.append(token)
                    
                    pos = match.end()
                    token_encontrado = True
                    break
            
            if not token_encontrado:
                pos += 1
    
    return lista_tokens

class CodexEditor:
    EJEMPLO_VALIDO = """entero a = 10
entero b = 5
mostrar(a + b)
si a > b:
    mostrar(1)
sino:
    mostrar(0)"""

    EJEMPLO_SINTACTICO = """entero saldo = 100
entero retiro = 30

si saldo >= retiro
    {
        mostrar(saldo)
    }
sino:
    {
        mostrar(0)
    }"""

    EJEMPLO_SEMANTICO = """entero saldo = 100
total = saldo + 50
mostrar(total)"""

    EJEMPLO_AVANZADO = """entero contador = 3
entero suma = 0
mientras contador > 0:
    {
        suma = suma + contador
        contador = contador - 1
    }
mostrar(suma)"""

    TEXTO_INICIAL = """# Escriba código del mini-lenguaje o use los ejemplos de LexiK en la barra superior.
# Luego pulse «Ejecutar análisis».
entero x = 0
mostrar(x)
"""

    def __init__(self, root):
        self.COLORES = {
            "fondo_oscuro": "#1e293b",
            "fondo_panel": "#243447",
            "fondo_beige": "#334155",
            "fondo_editor": "#0f172a",
            "texto_principal": "#e2e8f0",
            "texto_secundario": "#94a3b8",
            "acento_verde": "#7dd3fc",
            "acento_azul": "#2563eb",
            "acento_azul_hover": "#3b82f6",
            "error": "#f87171",
            "exito": "#86efac",
            "borde": "#475569",
            "separador": "#64748b",
        }

        self.root = root
        self.root.title("LexiK - Laboratorio de Análisis Léxico, Sintáctico y Semántico")
        self.root.geometry("1500x880")
        self.root.minsize(1100, 700)
        self.root.configure(bg=self.COLORES["fondo_oscuro"])

        self.estilo = ttk.Style()
        self.estilo.theme_use('clam')
        self._configurar_estilos()

        self.font = font.Font(family='Consolas', size=11)
        self.font_ui = font.Font(family='Segoe UI', size=10)
        self.font_titulo = font.Font(family='Segoe UI', size=18, weight='bold')
        self.font_subtitulo = font.Font(family='Segoe UI', size=11)
        self.font_pequeno = font.Font(family='Segoe UI', size=9)
        self.font_fase = font.Font(family='Segoe UI', size=9, weight='bold')

        # --- Encabezado ---
        header = tk.Frame(self.root, bg=self.COLORES["fondo_oscuro"], padx=16)
        header.pack(fill=tk.X, side=tk.TOP, pady=(12, 8))
        tk.Label(
            header, text="LexiK", font=self.font_titulo,
            bg=self.COLORES["fondo_oscuro"], fg=self.COLORES["texto_principal"]
        ).pack(anchor='w')
        tk.Label(
            header,
            text="Laboratorio de Análisis Léxico, Sintáctico y Semántico",
            font=self.font_subtitulo, bg=self.COLORES["fondo_oscuro"],
            fg=self.COLORES["acento_verde"]
        ).pack(anchor='w', pady=(2, 0))
        tk.Label(
            header,
            text="Mini-lenguaje educativo en español para Compiladores",
            font=self.font_pequeno, bg=self.COLORES["fondo_oscuro"],
            fg=self.COLORES["texto_secundario"]
        ).pack(anchor='w', pady=(2, 0))
        tk.Frame(header, bg=self.COLORES["borde"], height=1).pack(fill=tk.X, pady=(10, 0))

        # --- Flujo del compilador ---
        flow_bar = tk.Frame(self.root, bg=self.COLORES["fondo_oscuro"], padx=12, pady=6)
        flow_bar.pack(fill=tk.X, side=tk.TOP)
        tk.Label(
            flow_bar,
            text="Flujo: Código fuente → Léxico → Sintáctico → Semántico → Evaluación",
            font=self.font_pequeno, bg=self.COLORES["fondo_oscuro"],
            fg=self.COLORES["acento_verde"]
        ).pack(side=tk.LEFT)
        self.resumen_label = tk.Label(
            flow_bar, text="",
            font=self.font_pequeno, bg=self.COLORES["fondo_oscuro"],
            fg=self.COLORES["texto_secundario"]
        )
        self.resumen_label.pack(side=tk.RIGHT)

        # --- Barra de herramientas ---
        toolbar = tk.Frame(self.root, bg=self.COLORES["fondo_panel"], padx=12, pady=10)
        toolbar.pack(fill=tk.X, side=tk.TOP)

        botones = [
            ("Ejecutar análisis", self.analizar_codigo, 'BotonPrimario.TButton'),
            ("Cargar ejemplo válido", lambda: self.cargar_ejemplo(self.EJEMPLO_VALIDO), 'Boton.TButton'),
            ("Ejemplo avanzado", self.cargar_ejemplo_avanzado, 'Boton.TButton'),
            ("Cargar error sintáctico", lambda: self.cargar_ejemplo(self.EJEMPLO_SINTACTICO), 'Boton.TButton'),
            ("Cargar error semántico", lambda: self.cargar_ejemplo(self.EJEMPLO_SEMANTICO), 'Boton.TButton'),
            ("Limpiar editor", self.limpiar_editor, 'Boton.TButton'),
        ]
        for texto, comando, estilo_btn in botones:
            ttk.Button(toolbar, text=texto, command=comando, style=estilo_btn).pack(
                side=tk.LEFT, padx=(0, 8), pady=2
            )

        self.estado_label = tk.Label(
            toolbar, text="Estado: listo",
            font=self.font_pequeno, bg=self.COLORES["fondo_panel"],
            fg=self.COLORES["texto_secundario"], padx=12
        )
        self.estado_label.pack(side=tk.RIGHT)

        # --- Zona principal (editor | resultados) ---
        self.main_frame = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        left_panel = ttk.Frame(self.main_frame, style='FondoEditor.TFrame', padding=(0, 0, 4, 0))
        self.main_frame.add(left_panel, weight=2)

        tk.Label(
            left_panel, text="Código fuente",
            font=self.font_pequeno, background=self.COLORES["fondo_editor"],
            foreground=self.COLORES["texto_secundario"]
        ).pack(anchor='w', padx=10, pady=(8, 4))

        editor_wrap = tk.Frame(left_panel, bg=self.COLORES["borde"], padx=1, pady=1)
        editor_wrap.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        editor_inner = tk.Frame(editor_wrap, bg=self.COLORES["fondo_editor"])
        editor_inner.pack(fill=tk.BOTH, expand=True)

        self.line_numbers = tk.Text(
            editor_inner, width=4, padx=8, pady=10,
            font=self.font, bg=self.COLORES["fondo_editor"],
            fg=self.COLORES["texto_secundario"], state='disabled',
            wrap=tk.NONE, borderwidth=0, highlightthickness=0
        )
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)

        self.editor = scrolledtext.ScrolledText(
            editor_inner, wrap=tk.NONE, font=self.font,
            padx=12, pady=10, undo=True,
            bg=self.COLORES["fondo_editor"],
            fg=self.COLORES["texto_principal"],
            insertbackground=self.COLORES["acento_verde"],
            selectbackground=self.COLORES["acento_azul"],
            relief=tk.FLAT, borderwidth=0, highlightthickness=0
        )
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.editor.insert('1.0', self.TEXTO_INICIAL)

        right_panel = ttk.Frame(self.main_frame, style='FondoOscuro.TFrame', padding=(4, 0, 0, 0))
        self.main_frame.add(right_panel, weight=3)

        self.right_split = ttk.PanedWindow(right_panel, orient=tk.VERTICAL)
        self.right_split.pack(fill=tk.BOTH, expand=True)

        notebook_wrap = ttk.Frame(self.right_split, style='FondoOscuro.TFrame')
        self.right_split.add(notebook_wrap, weight=3)

        self.notebook = ttk.Notebook(notebook_wrap, style='Notebook.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        token_frame = ttk.Frame(self.notebook, style='FondoPanel.TFrame', padding=4)
        self.notebook.add(token_frame, text='  Análisis léxico  ')

        self.token_panel = ttk.Treeview(
            token_frame, columns=('No', 'Token', 'Tipo'), style='Treeview.Treeview', show='headings'
        )
        self.token_panel.heading('No', text='#')
        self.token_panel.heading('Token', text='Lexema')
        self.token_panel.heading('Tipo', text='Categoría')
        self.token_panel.column('No', width=45, anchor='center', minwidth=40)
        self.token_panel.column('Token', width=180, anchor='w', minwidth=80)
        self.token_panel.column('Tipo', width=140, anchor='w', minwidth=80)
        self.token_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_token = ttk.Scrollbar(token_frame, orient='vertical', command=self.token_panel.yview)
        scroll_token.pack(side=tk.RIGHT, fill=tk.Y)
        self.token_panel.configure(yscrollcommand=scroll_token.set)

        tree_frame = ttk.Frame(self.notebook, style='FondoPanel.TFrame', padding=4)
        self.notebook.add(tree_frame, text='  AST sintáctico  ')

        self.tree_panel = scrolledtext.ScrolledText(
            tree_frame, wrap=tk.NONE, font=self.font,
            padx=10, pady=10, bg=self.COLORES["fondo_editor"],
            fg=self.COLORES["acento_verde"], insertbackground=self.COLORES["acento_verde"],
            relief=tk.FLAT, borderwidth=0
        )
        self.tree_panel.pack(fill=tk.BOTH, expand=True)

        console_wrap = ttk.Frame(self.right_split, style='FondoOscuro.TFrame')
        self.right_split.add(console_wrap, weight=2)

        console_header = tk.Frame(console_wrap, bg=self.COLORES["fondo_oscuro"])
        console_header.pack(fill=tk.X, padx=8, pady=(6, 2))
        tk.Label(
            console_header, text="Resultado del análisis",
            font=self.font_subtitulo, bg=self.COLORES["fondo_oscuro"],
            fg=self.COLORES["texto_principal"]
        ).pack(side=tk.LEFT)

        console_border = tk.Frame(console_wrap, bg=self.COLORES["borde"], padx=1, pady=1)
        console_border.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        self.console = scrolledtext.ScrolledText(
            console_border, wrap=tk.WORD, font=self.font_ui,
            padx=12, pady=10, height=10,
            bg=self.COLORES["fondo_editor"], fg=self.COLORES["texto_principal"],
            insertbackground=self.COLORES["texto_principal"],
            relief=tk.FLAT, borderwidth=0, state='normal'
        )
        self.console.pack(fill=tk.BOTH, expand=True)
        self.console.tag_configure('exito', foreground=self.COLORES["exito"])
        self.console.tag_configure('error', foreground=self.COLORES["error"])
        self.console.tag_configure('fase', foreground=self.COLORES["acento_verde"], font=self.font_fase)
        self.console.tag_configure('info', foreground=self.COLORES["texto_secundario"])
        self.console.insert(tk.END, "Pulse «Ejecutar análisis» para iniciar el pipeline.\n", 'info')

        self.editor.bind('<KeyRelease>', self.actualizar_numeros_linea)
        self.actualizar_numeros_linea()
        self.root.after(150, self._ajustar_proporciones_paneles)

    def _configurar_estilos(self):
        c = self.COLORES
        self.estilo.configure('FondoOscuro.TFrame', background=c["fondo_oscuro"])
        self.estilo.configure('FondoEditor.TFrame', background=c["fondo_editor"])
        self.estilo.configure('FondoPanel.TFrame', background=c["fondo_panel"])
        self.estilo.configure('FondoBeige.TFrame', background=c["fondo_beige"])
        self.estilo.configure(
            'BotonPrimario.TButton',
            foreground=c["texto_principal"], background=c["acento_azul"],
            bordercolor=c["borde"], padding=(14, 8), font=('Segoe UI', 10, 'bold')
        )
        self.estilo.map(
            'BotonPrimario.TButton',
            background=[('active', c["acento_azul_hover"]), ('pressed', c["acento_azul"])]
        )
        self.estilo.configure(
            'Boton.TButton',
            foreground=c["texto_principal"], background=c["fondo_beige"],
            bordercolor=c["borde"], padding=(10, 6), font=('Segoe UI', 9)
        )
        self.estilo.map('Boton.TButton', background=[('active', c["fondo_panel"])])
        self.estilo.configure(
            'Notebook.TNotebook', background=c["fondo_oscuro"], borderwidth=0, tabmargins=(4, 4, 4, 0)
        )
        self.estilo.configure(
            'TNotebook.Tab',
            background=c["fondo_beige"], foreground=c["texto_secundario"],
            padding=(14, 8), font=('Segoe UI', 9)
        )
        self.estilo.map(
            'TNotebook.Tab',
            background=[('selected', c["fondo_editor"])],
            foreground=[('selected', c["texto_principal"])]
        )
        self.estilo.configure(
            'Treeview.Treeview',
            background=c["fondo_editor"], fieldbackground=c["fondo_editor"],
            foreground=c["texto_principal"], rowheight=24, borderwidth=0
        )
        self.estilo.configure(
            'Treeview.Heading',
            background=c["fondo_panel"], foreground=c["texto_principal"],
            font=('Segoe UI', 9, 'bold')
        )

    def _ajustar_proporciones_paneles(self):
        try:
            self.root.update_idletasks()
            ancho = self.main_frame.winfo_width()
            if ancho > 200:
                self.main_frame.sashpos(0, int(ancho * 0.42))
            alto = self.right_split.winfo_height()
            if alto > 200:
                self.right_split.sashpos(0, int(alto * 0.58))
        except tk.TclError:
            pass

    def _actualizar_estado(self, texto, tipo='listo'):
        colores = {
            'listo': self.COLORES["texto_secundario"],
            'ok': self.COLORES["exito"],
            'error': self.COLORES["error"],
        }
        self.estado_label.config(text=f"Estado: {texto}", fg=colores.get(tipo, colores['listo']))

    def cargar_ejemplo(self, codigo, estado='listo'):
        self.editor.delete('1.0', tk.END)
        self.editor.insert('1.0', codigo)
        self.actualizar_numeros_linea()
        self._actualizar_estado(estado)

    def cargar_ejemplo_avanzado(self):
        self.cargar_ejemplo(self.EJEMPLO_AVANZADO, estado='ejemplo avanzado cargado')

    def limpiar_editor(self):
        self.editor.delete('1.0', tk.END)
        self.actualizar_numeros_linea()
        self.resumen_label.config(text="")
        self._actualizar_estado('listo')

    def _consola_seccion(self, titulo):
        self.console.insert(tk.END, f"\n── {titulo} ──\n", 'fase')

    def _actualizar_resumen(self, num_tokens, num_syn, num_sem):
        texto = (
            f"Tokens: {num_tokens}  |  Err. sintácticos: {num_syn}  |  "
            f"Err. semánticos: {num_sem}"
        )
        self.resumen_label.config(text=texto)
        self.console.insert(
            tk.END,
            f"\nResumen: {num_tokens} tokens, {num_syn} err. sintácticos, "
            f"{num_sem} err. semánticos.\n",
            'info',
        )

    def actualizar_numeros_linea(self, event=None):
        lineas = self.editor.get('1.0', 'end-1c').split('\n')
        numeros = '\n'.join(str(i) for i in range(1, len(lineas)+1))
        self.line_numbers.config(state='normal')
        self.line_numbers.delete('1.0', 'end')
        self.line_numbers.insert('1.0', numeros)
        self.line_numbers.config(state='disabled')

    def analizar_codigo(self):
        self._actualizar_estado('analizando', 'listo')
        self.token_panel.delete(*self.token_panel.get_children())
        self.tree_panel.delete('1.0', tk.END)
        self.console.delete('1.0', tk.END)

        codigo = self.editor.get('1.0', tk.END)
        tokens = tokenizar(codigo)

        for i, token in enumerate(tokens, 1):
            self.token_panel.insert('', 'end', values=(i, token.valor, token.tipo))

        analizador = AnalizadorSintactico(tokens)
        ast = analizador.programa()
        self.tree_panel.insert(tk.END, self.formatear_ast(ast, 0, True, ""))

        self._consola_seccion("Fase sintáctica")
        if analizador.errores_sintacticos:
            self.console.insert(tk.END, "\n".join(analizador.errores_sintacticos) + "\n", 'error')
        else:
            self.console.insert(tk.END, "Fase sintáctica completada sin errores.\n", 'exito')

        from analizador_semantico import AnalizadorSemantico
        analizador_sem = AnalizadorSemantico(ast)
        errores_semanticos = analizador_sem.analizar()

        self._consola_seccion("Fase semántica")
        if errores_semanticos:
            self.console.insert(tk.END, "\n".join(errores_semanticos) + "\n", 'error')
        else:
            self.console.insert(tk.END, "Fase semántica completada sin errores.\n", 'exito')

        self._consola_seccion("Evaluación")
        if not analizador.errores_sintacticos and not errores_semanticos:
            from evaluador import Evaluador
            ejecutor = Evaluador(ast)
            salida = ejecutor.ejecutar()
            for linea in salida:
                self.console.insert(tk.END, linea + "\n", 'exito')
        elif analizador.errores_sintacticos:
            self.console.insert(tk.END, "Evaluación omitida por errores sintácticos.\n", 'info')
        elif errores_semanticos:
            self.console.insert(tk.END, "Evaluación omitida por errores semánticos.\n", 'info')

        self._actualizar_resumen(
            len(tokens),
            len(analizador.errores_sintacticos),
            len(errores_semanticos),
        )

        if analizador.errores_sintacticos or errores_semanticos:
            self._actualizar_estado('errores detectados', 'error')
        else:
            self._actualizar_estado('análisis completado', 'ok')

    def formatear_ast(self, nodo, nivel=0, es_ultimo=True, prefijo=""):
        """
        Formatea un nodo del AST para visualización en árbol con estructura jerárquica
        """
        texto = ""
        rama = "└── " if es_ultimo else "├── "
        nuevo_prefijo = prefijo + ("    " if es_ultimo else "│   ")
        
        if isinstance(nodo, dict):
            # Manejo de nodos tipo diccionario
            if "tipo" in nodo:
                texto += f"{prefijo}{rama}{nodo['tipo']}\n"
            
            claves = [k for k in nodo.keys() if k != "tipo"]
            for i, clave in enumerate(claves):
                es_ultimo_hijo = (i == len(claves) - 1)
                valor = nodo[clave]
                
                # Para valores complejos (dict/list)
                if isinstance(valor, (dict, list)):
                    texto += f"{nuevo_prefijo}├── {clave}:\n"
                    texto += self.formatear_ast(
                        valor, nivel + 1, es_ultimo_hijo, nuevo_prefijo + "│   "
                    )
                else:
                    texto += f"{nuevo_prefijo}{'└── ' if es_ultimo_hijo else '├── '}{clave}: {valor}\n"
        
        elif isinstance(nodo, list):
            # Manejo de listas
            texto += f"{prefijo}{rama}Lista [{len(nodo)} elementos]\n"
            for i, item in enumerate(nodo):
                es_ultimo_item = (i == len(nodo) - 1)
                texto += self.formatear_ast(
                    item, nivel + 1, es_ultimo_item, nuevo_prefijo
                )
        
        else:
            # Valores primitivos
            texto += f"{prefijo}{rama}{nodo}\n"
        
        return texto

if __name__ == "__main__":
    root = tk.Tk()
    app = CodexEditor(root)
    root.mainloop()