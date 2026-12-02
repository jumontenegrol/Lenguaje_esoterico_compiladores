"""
Pruebas unitarias del transpilador: cubren no-regresión de los ejemplos
originales, las construcciones nuevas de la extensión de gramática
(elif, break/continue, listas/indexación, asignación compuesta) y
casos de error (léxico y sintáctico).

Ejecutar con:
    python -m unittest test_compilador.py -v
"""

import unittest

from lexer import tokenize
from parser import Parser
from codegen import generate


def compilar(source: str) -> str:
    tokens = tokenize(source)
    programa = Parser(tokens).parse_program()
    return generate(programa)


class TestNoRegresion(unittest.TestCase):
    """Los ejemplos originales deben seguir compilando EXACTAMENTE igual
    que antes de ampliar la gramática."""

    def test_ejemplo_basico(self):
        with open("ejemplo.py", encoding="utf-8") as archivo:
            fuente = archivo.read()

        esperado = (
            "neymar x = 3\n"
            "ronaldo x > 0 messi\n"
            "    ronaldo x > 2 messi\n"
            "        gritar('grande')\n"
            "    fin\n"
            "    gritar('positivo')\n"
            "sino\n"
            "    gritar('no positivo')\n"
            "fin"
        )
        self.assertEqual(compilar(fuente), esperado)

    def test_ejemplo_ampliado(self):
        with open("ejemplo_ampliado.py", encoding="utf-8") as archivo:
            fuente = archivo.read()

        esperado = (
            "madrid Contador\n"
            "    James __init__(self, inicio)\n"
            "        neymar self.valor = inicio\n"
            "    fin\n"
            "    James incrementar(self, cantidad)\n"
            "        neymar self.valor = self.valor + cantidad\n"
            "        modric self.valor\n"
            "    fin\n"
            "fin\n"
            "James saludar(nombre)\n"
            "    gritar('Hola, ' + nombre)\n"
            "fin\n"
            "neymar contador = Contador(0)\n"
            "saludar('equipo')\n"
            "iniesta numero en rango(1, 4) xavi\n"
            "    gritar(numero)\n"
            "fin\n"
            "maradona contador.valor < 5 pele\n"
            "    contador.incrementar(1)\n"
            "fin\n"
            "ronaldo contador.valor == 5 messi\n"
            "    gritar('¡Meta alcanzada!')\n"
            "sino\n"
            "    gritar('Aún falta')\n"
            "fin"
        )
        self.assertEqual(compilar(fuente), esperado)


class TestElif(unittest.TestCase):
    def test_cadena_elif_y_else(self):
        fuente = (
            "if x < 0:\n"
            "    print(\"negativo\")\n"
            "elif x == 0:\n"
            "    print(\"cero\")\n"
            "elif x < 10:\n"
            "    print(\"pequeno\")\n"
            "else:\n"
            "    print(\"grande\")\n"
        )
        salida = compilar(fuente)
        self.assertIn("ronaldo x < 0 messi", salida)
        self.assertIn("sino_ronaldo x == 0 messi", salida)
        self.assertIn("sino_ronaldo x < 10 messi", salida)
        self.assertIn("sino", salida)
        # Un único 'fin' cierra todo el if/elif/else encadenado.
        self.assertEqual(salida.count("fin"), 1)

    def test_elif_sin_else(self):
        fuente = "if x > 0:\n    print(1)\nelif x < 0:\n    print(2)\n"
        salida = compilar(fuente)
        self.assertIn("sino_ronaldo x < 0 messi", salida)
        self.assertNotIn("\nsino\n", salida + "\n")


class TestControlDeFlujo(unittest.TestCase):
    def test_break_y_continue(self):
        fuente = (
            "while i < 10:\n"
            "    if i == 3:\n"
            "        continue\n"
            "    if i == 5:\n"
            "        break\n"
            "    i = i + 1\n"
        )
        salida = compilar(fuente)
        self.assertIn("tarjeta_amarilla", salida)
        self.assertIn("tarjeta_roja", salida)


class TestListasEIndexacion(unittest.TestCase):
    def test_lista_literal(self):
        salida = compilar("numeros = [1, 2, 3]\n")
        self.assertEqual(salida, "neymar numeros = [1, 2, 3]")

    def test_lista_vacia(self):
        salida = compilar("vacio = []\n")
        self.assertEqual(salida, "neymar vacio = []")

    def test_indexacion_lectura(self):
        salida = compilar("x = numeros[0]\n")
        self.assertEqual(salida, "neymar x = numeros[0]")

    def test_indexacion_encadenada(self):
        salida = compilar("x = matriz[0][1]\n")
        self.assertEqual(salida, "neymar x = matriz[0][1]")

    def test_asignacion_a_indice(self):
        salida = compilar("numeros[0] = 10\n")
        self.assertEqual(salida, "neymar numeros[0] = 10")


class TestAsignacionCompuesta(unittest.TestCase):
    def test_todas_las_variantes(self):
        fuente = "total += 1\ntotal -= 1\ntotal *= 2\ntotal /= 2\n"
        salida = compilar(fuente)
        lineas = salida.splitlines()
        self.assertEqual(
            lineas,
            [
                "neymar total += 1",
                "neymar total -= 1",
                "neymar total *= 2",
                "neymar total /= 2",
            ],
        )

    def test_aug_assign_sobre_atributo_e_indice(self):
        salida = compilar("self.valor += 1\nnumeros[0] += 1\n")
        self.assertIn("neymar self.valor += 1", salida)
        self.assertIn("neymar numeros[0] += 1", salida)


class TestExtensionesIntegradas(unittest.TestCase):
    def test_ejemplo_extensiones_compila_sin_errores(self):
        with open("ejemplo_extensiones.py", encoding="utf-8") as archivo:
            fuente = archivo.read()
        salida = compilar(fuente)
        self.assertIn("sino_ronaldo", salida)
        self.assertIn("tarjeta_roja", salida)
        self.assertIn("tarjeta_amarilla", salida)
        self.assertIn("[1, 2, 3, 4, 5]", salida)
        self.assertIn("matriz[0][1]", salida)
        self.assertIn("total += numeros[indice]", salida)


class TestErrores(unittest.TestCase):
    def test_error_lexico_tabulaciones(self):
        fuente = "x = 3\nif x > 0:\n\tprint(x)\n"
        with self.assertRaises(SyntaxError) as contexto:
            tokenize(fuente)
        self.assertIn("Línea 3", str(contexto.exception))

    def test_error_sintactico_falta_dos_puntos(self):
        fuente = "if x > 0\n    print(x)\n"
        with self.assertRaises(SyntaxError) as contexto:
            compilar(fuente)
        self.assertIn("Línea 1", str(contexto.exception))

    def test_error_elif_mal_indentado(self):
        # El elif debe tener la misma indentación que el if; si no coincide
        # exactamente, el parser lo trata como un identificador NAME
        # desconocido en una nueva sentencia y falla al no reconocer ELIF
        # como palabra clave de inicio de bloque válido en ese contexto.
        fuente = (
            "if x > 0:\n"
            "    print(1)\n"
            "    elif x < 0:\n"
            "        print(2)\n"
        )
        with self.assertRaises(SyntaxError):
            compilar(fuente)

    def test_error_destino_invalido_en_aug_assign(self):
        with self.assertRaises(SyntaxError):
            compilar("1 += 1\n")


if __name__ == "__main__":
    unittest.main()
