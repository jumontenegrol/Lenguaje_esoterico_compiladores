from pathlib import Path
import re
import sys
import traceback


PALABRAS = {
    "gritar": "print",
    "rango": "range",
    "verdadero": "True",
    "falso": "False",
    "y": "and",
    "o": "or",
    "no": "not",
    "en": "in",
}

_CADENA = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
_PATRON_EXPRESION = re.compile(
    rf"({_CADENA})|(?<![\w.])({'|'.join(PALABRAS)})(?!\w)"
)

FUNCIONES_PERMITIDAS = {
    "print": print,
    "range": range,
    "len": len,
    "int": int,
    "float": float,
    "str": str,
    "bool": bool,
    "abs": abs,
    "min": min,
    "max": max,
    "round": round,
    "input": input,
    "__build_class__": __build_class__,
}


def traducir_expresion(texto: str) -> str:
    def reemplazo(coincidencia):
        if coincidencia.group(1):
            return coincidencia.group(1)
        return PALABRAS[coincidencia.group(2)]

    return _PATRON_EXPRESION.sub(reemplazo, texto)


def _dentro_de_ciclo(pila: list[dict]) -> bool:
    for bloque in reversed(pila):
        if bloque["tipo"] in ("mientras", "para"):
            return True
        if bloque["tipo"] in ("funcion", "clase"):
            return False
    return False


def traducir(fuente: str) -> tuple[str, list[int]]:

    salida: list[str] = []
    mapa: list[int] = []
    pila: list[dict] = []  # bloques abiertos
    bloque_vacio = False

    def emitir(texto: str, linea: int, nivel: int) -> None:
        salida.append("    " * nivel + texto)
        mapa.append(linea)

    for numero, linea in enumerate(fuente.splitlines(), start=1):
        texto = linea.strip()
        if not texto or texto.startswith("#"):
            continue

        coincidencia = re.match(r"(\w+)\s*(.*)$", texto)
        palabra, resto = (
            (coincidencia.group(1), coincidencia.group(2))
            if coincidencia
            else ("", texto)
        )
        nivel = len(pila)

        if palabra == "neymar":
            if "=" not in resto:
                raise SyntaxError(f"Línea {numero}: se esperaba una asignación después de 'neymar'")
            emitir(traducir_expresion(resto), numero, nivel)
            bloque_vacio = False

        elif palabra == "ronaldo":
            if not re.search(r"\bmessi$", resto) or resto == "messi":
                raise SyntaxError(f"Línea {numero}: se esperaba 'ronaldo condición messi'")
            condicion = traducir_expresion(resto[: -len("messi")].strip())
            emitir(f"if {condicion}:", numero, nivel)
            pila.append({"tipo": "si", "linea": numero, "sino": False})
            bloque_vacio = True

        elif palabra == "sino_ronaldo":
            if not pila or pila[-1]["tipo"] != "si" or pila[-1]["sino"]:
                raise SyntaxError(f"Línea {numero}: 'sino_ronaldo' sin un 'ronaldo' abierto")
            if not re.search(r"\bmessi$", resto) or resto == "messi":
                raise SyntaxError(f"Línea {numero}: se esperaba 'sino_ronaldo condición messi'")
            if bloque_vacio:
                emitir("pass", numero, nivel)
            condicion = traducir_expresion(resto[: -len("messi")].strip())
            emitir(f"elif {condicion}:", numero, nivel - 1)
            bloque_vacio = True

        elif palabra == "sino" and not resto:
            if not pila or pila[-1]["tipo"] != "si" or pila[-1]["sino"]:
                raise SyntaxError(f"Línea {numero}: 'sino' sin un 'ronaldo' abierto")
            if bloque_vacio:
                emitir("pass", numero, nivel)
            emitir("else:", numero, nivel - 1)
            pila[-1]["sino"] = True
            bloque_vacio = True

        elif palabra == "maradona":
            if not re.search(r"\bpele$", resto) or resto == "pele":
                raise SyntaxError(f"Línea {numero}: se esperaba 'maradona condición pele'")
            condicion = traducir_expresion(resto[: -len("pele")].strip())
            emitir(f"while {condicion}:", numero, nivel)
            pila.append({"tipo": "mientras", "linea": numero})
            bloque_vacio = True

        elif palabra == "iniesta":
            partes = re.match(r"(\w+)\s+en\s+(.+?)\s+xavi$", resto)
            if not partes:
                raise SyntaxError(f"Línea {numero}: se esperaba 'iniesta variable en iterable xavi'")
            iterable = traducir_expresion(partes.group(2))
            emitir(f"for {partes.group(1)} in {iterable}:", numero, nivel)
            pila.append({"tipo": "para", "linea": numero})
            bloque_vacio = True

        elif palabra == "James":
            partes = re.match(r"(\w+)\s*\((.*)\)$", resto)
            if not partes:
                raise SyntaxError(f"Línea {numero}: se esperaba 'James nombre(parámetros)'")
            emitir(f"def {partes.group(1)}({partes.group(2)}):", numero, nivel)
            pila.append({"tipo": "funcion", "linea": numero})
            bloque_vacio = True

        elif palabra == "madrid":
            if not re.fullmatch(r"\w+", resto):
                raise SyntaxError(f"Línea {numero}: se esperaba 'madrid NombreDeClase'")
            emitir(f"class {resto}:", numero, nivel)
            pila.append({"tipo": "clase", "linea": numero})
            bloque_vacio = True

        elif palabra in ("tarjeta_roja", "tarjeta_amarilla") and not resto:
            if not _dentro_de_ciclo(pila):
                raise SyntaxError(f"Línea {numero}: '{palabra}' fuera de un ciclo")
            emitir("break" if palabra == "tarjeta_roja" else "continue", numero, nivel)
            bloque_vacio = False

        elif palabra == "modric":
            if resto:
                emitir(f"return {traducir_expresion(resto)}", numero, nivel)
            else:
                emitir("return", numero, nivel)
            bloque_vacio = False

        elif palabra == "fin" and not resto:
            if not pila:
                raise SyntaxError(f"Línea {numero}: 'fin' sin un bloque abierto")
            if bloque_vacio:
                emitir("pass", numero, nivel)
            pila.pop()
            bloque_vacio = False

        else:
            emitir(traducir_expresion(texto), numero, nivel)
            bloque_vacio = False

    if pila:
        abierto = pila[-1]
        raise SyntaxError(
            f"Línea {abierto['linea']}: bloque sin cerrar (falta 'fin')"
        )

    return "\n".join(salida) + "\n", mapa


def ejecutar(fuente: str) -> str:
    """Traduce y ejecuta el programa. Devuelve el código traducido."""
    codigo, mapa = traducir(fuente)

    try:
        objeto = compile(codigo, "<esoterico>", "exec")
    except SyntaxError as error:
        linea = mapa[error.lineno - 1] if error.lineno and error.lineno <= len(mapa) else "?"
        raise SyntaxError(f"Línea {linea}: expresión inválida") from None

    entorno = {"__builtins__": FUNCIONES_PERMITIDAS, "__name__": "__main__"}

    try:
        exec(objeto, entorno)
    except Exception as error:
        linea = "?"
        for marco in reversed(traceback.extract_tb(error.__traceback__)):
            if marco.filename == "<esoterico>":
                linea = mapa[marco.lineno - 1]
                break
        raise RuntimeError(
            f"Línea {linea}: {type(error).__name__}: {error}"
        ) from None

    return codigo


def main() -> int:
    argumentos = sys.argv[1:]
    ver_python = "--ver-python" in argumentos
    argumentos = [a for a in argumentos if a != "--ver-python"]

    if len(argumentos) != 1:
        print("Uso: python ejecutar.py programa.eso [--ver-python]")
        return 2

    try:
        if argumentos[0] == "-":
            fuente = sys.stdin.read()
        else:
            fuente = Path(argumentos[0]).read_text(encoding="utf-8")

        if ver_python:
            codigo, _ = traducir(fuente)
            print("--- Traducción ---")
            print(codigo)
            print("--- Salida ---")

        ejecutar(fuente)
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except SyntaxError as error:
        print(f"Error de sintaxis: {error.msg}", file=sys.stderr)
        return 1
    except RuntimeError as error:
        print(f"Error de ejecución: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())