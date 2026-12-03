"""
GUI en Streamlit para el transpilador de un subconjunto de Python
a un lenguaje esotérico con temática de fútbol.

Este archivo SOLO orquesta la interfaz. Toda la lógica de compilación
(lexer.py, parser.py, codegen.py) y de traducción inversa (ejecutar.py)
se importa tal cual, sin modificarla.
"""

import concurrent.futures
import contextlib
import dataclasses
import html
import io
import re
import time
from pathlib import Path
from string import Template

import streamlit as st

from codegen import generate
from ejecutar import traducir
from lexer import KEYWORDS, tokenize
from parser import Assign, AugAssign, ClassDef, FunctionDef, Name, Parser

# ---------------------------------------------------------------------------
# Config de página
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Transpilador Python → Fútbol-Lang",
    page_icon="⚽",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Temas visuales intercambiables
# ---------------------------------------------------------------------------

THEMES = {
    "Estadio Nocturno": {
        "bg": "#0D1117", "bg_elev": "#161B22", "bg_elev2": "#1F2937",
        "text": "#E6EDF3", "text_muted": "#8B949E", "border": "#30363D",
        "accent": "#2EA043", "accent_soft": "rgba(46, 160, 67, 0.12)",
        "info": "#58A6FF", "warn": "#D29922", "danger": "#F85149",
        "kw_c": "#79C0FF", "kw_bg": "rgba(56, 139, 253, 0.12)",
        "str_c": "#7EE787", "str_bg": "rgba(46, 160, 67, 0.12)",
        "num_c": "#A5D6FF", "num_bg": "rgba(57, 197, 207, 0.12)",
        "op_c": "#D2A8FF", "op_bg": "rgba(163, 113, 247, 0.12)",
        "ctrl_c": "#E3B341", "ctrl_bg": "rgba(210, 153, 34, 0.10)",
        "accent_text": "#FFFFFF",
    },
    "Césped Táctico": {
        "bg": "#0B1914", "bg_elev": "#132620", "bg_elev2": "#1B3A2E",
        "text": "#E8F3EC", "text_muted": "#7FA596", "border": "#234A3A",
        "accent": "#2EA043", "accent_soft": "rgba(46, 160, 67, 0.15)",
        "info": "#E3B341", "warn": "#E3B341", "danger": "#F85149",
        "kw_c": "#8ECDEB", "kw_bg": "rgba(56, 139, 253, 0.14)",
        "str_c": "#9BE8A6", "str_bg": "rgba(46, 160, 67, 0.16)",
        "num_c": "#D7C27A", "num_bg": "rgba(227, 179, 65, 0.14)",
        "op_c": "#C9A6F2", "op_bg": "rgba(163, 113, 247, 0.14)",
        "ctrl_c": "#E3B341", "ctrl_bg": "rgba(227, 179, 65, 0.12)",
        "accent_text": "#06110D",
    },
    "Pizarra Clásica": {
        "bg": "#FFFFFF", "bg_elev": "#F6F8FA", "bg_elev2": "#EDEFF2",
        "text": "#1F2328", "text_muted": "#57606A", "border": "#D0D7DE",
        "accent": "#1F6FEB", "accent_soft": "rgba(31, 111, 235, 0.10)",
        "info": "#1F6FEB", "warn": "#9A6700", "danger": "#CF222E",
        "kw_c": "#0B61D6", "kw_bg": "rgba(31, 111, 235, 0.08)",
        "str_c": "#166F2E", "str_bg": "rgba(22, 163, 74, 0.08)",
        "num_c": "#0E7C86", "num_bg": "rgba(13, 148, 136, 0.08)",
        "op_c": "#6A3FC2", "op_bg": "rgba(124, 58, 237, 0.08)",
        "ctrl_c": "#9A6700", "ctrl_bg": "rgba(154, 103, 0, 0.08)",
        "accent_text": "#FFFFFF",
    },
}

if "tema" not in st.session_state:
    st.session_state.tema = "Estadio Nocturno"

with st.sidebar:
    st.markdown("**Tema visual**")
    st.selectbox(
        "Tema visual",
        list(THEMES.keys()),
        key="tema",
        label_visibility="collapsed",
    )

TEMA = THEMES[st.session_state.tema]

# CSS: además del estilo propio de la app, sobreescribe explícitamente los
# widgets nativos de Streamlit (que por config.toml heredan el tema oscuro
# base) usando los data-testid reales de esta versión, para que los 3 temas
# se vean 100% legibles en texto, selects, tabs, botones, código y JSON.
CSS_TEMPLATE = Template("""
<style>
* {
    transition: background-color 0.25s ease, color 0.25s ease, border-color 0.25s ease;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background-color: $bg !important;
}
[data-testid="stSidebar"] {
    background-color: $bg_elev !important;
    border-right: 1px solid $border;
}
.block-container {
    padding-top: 3.3rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* Texto general de Streamlit (párrafos, captions, labels, encabezados) */
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stWidgetLabel"] p,
[data-testid="stCheckbox"] p,
[data-testid="stHeading"] h1,
[data-testid="stHeading"] h2,
[data-testid="stHeading"] h3 {
    color: $text !important;
}
[data-testid="stCaptionContainer"] p {
    color: $text_muted !important;
}
[data-testid="stAlertContentInfo"] p,
[data-testid="stAlertContentWarning"] p,
[data-testid="stAlertContentInfo"],
[data-testid="stAlertContentWarning"] {
    color: $text !important;
}

/* Editor de código */
.stTextArea textarea {
    font-family: "Fira Code", "Cascadia Code", "Consolas", monospace !important;
    font-size: 0.87rem !important;
    line-height: 1.5 !important;
    background-color: $bg_elev !important;
    color: $text !important;
    border: 1px solid $border !important;
    border-radius: 6px !important;
}
.stTextArea textarea:focus {
    border-color: $info !important;
    box-shadow: 0 0 0 1px $info !important;
}
pre, code {
    font-family: "Fira Code", "Cascadia Code", "Consolas", monospace !important;
}
h1 {
    font-size: 1.5rem !important;
    font-weight: 600 !important;
    margin-bottom: 0.1rem !important;
}

/* Selectbox / Multiselect (incluye el menú desplegable, que Streamlit
   renderiza en un portal aparte con data-testid="stSelectboxVirtualDropdown") */
[data-testid="stSelectbox"] input,
[data-testid="stMultiSelect"] input {
    color: $text !important;
}
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div,
[data-testid="stMultiSelectTagsContainer"] {
    background-color: $bg_elev !important;
    border-color: $border !important;
}
[data-testid="stSelectboxVirtualDropdown"] {
    background-color: $bg_elev !important;
    border: 1px solid $border !important;
}
[data-testid="stSelectboxVirtualDropdown"] [role="listbox"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"] {
    background-color: $bg_elev !important;
    color: $text !important;
}
[data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover {
    background-color: $bg_elev2 !important;
}

/* Popover (botón "Cargar archivo .py" y su contenido) */
[data-testid="stPopoverBody"] {
    background-color: $bg_elev !important;
    border: 1px solid $border !important;
}

/* Pestañas */
[data-testid="stTab"] p {
    color: $text_muted !important;
}
[data-testid="stTab"][aria-selected="true"] p {
    color: $accent !important;
}

/* Botones */
button[kind="secondary"] {
    background-color: $bg_elev !important;
    color: $text !important;
    border: 1px solid $border !important;
}
button[kind="primary"] {
    background-color: $accent !important;
    color: $accent_text !important;
    border: 1px solid $accent !important;
}
.stButton button, .stDownloadButton button {
    transition: all 0.2s ease;
    border-radius: 6px;
}

/* Bloques de código (st.code) */
[data-testid="stCode"] pre,
[data-testid="stCode"] pre div,
[data-testid="stCode"] code,
[data-testid="stCode"] code * {
    background-color: $bg_elev !important;
    color: $text !important;
}

/* JSON (st.json) */
[data-testid="stJson"] .react-json-view,
[data-testid="stJson"] .react-json-view * {
    background-color: $bg_elev !important;
    color: $text !important;
}

/* Tablas HTML propias (reemplazan a st.dataframe, que usa un <canvas>
   que ignora el CSS y siempre se ve con la paleta oscura de config.toml) */
.tabla-html-wrap {
    max-height: 420px;
    overflow-y: auto;
    border: 1px solid $border;
    border-radius: 6px;
}
table.tabla-html {
    width: 100%;
    border-collapse: collapse;
    font-family: "Fira Code", Consolas, monospace;
    font-size: 0.8rem;
    color: $text;
}
table.tabla-html thead th {
    position: sticky;
    top: 0;
    background: $bg_elev2;
    color: $text;
    text-align: left;
    padding: 0.4rem 0.6rem;
    border-bottom: 1px solid $border;
}
table.tabla-html tbody td {
    padding: 0.35rem 0.6rem;
    border-bottom: 1px solid $border;
    color: $text;
    background: $bg_elev;
}
table.tabla-html tbody tr:hover td {
    background: $bg_elev2;
}

/* Barra de estado del pipeline */
.pipeline-bar {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-family: "Fira Code", Consolas, monospace;
    font-size: 0.8rem;
    margin: 0.4rem 0 0.9rem 0;
    flex-wrap: wrap;
}
.pipeline-stage {
    padding: 0.28rem 0.7rem;
    border-radius: 5px;
    border: 1px solid $border;
    color: $text_muted;
    background: $bg_elev;
    white-space: nowrap;
}
.pipeline-stage.ok {
    border-color: $accent;
    color: $accent;
    background: $accent_soft;
}
.pipeline-stage.error {
    border-color: $danger;
    color: $danger;
    background: rgba(248, 81, 73, 0.12);
}
.pipeline-sep {
    color: $text_muted;
}

/* Flujo de tokens (chips) */
.token-stream {
    background: $bg_elev;
    border: 1px solid $border;
    border-radius: 6px;
    padding: 0.75rem 1rem;
    font-family: "Fira Code", Consolas, monospace;
    font-size: 0.78rem;
    max-height: 420px;
    overflow-y: auto;
}
.token-line {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.32rem;
    padding: 0.22rem 0;
    border-bottom: 1px solid $border;
}
.token-line:last-child {
    border-bottom: none;
}
.token-lineno {
    color: $text_muted;
    min-width: 2.2rem;
    user-select: none;
}
@keyframes fadeSlideIn {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
}
.tok {
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    padding: 0.12rem 0.42rem;
    border-radius: 4px;
    border: 1px solid $border;
    background: $bg;
    color: $text;
    animation: fadeSlideIn 0.28s ease both;
}
.tok:hover {
    transform: translateY(-1px);
    box-shadow: 0 0 0 1px $info;
}
.tok-kind {
    font-size: 0.66rem;
    opacity: 0.75;
}
.tok-kw { border-color: $kw_c; color: $kw_c; background: $kw_bg; }
.tok-str { border-color: $str_c; color: $str_c; background: $str_bg; }
.tok-num { border-color: $num_c; color: $num_c; background: $num_bg; }
.tok-op { border-color: $op_c; color: $op_c; background: $op_bg; }
.tok-ctrl { border-style: dashed; border-color: $ctrl_c; color: $ctrl_c; background: $ctrl_bg; }

@keyframes pulseError {
    0%, 100% { box-shadow: 0 0 0 0 rgba(248, 81, 73, 0.45); }
    50% { box-shadow: 0 0 0 4px rgba(248, 81, 73, 0.10); }
}
.error-box {
    border: 1px solid $danger;
    background: rgba(248, 81, 73, 0.08);
    border-radius: 6px;
    padding: 0.75rem 1rem;
    color: $text;
    animation: pulseError 1.6s ease-in-out infinite;
    margin-bottom: 0.6rem;
}
.error-box b {
    color: $danger;
}

/* Consola de ejecución: look de terminal, intencionalmente ajeno al tema */
.terminal-output {
    background: #05070A;
    color: #7EE787;
    border: 1px solid $border;
    border-radius: 6px;
    padding: 0.9rem 1.1rem;
    font-family: "Fira Code", Consolas, monospace;
    font-size: 0.82rem;
    white-space: pre-wrap;
    min-height: 120px;
}

/* Marcador del compilador */
.marcador-tarjeta {
    border: 1px solid $border;
    background: $bg_elev;
    border-radius: 6px;
    padding: 0.55rem 0.8rem;
    text-align: center;
}
.marcador-tarjeta .valor {
    font-family: "Fira Code", Consolas, monospace;
    font-size: 1.3rem;
    font-weight: 600;
    color: $accent;
}
.marcador-tarjeta .etiqueta {
    font-size: 0.72rem;
    color: $text_muted;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
</style>
""")
st.markdown(CSS_TEMPLATE.substitute(**TEMA), unsafe_allow_html=True)

BASE_DIR = Path(__file__).parent

EJEMPLOS_ARCHIVO = {
    "ejemplo.py — if/else anidado": "ejemplo.py",
    "ejemplo_ampliado.py — clases, for, while, funciones": "ejemplo_ampliado.py",
    "ejemplo_extensiones.py — elif, break/continue, listas, +=": "ejemplo_extensiones.py",
}

EJEMPLOS_INLINE = {
    "error léxico — tabulaciones en vez de espacios": (
        "x = 3\n"
        "if x > 0:\n"
        "\tprint(\"error por tabulación\")\n"
    ),
    "error sintáctico — falta ':' tras el if": (
        "x = 3\n"
        "if x > 0\n"
        "    print(\"falta dos puntos\")\n"
    ),
}

OPCIONES_EJEMPLOS = [
    "— Seleccionar ejemplo —",
    *EJEMPLOS_ARCHIVO.keys(),
    *EJEMPLOS_INLINE.keys(),
]

CONTROL_KINDS = {"NEWLINE", "INDENT", "DEDENT", "EOF"}
KEYWORD_KINDS = set(KEYWORDS.values())

GUIA_SINTAXIS = [
    ("if ... :", "ronaldo ... messi"),
    ("elif ... :", "sino_ronaldo ... messi"),
    ("else:", "sino"),
    ("while ... :", "maradona ... pele"),
    ("for ... in ... :", "iniesta ... en ... xavi"),
    ("break / continue", "tarjeta_roja / tarjeta_amarilla"),
    ("def nombre(...):", "James nombre(...)"),
    ("class Nombre:", "madrid Nombre"),
    ("return", "modric"),
    ("=", "neymar"),
    ("+= / -= / *= / /=", "neymar ... += / -= / *= / /="),
    ("[a, b] / lista[i]", "[a, b] / lista[i]"),
    ("print(...)", "gritar(...)"),
    ("range(...)", "rango(...)"),
    ("True / False", "verdadero / falso"),
    ("and / or / not / in", "y / o / no / en"),
]


def obtener_contenido_ejemplo(nombre: str | None) -> str | None:
    if not nombre:
        return None
    if nombre in EJEMPLOS_INLINE:
        return EJEMPLOS_INLINE[nombre]
    archivo = EJEMPLOS_ARCHIVO.get(nombre)
    if archivo:
        ruta = BASE_DIR / archivo
        if ruta.exists():
            return ruta.read_text(encoding="utf-8")
    return None


# ---------------------------------------------------------------------------
# Estado de sesión
# ---------------------------------------------------------------------------

if "editor_python" not in st.session_state:
    ruta_inicial = BASE_DIR / "ejemplo.py"
    st.session_state.editor_python = (
        ruta_inicial.read_text(encoding="utf-8") if ruta_inicial.exists() else ""
    )

if "ultimo_archivo_subido" not in st.session_state:
    st.session_state.ultimo_archivo_subido = None

# Resultados que deben sobrevivir a un cambio de pestaña o de tema.
for _clave in ("salida_ejecucion", "error_ejecucion", "traduccion_resultado", "traduccion_error"):
    if _clave not in st.session_state:
        st.session_state[_clave] = None


def cargar_ejemplo():
    seleccion = st.session_state.get("selector_ejemplo")
    contenido = obtener_contenido_ejemplo(seleccion)
    if contenido is not None:
        st.session_state.editor_python = contenido


# ---------------------------------------------------------------------------
# Utilidades de compilación y visualización
# ---------------------------------------------------------------------------


def extraer_linea(mensaje: str) -> int | None:
    match = re.search(r"Línea (\d+)", mensaje)
    return int(match.group(1)) if match else None


def compilar(source: str) -> dict:
    """
    Ejecuta las 3 fases por separado para poder reportar en cuál ocurrió
    el error. Devuelve un dict con tokens, ast, codigo y/o error.
    """
    resultado = {
        "tokens": None,
        "ast": None,
        "codigo": None,
        "error": None,
        "fase_error": None,
        "linea_error": None,
    }

    # Fase 1: léxica
    try:
        tokens = tokenize(source)
        resultado["tokens"] = tokens
    except (SyntaxError, ValueError) as error:
        resultado["error"] = str(error)
        resultado["fase_error"] = "Léxica (tokenización)"
        resultado["linea_error"] = extraer_linea(str(error))
        return resultado

    # Fase 2: sintáctica
    try:
        programa = Parser(tokens).parse_program()
        resultado["ast"] = programa
    except (SyntaxError, ValueError) as error:
        resultado["error"] = str(error)
        resultado["fase_error"] = "Sintáctica (parsing)"
        resultado["linea_error"] = extraer_linea(str(error))
        return resultado

    # Fase 3: generación de código
    try:
        resultado["codigo"] = generate(programa)
    except (TypeError, ValueError) as error:
        resultado["error"] = str(error)
        resultado["fase_error"] = "Generación de código"
        resultado["linea_error"] = None
        return resultado

    return resultado


def render_barra_pipeline(resultado: dict) -> None:
    """Barra compacta con el estado de las 3 fases del compilador."""
    if resultado["tokens"] is not None:
        estado_lexico = "ok"
    elif resultado["fase_error"] == "Léxica (tokenización)":
        estado_lexico = "error"
    else:
        estado_lexico = "pendiente"

    if resultado["ast"] is not None:
        estado_sintactico = "ok"
    elif resultado["fase_error"] == "Sintáctica (parsing)":
        estado_sintactico = "error"
    else:
        estado_sintactico = "pendiente"

    if resultado["codigo"] is not None:
        estado_codegen = "ok"
    elif resultado["fase_error"] == "Generación de código":
        estado_codegen = "error"
    else:
        estado_codegen = "pendiente"

    etiquetas = {"ok": "OK", "error": "ERROR", "pendiente": "—"}
    fases = [
        ("1. Análisis léxico", estado_lexico),
        ("2. Análisis sintáctico", estado_sintactico),
        ("3. Generación de código", estado_codegen),
    ]

    partes = []
    for indice, (nombre, estado) in enumerate(fases):
        if indice > 0:
            partes.append('<span class="pipeline-sep">&rarr;</span>')
        clase = estado if estado in ("ok", "error") else ""
        partes.append(
            f'<span class="pipeline-stage {clase}">{nombre}: {etiquetas[estado]}</span>'
        )

    st.markdown(f'<div class="pipeline-bar">{"".join(partes)}</div>', unsafe_allow_html=True)


def ejecutar_paso_a_paso(resultado: dict) -> None:
    """Anima la compilación fase por fase, pensado para grabar la demo.
    No repite el código generado (ya es visible en el panel derecho);
    solo resume cuántos tokens/sentencias se produjeron en cada fase."""
    with st.status("Ejecutando el pipeline paso a paso…", expanded=True) as estado:
        st.write("**1. Análisis léxico**")
        time.sleep(0.35)
        if resultado["tokens"] is None:
            st.write(f"Detenido: {resultado['error']}")
            estado.update(label="Compilación detenida — fase léxica", state="error")
            return
        st.write(f"{len(resultado['tokens'])} tokens generados.")

        time.sleep(0.2)
        st.write("**2. Análisis sintáctico**")
        time.sleep(0.35)
        if resultado["ast"] is None:
            st.write(f"Detenido: {resultado['error']}")
            estado.update(label="Compilación detenida — fase sintáctica", state="error")
            return
        st.write(f"{len(resultado['ast'])} sentencias raíz armadas en el AST.")

        time.sleep(0.2)
        st.write("**3. Generación de código**")
        time.sleep(0.35)
        if resultado["codigo"] is None:
            st.write(f"Detenido: {resultado['error']}")
            estado.update(label="Compilación detenida — generación de código", state="error")
            return
        lineas_generadas = resultado["codigo"].count("\n") + 1
        st.write(f"{lineas_generadas} líneas de Fútbol-Lang generadas (ver panel de salida).")
        estado.update(label="Pipeline completo", state="complete")


def clase_token(kind: str) -> str:
    if kind in KEYWORD_KINDS:
        return "tok-kw"
    if kind == "STRING":
        return "tok-str"
    if kind == "NUMBER":
        return "tok-num"
    if kind in ("OP", "AUG_OP"):
        return "tok-op"
    if kind in CONTROL_KINDS:
        return "tok-ctrl"
    return ""


def render_flujo_tokens(tokens: list) -> None:
    """Renderiza los tokens agrupados por línea como chips coloreados."""
    por_linea: dict[int, list] = {}
    for token in tokens:
        por_linea.setdefault(token.line, []).append(token)

    filas_html = []
    for linea, lista in por_linea.items():
        chips = []
        for t in lista:
            clase = clase_token(t.kind)
            valor_txt = html.escape(t.value) if t.value != "" else ""
            if valor_txt:
                chips.append(
                    f'<span class="tok {clase}"><span>{valor_txt}</span>'
                    f'<span class="tok-kind">{html.escape(t.kind)}</span></span>'
                )
            else:
                chips.append(f'<span class="tok {clase}">{html.escape(t.kind)}</span>')
        filas_html.append(
            f'<div class="token-line"><span class="token-lineno">{linea:>3}</span>'
            f'{"".join(chips)}</div>'
        )

    st.markdown(f'<div class="token-stream">{"".join(filas_html)}</div>', unsafe_allow_html=True)


def render_tabla_html(filas: list[dict], max_height: int = 400) -> None:
    """Tabla HTML propia (en vez de st.dataframe, que dibuja en un <canvas>
    y por eso ignora el CSS del tema y siempre se ve con la paleta oscura
    base de config.toml). Responde al 100% a los 3 temas."""
    if not filas:
        st.caption("Sin datos para mostrar.")
        return

    columnas = list(filas[0].keys())
    encabezado = "".join(f"<th>{html.escape(str(c))}</th>" for c in columnas)
    filas_html = []
    for fila in filas:
        celdas = "".join(f"<td>{html.escape(str(fila.get(c, '')))}</td>" for c in columnas)
        filas_html.append(f"<tr>{celdas}</tr>")

    tabla = (
        f'<div class="tabla-html-wrap" style="max-height:{max_height}px;">'
        f'<table class="tabla-html"><thead><tr>{encabezado}</tr></thead>'
        f'<tbody>{"".join(filas_html)}</tbody></table></div>'
    )
    st.markdown(tabla, unsafe_allow_html=True)


def extraer_simbolos(programa: list) -> list[dict]:
    """Recorre el AST para construir una tabla de símbolos básica."""
    simbolos = []
    vistos = set()

    def registrar(nombre: str, categoria: str, ambito: str, detalle: str = "—"):
        clave = (nombre, categoria, ambito)
        if clave not in vistos:
            vistos.add(clave)
            simbolos.append({
                "Símbolo": nombre,
                "Categoría": categoria,
                "Ámbito": ambito,
                "Detalle": detalle,
            })

    def recorrer(nodos: list, ambito: str):
        for nodo in nodos:
            if isinstance(nodo, ClassDef):
                registrar(nodo.name, "Clase", ambito)
                recorrer(nodo.body, f"clase {nodo.name}")
            elif isinstance(nodo, FunctionDef):
                params = ", ".join(nodo.parameters) if nodo.parameters else "sin parámetros"
                registrar(nodo.name, "Función / Método", ambito, params)
                for p in nodo.parameters:
                    registrar(p, "Parámetro", f"{ambito} -> {nodo.name}" if ambito != "global" else f"def {nodo.name}")
                recorrer(nodo.body, f"{ambito} -> {nodo.name}" if ambito != "global" else f"def {nodo.name}")
            elif isinstance(nodo, (Assign, AugAssign)):
                if isinstance(nodo.target, Name):
                    registrar(nodo.target.value, "Variable", ambito)
            elif hasattr(nodo, "body") and isinstance(nodo.body, list):
                recorrer(nodo.body, ambito)
                if hasattr(nodo, "elifs"):
                    for rama in nodo.elifs:
                        recorrer(rama.body, ambito)
                if hasattr(nodo, "else_body") and nodo.else_body:
                    recorrer(nodo.else_body, ambito)

    recorrer(programa, "global")
    return simbolos


def nodo_a_dict(nodo):
    """Convierte recursivamente cualquier nodo @dataclass (y listas/valores
    simples) en estructuras serializables para JSON, sin acoplarse a los
    nombres concretos de los nodos de parser.py."""
    if dataclasses.is_dataclass(nodo):
        datos = {"_tipo": type(nodo).__name__}
        for campo in dataclasses.fields(nodo):
            datos[campo.name] = nodo_a_dict(getattr(nodo, campo.name))
        return datos
    if isinstance(nodo, list):
        return [nodo_a_dict(item) for item in nodo]
    return nodo


def arbol_ascii(nodo, prefijo: str = "", es_ultimo: bool = True, es_raiz: bool = True) -> list[str]:
    lineas = []

    if dataclasses.is_dataclass(nodo):
        etiqueta = type(nodo).__name__
        campos = dataclasses.fields(nodo)
        hijos = []
        for campo in campos:
            valor = getattr(nodo, campo.name)
            if dataclasses.is_dataclass(valor) or (
                isinstance(valor, list) and valor and any(dataclasses.is_dataclass(v) for v in valor)
            ):
                hijos.append((campo.name, valor))
            elif isinstance(valor, list):
                if valor:
                    hijos.append((campo.name, valor))
            else:
                etiqueta += f"  {campo.name}={valor!r}"

        conector = "" if es_raiz else ("└── " if es_ultimo else "├── ")
        lineas.append(f"{prefijo}{conector}{etiqueta}")

        nuevo_prefijo = prefijo if es_raiz else prefijo + ("    " if es_ultimo else "│   ")

        for indice, (nombre_campo, valor) in enumerate(hijos):
            ultimo_hijo = indice == len(hijos) - 1
            if isinstance(valor, list):
                conector_lista = "└── " if ultimo_hijo else "├── "
                lineas.append(f"{nuevo_prefijo}{conector_lista}{nombre_campo}: [{len(valor)}]")
                prefijo_lista = nuevo_prefijo + ("    " if ultimo_hijo else "│   ")
                for i, elemento in enumerate(valor):
                    es_ultimo_elemento = i == len(valor) - 1
                    lineas.extend(
                        arbol_ascii(elemento, prefijo_lista, es_ultimo_elemento, es_raiz=False)
                    )
            else:
                lineas.append(
                    f"{nuevo_prefijo}{'└── ' if ultimo_hijo else '├── '}{nombre_campo}:"
                )
                prefijo_valor = nuevo_prefijo + ("    " if ultimo_hijo else "│   ")
                lineas.extend(arbol_ascii(valor, prefijo_valor, True, es_raiz=False))
    else:
        conector = "" if es_raiz else ("└── " if es_ultimo else "├── ")
        lineas.append(f"{prefijo}{conector}{nodo!r}")

    return lineas


def escapar_dot(texto: str) -> str:
    return (
        texto.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
    )


def construir_graphviz(programa, tema: dict) -> str:
    """Genera una definición DOT recorriendo el AST con un contador de ids
    propio, estilizada según el tema visual activo, sin depender de un
    paquete graphviz instalado en Python."""
    lineas = [
        "digraph AST {",
        '  bgcolor="transparent";',
        f'  edge [color="{tema["text_muted"]}", fontcolor="{tema["text_muted"]}", '
        f'fontname="Consolas", fontsize=10];',
        f'  node [shape=box, fontname="Consolas", fontsize=11, style="rounded,filled", '
        f'color="{tema["border"]}", fillcolor="{tema["bg_elev"]}", fontcolor="{tema["text"]}"];',
    ]
    contador = {"n": 0}

    def nuevo_id() -> str:
        contador["n"] += 1
        return f"n{contador['n']}"

    def visitar(nodo) -> str:
        mi_id = nuevo_id()
        if dataclasses.is_dataclass(nodo):
            etiqueta = type(nodo).__name__
            simples = []
            hijos = []
            for campo in dataclasses.fields(nodo):
                valor = getattr(nodo, campo.name)
                if dataclasses.is_dataclass(valor):
                    hijos.append((campo.name, [valor]))
                elif isinstance(valor, list):
                    if valor and any(dataclasses.is_dataclass(v) for v in valor):
                        hijos.append((campo.name, valor))
                    elif valor:
                        simples.append(f"{campo.name}={valor!r}")
                else:
                    simples.append(f"{campo.name}={valor!r}")
            lineas_etiqueta = [escapar_dot(etiqueta), *(escapar_dot(s) for s in simples)]
            etiqueta_completa = "\\n".join(lineas_etiqueta)
            color_borde = tema["info"] if hijos else tema["accent"]
            lineas.append(f'  {mi_id} [label="{etiqueta_completa}", color="{color_borde}"];')
            for nombre_campo, lista_hijos in hijos:
                for hijo in lista_hijos:
                    hijo_id = visitar(hijo)
                    lineas.append(f'  {mi_id} -> {hijo_id} [label="{escapar_dot(nombre_campo)}"];')
        else:
            lineas.append(f'  {mi_id} [label="{escapar_dot(repr(nodo))}", shape=plaintext];')
        return mi_id

    raiz_id = nuevo_id()
    lineas.append(f'  {raiz_id} [label="Programa", color="{tema["op_c"]}", fillcolor="{tema["bg_elev2"]}"];')
    for sentencia in programa:
        hijo_id = visitar(sentencia)
        lineas.append(f"  {raiz_id} -> {hijo_id};")

    lineas.append("}")
    return "\n".join(lineas)


def ejecutar_python_real(codigo_fuente: str) -> tuple[str, str | None]:
    """Ejecuta el código Python ORIGINAL (no el esotérico) en un entorno
    aislado y captura su stdout. No es un sandbox de seguridad: solo
    pensado para ejecutar el propio código del estudiante durante la
    demo, con manejo de excepciones y un límite de tiempo básico."""
    buffer = io.StringIO()
    entorno = {"__builtins__": __builtins__}
    try:
        with contextlib.redirect_stdout(buffer):
            codigo_compilado = compile(codigo_fuente, "<entrada>", "exec")
            exec(codigo_compilado, entorno)  # noqa: S102
        return buffer.getvalue(), None
    except Exception as error:  # noqa: BLE001
        return buffer.getvalue(), f"{type(error).__name__}: {error}"


def ejecutar_con_limite(codigo_fuente: str, limite_segundos: float = 3.0) -> tuple[str, str | None]:
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        futuro = executor.submit(ejecutar_python_real, codigo_fuente)
        try:
            return futuro.result(timeout=limite_segundos)
        except concurrent.futures.TimeoutError:
            return "", f"Tiempo de ejecución excedido ({limite_segundos:g}s) — posible bucle infinito."


# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------

col_titulo, col_modo = st.columns([2.6, 1.4], vertical_alignment="center")
with col_titulo:
    st.title("⚽ Transpilador Python → Fútbol-Lang")
    st.caption("Análisis léxico · Análisis sintáctico (AST) · Generación de código")
with col_modo:
    if hasattr(st, "segmented_control"):
        modo = st.segmented_control(
            "Modo",
            ["Python → Esotérico", "Esotérico → Python"],
            default="Python → Esotérico",
            key="modo_seleccionado",
            label_visibility="collapsed",
        )
        if not modo:
            modo = "Python → Esotérico"
    else:
        modo = st.radio(
            "Modo",
            ["Python → Esotérico", "Esotérico → Python"],
            horizontal=True,
            label_visibility="collapsed",
        )

st.divider()

# ---------------------------------------------------------------------------
# MODO 1: Python → Esotérico
# ---------------------------------------------------------------------------

if modo == "Python → Esotérico":

    col_sel, col_restaurar, col_upload = st.columns([3, 1.2, 1])
    with col_sel:
        st.selectbox(
            "Ejemplo",
            OPCIONES_EJEMPLOS,
            key="selector_ejemplo",
            on_change=cargar_ejemplo,
            label_visibility="collapsed",
        )
    with col_restaurar:
        if st.button("Restaurar ejemplo", width="stretch"):
            # Recarga el contenido del ejemplo seleccionado aunque el editor
            # ya se haya modificado o se haya subido otro archivo encima.
            cargar_ejemplo()
    with col_upload:
        with st.popover("Cargar archivo .py", width="stretch"):
            archivo_subido = st.file_uploader("Selecciona un archivo", type=["py", "txt"])
            if archivo_subido is not None:
                firma_archivo = (archivo_subido.name, archivo_subido.size)
                if st.session_state.ultimo_archivo_subido != firma_archivo:
                    st.session_state.editor_python = archivo_subido.read().decode("utf-8")
                    st.session_state.ultimo_archivo_subido = firma_archivo
            else:
                st.session_state.ultimo_archivo_subido = None

    columna_entrada, columna_salida = st.columns(2, gap="medium")

    with columna_entrada:
        st.subheader("Código fuente (Python)")
        codigo_fuente = st.text_area(
            "Editor",
            height=380,
            key="editor_python",
            label_visibility="collapsed",
        )
        col_btn_1, col_btn_2 = st.columns(2)
        with col_btn_1:
            compilar_clic = st.button("Compilar", type="primary", width="stretch")
        with col_btn_2:
            paso_a_paso_clic = st.button("Paso a paso", width="stretch")

    # Compilación reactiva: se recalcula con cada cambio; los botones sirven
    # para disparar feedback explícito (toast) o la animación durante la demo.
    resultado = compilar(codigo_fuente)

    if compilar_clic:
        if resultado["error"]:
            st.toast(f"Error en fase: {resultado['fase_error']}")
        else:
            st.toast("Compilado correctamente")

    with columna_salida:
        st.subheader("Código generado (Fútbol-Lang)")
        if resultado["error"]:
            with st.container(height=380):
                st.caption("Sin salida: corrige el error para ver el código generado.")
        else:
            with st.container(height=380):
                st.code(resultado["codigo"], language="python")
            col_meta, col_dl = st.columns([2, 1])
            with col_meta:
                lineas_entrada = codigo_fuente.count("\n") + 1 if codigo_fuente else 0
                st.caption(
                    f"Líneas: {lineas_entrada} · Tokens: {len(resultado['tokens'])} "
                    f"· Sentencias AST: {len(resultado['ast'])}"
                )
            with col_dl:
                st.download_button(
                    "Descargar (.fut)",
                    data=resultado["codigo"],
                    file_name="salida.fut",
                    mime="text/plain",
                    width="stretch",
                )

    render_barra_pipeline(resultado)

    if paso_a_paso_clic:
        ejecutar_paso_a_paso(resultado)

    # -----------------------------------------------------------------
    # Marcador del compilador: resumen técnico compacto
    # -----------------------------------------------------------------
    if not resultado["error"]:
        simbolos_resumen = extraer_simbolos(resultado["ast"])
        lineas_entrada = codigo_fuente.count("\n") + 1 if codigo_fuente else 0
        marcador = [
            ("Líneas", lineas_entrada),
            ("Tokens", len(resultado["tokens"])),
            ("Símbolos", len(simbolos_resumen)),
            ("Instrucciones", len(resultado["ast"])),
        ]
        cols_marcador = st.columns(4)
        for columna, (etiqueta, valor) in zip(cols_marcador, marcador):
            with columna:
                st.markdown(
                    f'<div class="marcador-tarjeta"><div class="valor">{valor}</div>'
                    f'<div class="etiqueta">{etiqueta}</div></div>',
                    unsafe_allow_html=True,
                )
        st.write("")

    # -----------------------------------------------------------------
    # Bloque de error (visible, con fase y línea resaltada)
    # -----------------------------------------------------------------
    if resultado["error"]:
        st.markdown(
            f'<div class="error-box"><b>Fase: {html.escape(resultado["fase_error"])}</b><br>'
            f'{html.escape(resultado["error"])}</div>',
            unsafe_allow_html=True,
        )

        if resultado["linea_error"]:
            lineas_fuente = codigo_fuente.splitlines()
            numero_linea = resultado["linea_error"]
            inicio = max(0, numero_linea - 3)
            fin = min(len(lineas_fuente), numero_linea + 2)

            st.markdown("**Línea resaltada:**")
            bloque = []
            for i in range(inicio, fin):
                marca = ">> " if (i + 1) == numero_linea else "   "
                contenido_linea = lineas_fuente[i] if i < len(lineas_fuente) else ""
                bloque.append(f"{marca}{i + 1:>3} | {contenido_linea}")
            st.code("\n".join(bloque), language="text")

    st.divider()

    # -----------------------------------------------------------------
    # Pestañas de fases
    # -----------------------------------------------------------------
    tab_tokens, tab_ast, tab_ejecucion, tab_guia = st.tabs(
        ["Análisis léxico", "Árbol sintáctico (AST)", "Ejecución", "Referencia del lenguaje"]
    )

    with tab_tokens:
        if resultado["tokens"] is None:
            st.info("No hay tokens disponibles: corrige el error léxico primero.")
        else:
            tokens = resultado["tokens"]

            conteo = {}
            for t in tokens:
                conteo[t.kind] = conteo.get(t.kind, 0) + 1
            resumen = [
                {"Tipo": tipo, "Cantidad": cantidad}
                for tipo, cantidad in sorted(conteo.items(), key=lambda par: -par[1])
            ]

            col_filtro_1, col_filtro_2 = st.columns([1, 2])
            with col_filtro_1:
                ocultar_control = st.checkbox(
                    "Ocultar tokens de control (NEWLINE, INDENT, DEDENT, EOF)",
                    value=False,
                )
            tokens_filtrados = [
                t for t in tokens if not (ocultar_control and t.kind in CONTROL_KINDS)
            ]
            tipos_disponibles = sorted({t.kind for t in tokens_filtrados})
            with col_filtro_2:
                tipos_seleccionados = st.multiselect(
                    "Filtrar por tipo",
                    options=tipos_disponibles,
                    default=[],
                    placeholder="Todos los tipos",
                )
            if tipos_seleccionados:
                tokens_filtrados = [t for t in tokens_filtrados if t.kind in tipos_seleccionados]

            filas = [
                {
                    "Línea": t.line,
                    "Tipo (kind)": t.kind,
                    "Valor (value)": t.value if t.value != "" else "—",
                    "Indentación (indentation)": t.indentation,
                }
                for t in tokens_filtrados
            ]

            vista_flujo, vista_tabla = st.tabs(["Flujo visual por línea", "Tabla detallada"])

            with vista_flujo:
                render_flujo_tokens(tokens_filtrados)
                st.caption(f"Mostrando {len(tokens_filtrados)} de {len(tokens)} tokens")

            with vista_tabla:
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    render_tabla_html(filas, max_height=400)
                with col_b:
                    st.markdown("**Resumen por tipo**")
                    render_tabla_html(resumen, max_height=400)

    with tab_ast:
        if resultado["ast"] is None:
            st.info("No hay AST disponible: corrige el error de la fase léxica/sintáctica primero.")
        elif not resultado["ast"]:
            st.info("El programa no contiene instrucciones todavía.")
        else:
            programa = resultado["ast"]

            sub_grafo, sub_ascii, sub_simbolos, sub_json = st.tabs(
                ["Diagrama Graphviz", "Árbol ASCII", "Tabla de símbolos", "JSON (colapsable)"]
            )

            with sub_grafo:
                dot = construir_graphviz(programa, TEMA)
                try:
                    st.graphviz_chart(dot, width="stretch")
                except Exception:
                    st.warning("Graphviz no está disponible en este entorno; definición DOT:")
                    st.code(dot, language="dot")

            with sub_ascii:
                lineas_arbol = ["Programa"]
                for i, sentencia in enumerate(programa):
                    lineas_arbol.extend(
                        arbol_ascii(sentencia, "", i == len(programa) - 1, es_raiz=False)
                    )
                st.code("\n".join(lineas_arbol), language="text")

            with sub_simbolos:
                simbolos = extraer_simbolos(programa)
                if simbolos:
                    render_tabla_html(simbolos, max_height=420)
                else:
                    st.info("No se detectaron declaraciones de clases, funciones o variables.")

            with sub_json:
                estructura = [nodo_a_dict(sentencia) for sentencia in programa]
                st.json(estructura)

    with tab_ejecucion:
        st.caption(
            "Ejecuta el código Python ORIGINAL (no el esotérico) y muestra su salida estándar real "
            "(entorno de confianza, sin aislamiento fuerte — solo para el código propio durante la demo)."
        )
        if st.button("Ejecutar Python (ver salida)"):
            salida, error_exec = ejecutar_con_limite(codigo_fuente)
            st.session_state["salida_ejecucion"] = salida
            st.session_state["error_ejecucion"] = error_exec

        if st.session_state["salida_ejecucion"] is not None or st.session_state["error_ejecucion"]:
            if st.session_state["error_ejecucion"]:
                st.markdown(
                    f'<div class="error-box"><b>Error de ejecución:</b> '
                    f'{html.escape(st.session_state["error_ejecucion"])}</div>',
                    unsafe_allow_html=True,
                )
            texto_terminal = st.session_state["salida_ejecucion"] or "(sin salida impresa por consola)"
            st.markdown(
                f'<div class="terminal-output">{html.escape(texto_terminal)}</div>',
                unsafe_allow_html=True,
            )

    with tab_guia:
        st.caption("Equivalencia entre la sintaxis de Python aceptada y el lenguaje esotérico de fútbol.")
        render_tabla_html(
            [{"Python": py, "Esotérico": eso} for py, eso in GUIA_SINTAXIS],
            max_height=420,
        )

# ---------------------------------------------------------------------------
# MODO 2: Esotérico → Python (usa ejecutar.py, hecho por el compañero)
# ---------------------------------------------------------------------------

else:
    st.subheader("Traductor inverso")
    st.caption("Traduce lenguaje esotérico de fútbol a Python usando `ejecutar.traducir`.")

    codigo_esoterico = st.text_area(
        "Código fuente (esotérico)",
        height=250,
        placeholder="neymar x = 3\nronaldo x > 0 messi\n    gritar(\"positivo\")\nfin",
    )

    if st.button("Traducir a Python", type="primary"):
        try:
            codigo_py, _mapa_lineas = traducir(codigo_esoterico)
            st.session_state["traduccion_resultado"] = codigo_py
            st.session_state["traduccion_error"] = None
        except SyntaxError as error:
            st.session_state["traduccion_resultado"] = None
            st.session_state["traduccion_error"] = str(error)

    if st.session_state["traduccion_error"]:
        st.markdown(
            f'<div class="error-box"><b>Error de traducción:</b> '
            f'{html.escape(st.session_state["traduccion_error"])}</div>',
            unsafe_allow_html=True,
        )
    if st.session_state["traduccion_resultado"]:
        st.code(st.session_state["traduccion_resultado"], language="python")
