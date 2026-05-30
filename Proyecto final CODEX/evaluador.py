class Evaluador:
    def __init__(self, ast):
        self.ast = ast
        self.memoria = {}  # Almacena valores de variables
        self.salida = []   # Resultado que se imprimirá

    def ejecutar(self):
        if self.ast["tipo"] == "programa":
            for sentencia in self.ast.get("sentencias", []):
                self.ejecutar_sentencia(sentencia)
        return self.salida

    def ejecutar_sentencia(self, nodo):
        tipo = nodo.get("tipo")
        if tipo == "declaracion":
            self.evaluar_declaracion(nodo)
        elif tipo == "asignacion":
            self.evaluar_asignacion(nodo)
        elif tipo == "mostrar":
            resultado = self.evaluar_expresion(nodo.get("expresion"))
            self.salida.append(str(resultado))
        elif tipo == "si":
            condicion = self.evaluar_expresion(nodo.get("condicion"))
            if condicion:
                for s in nodo.get("bloque_si", {}).get("sentencias", []):
                    self.ejecutar_sentencia(s)
            else:
                for s in nodo.get("bloque_sino", {}).get("sentencias", []):
                    self.ejecutar_sentencia(s)
        elif tipo == "mientras":
            while self.evaluar_expresion(nodo.get("condicion")):
                for s in nodo.get("bloque", {}).get("sentencias", []):
                    self.ejecutar_sentencia(s)

    def evaluar_declaracion(self, nodo):
        nombre = nodo.get("identificador")
        valor = self.evaluar_expresion(nodo.get("inicializacion")) if "inicializacion" in nodo else None
        self.memoria[nombre] = valor

    def evaluar_asignacion(self, nodo):
        nombre = nodo.get("identificador", {}).get("valor")
        valor = self.evaluar_expresion(nodo.get("expresion"))
        self.memoria[nombre] = valor

    def evaluar_expresion(self, nodo):
        if nodo is None:
            return None
        if nodo.get("tipo") == "valor":
            if "numero" in nodo:
                if "decimal" in nodo["numero"]:
                    return float(nodo["numero"]["decimal"]["valor"])
                elif "entero" in nodo["numero"]:
                    return int(nodo["numero"]["entero"]["valor"])
            elif "cadena" in nodo:
                return nodo["cadena"]["valor"]
            elif "booleano" in nodo:
                return nodo["booleano"]["valor"] == "verdadero"
            elif "identificador" in nodo:
                nombre = nodo["identificador"]["valor"]
                return self.memoria.get(nombre, f"<no declarado: {nombre}>")
        elif nodo.get("tipo") == "expresion_binaria":
            izq = self.evaluar_expresion(nodo.get("izquierda"))
            der = self.evaluar_expresion(nodo.get("derecha"))
            operador = nodo.get("operador")
            try:
                if operador == "+":
                    return izq + der
                elif operador == "-":
                    return izq - der
                elif operador == "*":
                    return izq * der
                elif operador == "/":
                    return izq / der
                elif operador == "==":
                    return izq == der
                elif operador == "!=":
                    return izq != der
                elif operador == ">":
                    return izq > der
                elif operador == "<":
                    return izq < der
                elif operador == ">=":
                    return izq >= der
                elif operador == "<=":
                    return izq <= der
                elif operador == "y":
                    return izq and der
                elif operador == "o":
                    return izq or der
            except Exception:
                return "<error en operación>"
        return None
