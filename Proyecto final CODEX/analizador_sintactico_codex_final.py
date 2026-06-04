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
    def __init__(self, root):
        self.COLORES = {
            "fondo_oscuro": "#2E3440",
            "fondo_beige": "#abb2b9",
            "fondo_editor": "#17202a",
            "texto_principal": "#f7f9f9",
            "texto_secundario": "#81A1C1",
            "acento_verde": "#A3BE8C",
            "acento_azul": "#17202a",
            "error": "#BF616A",
            "exito": "#B48EAD",
            "borde": "#4C566A"
        }
        
        self.root = root
        self.root.title("Editor Codex - Analizador Sintáctico")
        self.root.geometry("1600x900")
        self.root.configure(bg=self.COLORES["fondo_oscuro"])
        
        self.estilo = ttk.Style()
        self.estilo.theme_use('clam')
        self._configurar_estilos()
        
        self.font = font.Font(family='Consolas', size=12)
        
        self.main_frame = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Panel izquierdo - Editor
        left_panel = ttk.Frame(self.main_frame, style='FondoEditor.TFrame')
        self.main_frame.add(left_panel)
        
        self.line_numbers = tk.Text(left_panel, width=4, padx=5, pady=5,
                                  font=self.font, bg=self.COLORES["fondo_editor"],
                                  fg=self.COLORES["texto_secundario"], state='disabled',
                                  wrap=tk.NONE, borderwidth=0)
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        self.editor = scrolledtext.ScrolledText(
            left_panel, wrap=tk.WORD, font=self.font,
            padx=5, pady=5, undo=True, 
            bg=self.COLORES["fondo_editor"],
            fg=self.COLORES["texto_principal"],
            insertbackground=self.COLORES["texto_principal"]
        )
        self.editor.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.editor.config(bd=0, highlightthickness=0)

        # Panel derecho - Resultados con pestañas
        right_panel = ttk.Frame(self.main_frame, style='FondoOscuro.TFrame')
        self.main_frame.add(right_panel)
        
        # Notebook para pestañas
        self.notebook = ttk.Notebook(right_panel, style='Notebook.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Pestaña de Tokens
        token_frame = ttk.Frame(self.notebook, style='FondoBeige.TFrame')
        self.notebook.add(token_frame, text='Tokens')
        
        self.token_panel = ttk.Treeview(token_frame, columns=('No', 'Token', 'Tipo'), 
                                      style='Treeview.Treeview')
        self.token_panel.column('No', width=50, anchor='center')
        self.token_panel.column('Token', width=150, anchor='w')
        self.token_panel.column('Tipo', width=100, anchor='w')
        self.token_panel.pack(fill=tk.BOTH, expand=True)

        scroll_token = ttk.Scrollbar(token_frame, orient="vertical", command=self.token_panel.yview)
        scroll_token.pack(side=tk.RIGHT, fill=tk.Y)
        self.token_panel.configure(yscrollcommand=scroll_token.set)

        # Pestaña de Árbol Sintáctico
        tree_frame = ttk.Frame(self.notebook, style='FondoBeige.TFrame')
        self.notebook.add(tree_frame, text='Árbol Sintáctico')
        
        self.tree_panel = scrolledtext.ScrolledText(tree_frame, wrap=tk.WORD, font=self.font,
                                                   bg=self.COLORES["fondo_editor"], fg=self.COLORES["acento_verde"])
        self.tree_panel.pack(fill=tk.BOTH, expand=True)

        # Panel inferior - Consola
        console_frame = ttk.Frame(right_panel, style='FondoOscuro.TFrame', height=100)
        console_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.console = scrolledtext.ScrolledText(console_frame, wrap=tk.WORD, font=self.font,
                                               bg=self.COLORES["fondo_editor"], fg=self.COLORES["error"])
        self.console.pack(fill=tk.BOTH, expand=True)

        # Barra de herramientas
        toolbar = ttk.Frame(left_panel, style='FondoOscuro.TFrame')
        toolbar.pack(fill=tk.X, side=tk.TOP)
        
        btn_analizar = ttk.Button(toolbar, text="Analizar", command=self.analizar_codigo, style='Boton.TButton')
        btn_analizar.pack(side=tk.LEFT, padx=5, pady=5)

        self.editor.bind('<KeyRelease>', self.actualizar_numeros_linea)
        self.actualizar_numeros_linea()

    def _configurar_estilos(self):
        self.estilo.configure('FondoOscuro.TFrame', background=self.COLORES["fondo_oscuro"])
        self.estilo.configure('FondoEditor.TFrame', background=self.COLORES["fondo_editor"])
        self.estilo.configure('FondoBeige.TFrame', background=self.COLORES["fondo_beige"])
        self.estilo.configure('Boton.TButton', foreground=self.COLORES["texto_principal"],
                            background=self.COLORES["acento_azul"], bordercolor=self.COLORES["borde"])
        self.estilo.configure('Notebook.TNotebook', background=self.COLORES["fondo_oscuro"],
                             tabmargins=[5, 5, 5, 0])
        self.estilo.configure('Treeview.Treeview', background=self.COLORES["fondo_editor"],
                            fieldbackground=self.COLORES["fondo_editor"], foreground=self.COLORES["texto_principal"])

    def actualizar_numeros_linea(self, event=None):
        lineas = self.editor.get('1.0', 'end-1c').split('\n')
        numeros = '\n'.join(str(i) for i in range(1, len(lineas)+1))
        self.line_numbers.config(state='normal')
        self.line_numbers.delete('1.0', 'end')
        self.line_numbers.insert('1.0', numeros)
        self.line_numbers.config(state='disabled')

    def analizar_codigo(self):
        self.token_panel.delete(*self.token_panel.get_children())
        self.tree_panel.delete('1.0', tk.END)
        self.console.delete('1.0', tk.END)
        
        codigo = self.editor.get('1.0', tk.END)
        tokens = tokenizar(codigo)
        
        # Mostrar tokens
        for i, token in enumerate(tokens, 1):
            self.token_panel.insert('', 'end', values=(i, token.valor, token.tipo))
        
        # Análisis sintáctico
        analizador = AnalizadorSintactico(tokens)
        ast = analizador.programa()
        self.tree_panel.insert(tk.END, self.formatear_ast(ast, 0, True, ""))

        if analizador.errores_sintacticos:
            self.console.insert(tk.END, "\n".join(analizador.errores_sintacticos) + "\n")
        else:
            self.console.insert(tk.END, "Análisis sintactico completado sin errores\n", 'exito')

        # Análisis semántico
        from analizador_semantico import AnalizadorSemantico
        analizador_sem = AnalizadorSemantico(ast)
        errores_semanticos = analizador_sem.analizar()

        if errores_semanticos:
            self.console.insert(tk.END, "\n".join(errores_semanticos) + "\n")
        else:
            self.console.insert(tk.END, "Análisis semántico completado sin errores\n", 'exito')

        # Evaluación (interpretación) solo sin errores sintácticos ni semánticos
        if not analizador.errores_sintacticos and not errores_semanticos:
            from evaluador import Evaluador
            ejecutor = Evaluador(ast)
            salida = ejecutor.ejecutar()
            for linea in salida:
                self.console.insert(tk.END, linea + "\n")
        elif analizador.errores_sintacticos:
            self.console.insert(tk.END, "Evaluación omitida por errores sintácticos.\n")
        elif errores_semanticos:
            self.console.insert(tk.END, "Evaluación omitida por errores semánticos.\n")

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