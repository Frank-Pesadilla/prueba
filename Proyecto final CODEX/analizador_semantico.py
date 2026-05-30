
class AnalizadorSemantico:
    def __init__(self, ast):
        self.ast = ast
        self.tabla_simbolos = {}  # {nombre_variable: tipo}
        self.errores = []

    def analizar(self):
        if self.ast["tipo"] == "programa":
            for sentencia in self.ast.get("sentencias", []):
                self.analizar_sentencia(sentencia)
        return self.errores

    def analizar_sentencia(self, nodo):
        tipo = nodo.get("tipo")
        if tipo == "declaracion":
            self.analizar_declaracion(nodo)
        elif tipo == "asignacion":
            self.analizar_asignacion(nodo)
        elif tipo == "si":
            self.analizar_si(nodo)
        elif tipo == "para":
            self.analizar_para(nodo)
        elif tipo == "mientras":
            self.analizar_mientras(nodo)
        elif tipo == "mostrar":
            self.analizar_expresion(nodo.get("expresion"))
        elif tipo == "retornar":
            self.analizar_expresion(nodo.get("expresion"))
        elif tipo == "definicion_funcion":
            # Se pueden agregar validaciones aquí si se usan funciones
            pass

    def analizar_declaracion(self, nodo):
        nombre = nodo.get("identificador")
        tipo_dato = nodo.get("tipo_dato")
        if nombre in self.tabla_simbolos:
            self.errores.append(f"Error: Variable '{nombre}' ya declarada.")
        else:
            self.tabla_simbolos[nombre] = tipo_dato
        if "inicializacion" in nodo:
            tipo_valor = self.obtener_tipo_expresion(nodo["inicializacion"])
            if tipo_valor and not self.tipos_compatibles(tipo_dato, tipo_valor):
                self.errores.append(
                    f"Error: No se puede asignar un valor de tipo '{tipo_valor}' a una variable '{tipo_dato}' ({nombre})."
                )

    def analizar_asignacion(self, nodo):
        identificador = nodo.get("identificador", {}).get("valor")
        if identificador not in self.tabla_simbolos:
            self.errores.append(f"Error: Variable '{identificador}' no ha sido declarada.")
        else:
            tipo_var = self.tabla_simbolos[identificador]
            tipo_expr = self.obtener_tipo_expresion(nodo.get("expresion"))
            if tipo_expr and not self.tipos_compatibles(tipo_var, tipo_expr):
                self.errores.append(
                    f"Error: No se puede asignar un valor de tipo '{tipo_expr}' a la variable '{tipo_var}' ({identificador})."
                )

    def analizar_si(self, nodo):
        self.analizar_expresion(nodo.get("condicion"))
        for sentencia in nodo.get("bloque_si", {}).get("sentencias", []):
            self.analizar_sentencia(sentencia)
        for sentencia in nodo.get("bloque_sino", {}).get("sentencias", []):
            self.analizar_sentencia(sentencia)

    def analizar_para(self, nodo):
        self.analizar_expresion(nodo.get("rango"))
        for sentencia in nodo.get("bloque", {}).get("sentencias", []):
            self.analizar_sentencia(sentencia)

    def analizar_mientras(self, nodo):
        self.analizar_expresion(nodo.get("condicion"))
        for sentencia in nodo.get("bloque", {}).get("sentencias", []):
            self.analizar_sentencia(sentencia)

    def analizar_expresion(self, nodo):
        if isinstance(nodo, dict):
            if nodo.get("tipo") == "expresion_binaria":
                self.analizar_expresion(nodo.get("izquierda"))
                self.analizar_expresion(nodo.get("derecha"))
            elif nodo.get("tipo") == "expresion_unaria":
                self.analizar_expresion(nodo.get("operando"))
            elif nodo.get("tipo") == "valor":
                self.obtener_tipo_expresion(nodo)

    def obtener_tipo_expresion(self, nodo):
        if not isinstance(nodo, dict):
            return None
        if nodo.get("tipo") == "valor":
            if "numero" in nodo:
                if "decimal" in nodo["numero"]:
                    return "decimal"
                elif "entero" in nodo["numero"]:
                    return "entero"
            elif "cadena" in nodo:
                return "texto"
            elif "booleano" in nodo:
                return "booleano"
            elif "identificador" in nodo:
                nombre = nodo["identificador"].get("valor")
                return self.tabla_simbolos.get(nombre)
            elif "arreglo" in nodo:
                return "arreglo"
        elif nodo.get("tipo") == "expresion_binaria":
            izq = self.obtener_tipo_expresion(nodo.get("izquierda"))
            der = self.obtener_tipo_expresion(nodo.get("derecha"))
            if izq == der:
                return izq
            return "desconocido"
        elif nodo.get("tipo") == "expresion_unaria":
            return self.obtener_tipo_expresion(nodo.get("operando"))
        return None

    def tipos_compatibles(self, tipo_var, tipo_valor):
        # Compatibilidad básica por tipo
        if tipo_var == tipo_valor:
            return True
        if tipo_var == "decimal" and tipo_valor == "entero":
            return True  # Se permite implícitamente
        return False


# Ejemplo de uso:
# from analizador_semantico import AnalizadorSemantico
# errores = AnalizadorSemantico(ast).analizar()
# if errores: print("Errores semánticos:", errores)
