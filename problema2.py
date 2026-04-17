from dataclasses import dataclass
import sys


# ProduccionMarcada LR0

@dataclass(frozen=True)
class ProduccionMarcada:
    # Representacion de la produccion marcada
    head: str
    body: tuple
    dot_pos: int

    def symbol_after_dot(self):
        # Simbolo despues del punto
        if self.dot_pos < len(self.body):
            return self.body[self.dot_pos]
        return None

    def is_reduce(self):
        return self.dot_pos >= len(self.body)

    def __str__(self):
        if len(self.body) == 0:
            return f"{self.head} -> ."
        partes = list(self.body[:self.dot_pos]) + ["."] + list(self.body[self.dot_pos:])
        return f"{self.head} -> {' '.join(partes)}"


# Gramatica

class Grammar:
    def __init__(self):
        self.productions = []      # Lista de producciones (head, body)
        self.nonterminals = set()
        self.terminals = set()
        self.start_symbol = None

    def add(self, head, body):
        body_t = tuple(body)
        if self.start_symbol is None:
            self.start_symbol = head
        self.productions.append((head, body_t))
        self.nonterminals.add(head)

    def finalize(self):
        simbolos = {s for _, body in self.productions for s in body}
        self.terminals = simbolos - self.nonterminals - {"e"}

    def productions_for(self, nt):
        return [(h, b) for (h, b) in self.productions if h == nt]

    def is_nonterminal(self, sym):
        return sym in self.nonterminals

    def __str__(self):
        grupos = {}
        orden = []
        for head, body in self.productions:
            if head not in grupos:
                orden.append(head)
            grupos.setdefault(head, []).append(body)
        salida = []
        for head in orden:
            alts = " | ".join(" ".join(a) if a else "e" for a in grupos[head])
            salida.append(f"  {head} -> {alts}")
        return "\n".join(salida)


def parse_grammar(texto):
    # Lee producciones y alternativas
    g = Grammar()
    for linea in texto.strip().splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        if "->" not in linea:
            continue
        head, resto = linea.split("->", 1)
        head = head.strip()
        for alt in resto.split("|"):
            simbolos = alt.split()
            if not simbolos or simbolos == ["e"]:
                g.add(head, [])
            else:
                g.add(head, simbolos)
    g.finalize()
    return g


# CERRADURA

def closure(inicial, gramatica, verbose=True):
    # Inicializar estado
    producciones = list(inicial)
    J = set(producciones)

    if verbose:
        print("Entrada:")
        for it in producciones: print(f"  {it}")

    # Repetir hasta estabilizar
    cambio = True
    ronda = 0
    while cambio:
        cambio = False
        ronda += 1
        nuevos = []

        # Procesar produccion marcada
        for prod_marcada in list(J):
            B = prod_marcada.symbol_after_dot()
            if B is None or not gramatica.is_nonterminal(B):
                continue
            # Procesar produccion
            for head, body in gramatica.productions_for(B):
                nuevo = ProduccionMarcada(head, body, 0)
                # Verificar si es nuevo
                if nuevo not in J and nuevo not in {n for _, n in nuevos}:
                    nuevos.append((prod_marcada, nuevo))

        if nuevos:
            cambio = True
            if verbose:
                print(f"Ronda {ronda}:")
            for _, ni in nuevos:
                J.add(ni)
                if verbose: print(f"  {ni}")

    if verbose:
        print(f"\nFinal ({len(J)} producciones marcadas):")
        for it in sorted(J, key=lambda x: (x.head, x.body, x.dot_pos)): print(f"  {it}")
        print()

    return J


# Gramaticas de prueba

G_CLASE = """
# Gramatica vista en la clase aumentada
E' -> E
E  -> E T + | T
T  -> T F * | F
F  -> ( E ) | id
"""

G_P1_1 = """
# Gramatica 1: S -> SS+ | SS* | a
S' -> S
S  -> S S + | S S * | a
"""

G_P1_2 = """
# Gramatica 2: S -> (S) | e
S' -> S
S  -> ( S ) | e
"""

G_P1_3 = """
# Gramatica 3: S -> L, L -> aL | a
S' -> S
S  -> L
L  -> a L | a
"""


def demo():
    pruebas = [
        ("gramatica 1",         G_P1_1,  [ProduccionMarcada("S'", ("S",), 0)]),
        ("gramatica 2",         G_P1_2,  [ProduccionMarcada("S'", ("S",), 0)]),
        ("gramatica 3",         G_P1_3,  [ProduccionMarcada("S'", ("S",), 0)]),
        ("gramatica vista en clase", G_CLASE, [ProduccionMarcada("E'", ("E",), 0)]),
    ]

    while True:
        print("\n--- Ejemplos ---")
        print("1. Probar Gramática 1")
        print("2. Probar Gramática 2")
        print("3. Probar Gramática 3")
        print("4. Probar Gramática de Clase")
        print("5. Regresar")
        
        opcion = input("Elige una opción: ").strip()
        
        if opcion in ("1", "2", "3", "4"):
            idx = int(opcion) - 1
            titulo, texto, inicial = pruebas[idx]
            g = parse_grammar(texto)
            print(f"\n--- {titulo} ---")
            print(f"{g}\n")
            closure(inicial, g)
            
            if opcion == "4":
                print("\nPunto en otras posiciones")
                print(g)
                print()
                extra = [
                    [ProduccionMarcada("E", ("E", "T", "+"), 1)],
                    [ProduccionMarcada("E", ("E", "T", "+"), 2)],
                    [ProduccionMarcada("T", ("T", "F", "*"), 2)],
                    [ProduccionMarcada("F", ("(", "E", ")"), 1)],
                    [ProduccionMarcada("E", ("E", "T", "+"), 2), ProduccionMarcada("T", ("T", "F", "*"), 2)],
                ]
                for inicial_ext in extra:
                    closure(inicial_ext, g)
        elif opcion == "5":
            break
        else:
            print("Opción no válida.")

def interactivo():
    # Modo manual
    print("ingresa la gramatica, una produccion por linea")
    print("formato: HEAD -> sym1 sym2 | alt")
    print("usa 'e' para vacio, escribe FIN para terminar")
    print()

    lineas = []
    while True:
        try:
            linea = input("gram> ")
        except EOFError:
            break
        if linea.strip().upper() == "FIN":
            break
        lineas.append(linea)

    g = parse_grammar("\n".join(lineas))
    print()
    print(g)
    print()

    print("produccion marcada inicial:")
    head = input("  Cabeza: ").strip()
    body_s = input("  Cuerpo: ").strip()
    dot_s = input("  punto (0): ").strip()
    dot = int(dot_s) if dot_s else 0
    body = tuple(body_s.split()) if body_s else ()
    print()
    closure([ProduccionMarcada(head, body, dot)], g)


if __name__ == "__main__":
    while True:
        print("1. Ingresar gramática")
        print("2. Probar ejemplos")
        print("3. Salir")
        opcion = input("Elige una opción: ").strip()
        
        if opcion == "1":
            interactivo()
        elif opcion == "2":
            demo()
        elif opcion == "3":
            print("Salir")
            break
        else:
            print("Opción no válida.")
