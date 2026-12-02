# Reporte técnico — Transpilador Python → Lenguaje esotérico ("Fútbol-Lang")

  

**Curso:** Compiladores — Universidad Nacional de Colombia

**Repositorio:** `Lenguaje_esoterico_compiladores`

**Entrega:** Proyecto final — 2 de diciembre de 2026

---
  
## 1. Descripción del problema y de la aplicación de compiladores abordada


El proyecto implementa un **transpilador** (traductor fuente-a-fuente) que toma un subconjunto del lenguaje Python y lo traduce a un **lenguaje esotérico en español** cuyas palabras clave están inspiradas en el fútbol (`neymar`, `ronaldo`, `messi`, `maradona`, `iniesta`, `James`, `madrid`, `modric`, `gritar`, etc.). El problema de compiladores abordado es, por tanto, el de **análisis léxico, análisis sintáctico y generación de código** para un lenguaje de propósito general reducido, siguiendo la secuencia clásica de fases:

```

código fuente (.py) → lexer → tokens → parser → AST → codegen → programa esotérico (.eso)

```

  
A esto se añade un segundo problema de compiladores: la **ejecución** del lenguaje esotérico generado. En lugar de interpretar el AST directamente, el proyecto implementa `ejecutar.py`,que vuelve a traducir el `.eso` a Python válido mediante sustitución léxica de palabras clave y seguimiento de bloques con una pila, y luego compila y ejecuta ese Python con `compile()` / `exec()` dentro de un espacio de nombres restringido. Esto convierte al proyecto en un caso de **traducción bidireccional controlada**: Python → esotérico (fase de "ida", con AST explícito) y esotérico → Python ejecutable (fase de "vuelta", basada en reconocimiento léxico de palabras de bloque, sin AST).
  
---
## 2. Arquitectura y decisiones principales de diseño

### 2.1 Componentes del sistema
  
| Módulo               | Responsabilidad                                                                                                                                                                                                                                                                                         |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `lexer.py`           | Análisis léxico. Tokeniza el código Python de entrada con una única expresión regular combinada (`TOKEN_PATTERN`) y maneja la indentación con una pila (`indentation_stack`), emitiendo tokens `INDENT`/`DEDENT` al estilo del tokenizador de CPython.                                                  |
| `parser.py`          | Análisis sintáctico descendente recursivo (*recursive descent*). Construye un AST representado con `dataclasses` de Python (`Assign`, `If`, `While`, `For`, `FunctionDef`, `ClassDef`, `BinaryOp`, etc.).                                                                                               |
| `codegen.py`         | Generación de código: recorre el AST con funciones `generate_expression` / `generate_statement` y emite las plantillas de texto del lenguaje esotérico.                                                                                                                                                 |
| `main.py`            | Orquesta la fase de traducción (`lexer → parser → codegen`) como programa de línea de comandos.                                                                                                                                                                                                         |
| `ejecutar.py`        | Ejecutor del lenguaje esotérico: traduce el `.eso` de vuelta a Python mediante sustitución de palabras y una pila de bloques, y lo ejecuta con `exec()` sobre un conjunto restringido de funciones (`FUNCIONES_PERMITIDAS`). Mapea los errores de ejecución a la línea original del programa esotérico. |
| `app.py`             | Interfaz gráfica (Streamlit) que reutiliza `lexer.py`, `parser.py` y `codegen.py` sin modificarlos, agregando visualización del pipeline.                                                                                                                                                               |
| `test_compilador.py` | Suite de pruebas unitarias (`unittest`) sobre el lexer, el parser y el codegen.                                                                                                                                                                                                                         |

### 2.2 Decisiones de diseño principales

  

1. **Separación estricta en fases independientes y testeables.** Cada fase (lexer, parser, codegen) es un módulo independiente con una función/clase de entrada clara, lo que permite probar cada una por separado y hace explícito el pipeline clásico de un compilador.
2. **AST con `dataclasses`.** Se eligió representar cada nodo del AST como una `dataclass` (en vez de, por ejemplo, tuplas o diccionarios), priorizando legibilidad y facilidad de depuración sobre rendimiento.
3. **Parser por descenso recursivo con jerarquía de precedencia explícita para expresiones.** El orden `or < and < not < comparación < suma < producto < potencia < postfijo (llamadas, atributos, índices) < átomo` se implementa como una cadena de métodos (`parse_or → parse_and → parse_not → ...`), un patrón estándar en compiladores didácticos.
4. **Indentación estilo Python con pila, en lugar de bloques delimitados por llaves.** Se decidió mantener la sintaxis de entrada idéntica a Python (incluyendo la prohibición de tabuladores, verificada con una excepción explícita) para que el "subconjunto de Python" sea literalmente compatible con el intérprete real de Python.

5. **El ejecutor NO reutiliza el lexer/parser del traductor.** `ejecutar.py` implementa su propio mini-traductor basado en expresiones regulares y una pila de bloques (`pila`), en vez de invocar `tokenize`/`Parser` sobre el `.eso`. Esta fue una decisión de simplicidad/tiempo de desarrollo, pero introduce una **divergencia de mantenimiento**: cualquier palabra clave nueva agregada en `codegen.py` debe añadirse también, por separado, en `ejecutar.py`. Esta divergencia se materializó como un defecto real, descrito en la sección 5.

6. **Sandboxing del ejecutor.** `ejecutar.py` no usa `__builtins__` completo de Python; define `FUNCIONES_PERMITIDAS` con una lista blanca de funciones (`print`, `range`, `len`, `int`, `float`, `str`, `bool`, `abs`, `min`, `max`, `round`, `input`, `__build_class__`), una decisión deliberada de seguridad/control de alcance del lenguaje ejecutado.

7. **Capa de presentación desacoplada del núcleo.** `app.py` declara explícitamente en su docstring que "solo orquesta la interfaz" y que "toda la lógica de compilación... se importa tal cual, sin modificarla", es decir, el núcleo del compilador es agnóstico de si se invoca desde CLI (`main.py`) o desde la GUI.

8. **Manejo de errores por línea de código fuente.** Tanto `lexer.py`/`parser.py` (con `SyntaxError(f"Línea {n}: ...")`) como `ejecutar.py` (que mantiene un `mapa` de línea traducida → línea original) priorizan que los mensajes de error siempre apunten a la línea del archivo que el usuario escribió, no a una línea intermedia generada.

---
  
## 3. Descripción de la extensión (o extensiones) implementadas

Se realizaron **dos aportes** claramente identificables en el código:
### 3.1 Extensión A — Creacion de el lenguaje esoterico (aporte principal)
  
Se creo y se amplio el subconjunto de Python reconocido, originalmente limitado a asignaciones simples, `if`/`else`, `while`, `for`, `def`, `class` y `return`, agregando:
## Tabla de traducción

| Python                                          | Lenguaje esotérico                          |
| ----------------------------------------------- | ------------------------------------------- |
| `x = valor`                                     | `neymar x = valor`                          |
| `x += v` (`-=`, `*=`, `/=`)                     | `neymar x += v` (`-=`, `*=`, `/=`)          |
| `if cond:`                                      | `ronaldo cond messi`                        |
| `elif cond:`                                    | `sino_ronaldo cond messi`                   |
| `else:`                                         | `sino`                                      |
| fin de `if` / `while` / `for` / `def` / `class` | `fin`                                       |
| `while cond:`                                   | `maradona cond pele`                        |
| `for v in iterable:`                            | `iniesta v en iterable xavi`                |
| `break`                                         | `tarjeta_roja`                              |
| `continue`                                      | `tarjeta_amarilla`                          |
| `def f(a, b):`                                  | `James f(a, b)`                             |
| `class C:`                                      | `madrid C`                                  |
| `return expr`                                   | `modric expr`                               |
| `print(...)`                                    | `gritar(...)`                               |
| `range(...)`                                    | `rango(...)`                                |
| `True` / `False`                                | `verdadero` / `falso`                       |
| `and` / `or` / `not`                            | `y` / `o` / `no`                            |
| `in`                                            | `en`                                        |
| `[a, b]`, `lista[i]`                            | `[a, b]`, `lista[i]` (sin cambios)          |
    
Al realizarse la extensión tocó las **tres fases** del traductor:

  

- `lexer.py`: se añadieron los tokens `ELIF`, `BREAK`, `CONTINUE` (como palabras reservadas), `AUG_OP` (con una nota explícita en el propio archivo indicando que debe emparejarse **antes** que `OP` para que `+=` no se tokenice como `+` y `=` sueltos) y `LBRACKET`/`RBRACKET`.
- `parser.py`: se añadieron los nodos `ElifBranch`, `Break`, `Continue`, `ListLiteral`, `Subscript`, `AugAssign`; `parse_if` ahora reconoce una cadena de `elif` con la misma indentación que el `if` original antes de buscar un `else`; `parse_postfix` admite encadenamiento arbitrario de llamadas, atributos e índices (`a.b[0](x)[1]`, etc.); y `parse_statement` valida que el destino de una asignación compuesta sea un `Name`, `Attribute` o `Subscript` válido (y lanza `SyntaxError` en caso contrario).
- `codegen.py`: cada nodo nuevo tiene su propia plantilla de generación de texto (`sino_ronaldo ... messi`, `tarjeta_roja`, `tarjeta_amarilla`, listas e índices con la misma sintaxis de corchetes, y el operador compuesto preservado literalmente).

### 3.2 Extensión B — Entorno interactivo de visualización del pipeline (GUI con Streamlit)

  

`app.py` agrega una interfaz web (Streamlit) que convierte el traductor de línea de comandos en un pequeño IDE educativo para el lenguaje, pensado para cumplir el requisito de la guía de "visualizar lo que ocurre en las fases relevantes". Entre sus funciones (verificadas por lectura directa del código):

  

- Carga de código por archivo (`st.file_uploader`) o editor en pantalla (`st.text_area`), y ejemplos predefinidos (`cargar_ejemplo`).

- Compilación con resaltado de errores por línea y una barra de progreso del pipeline (`render_barra_pipeline`).

- Ejecución **paso a paso** de las fases (`ejecutar_paso_a_paso`).

- Visualización del flujo de tokens, incluyendo una vista de tabla detallada y una vista de flujo visual coloreado por tipo de token (`render_flujo_tokens`, `clase_token`).

- Visualización del AST de dos formas: como árbol ASCII (`arbol_ascii`) y como grafo Graphviz en formato DOT (`construir_graphviz`), además de una tabla de símbolos extraída del AST (`extraer_simbolos`) y una vista JSON del árbol (`nodo_a_dict`).

- Descarga del código esotérico generado (`st.download_button`) y un botón para **ejecutar el Python real** del archivo de entrada con límite de tiempo (`ejecutar_con_limite`, con `concurrent.futures` para aplicar un *timeout*), útil para comparar la salida del programa Python original contra la del programa traducido.

- Un **modo 2** ("esotérico → Python") ya cableado en la interfaz pero que depende de un módulo `reverse_codegen.py` que **todavía no existe** en el repositorio; el propio código lo marca como un punto de integración pendiente para otro integrante del equipo (ver limitaciones).
  
---
## 4. Pruebas realizadas y resultados

### 4.1 Pruebas automatizadas (`test_compilador.py`)

Se ejecutó la suite completa con `python -m unittest test_compilador.py -v` sobre Python 3.12.3.

**Resultado: 17/17 pruebas pasaron (`OK`).**
  
| Clase de prueba                        | Qué valida                                                                                                                                                                                     | Resultado |
| -------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| `TestNoRegresion` (2 pruebas)          | Que `ejemplo.py` y `ejemplo_ampliado.py` sigan compilando **exactamente igual** que antes de ampliar la gramática (comparación carácter a carácter contra la salida documentada en el README). | ✅         |
| `TestElif` (2 pruebas)                 | Cadenas `if/elif/elif/else` generan `sino_ronaldo` por cada rama y un único `fin` final.                                                                                                       | ✅         |
| `TestControlDeFlujo` (1 prueba)        | `break`/`continue` generan `tarjeta_roja`/`tarjeta_amarilla`.                                                                                                                                  | ✅         |
| `TestListasEIndexacion` (5 pruebas)    | Listas literales (incluida la vacía), lectura indexada, indexación encadenada y asignación a un índice.                                                                                        | ✅         |
| `TestAsignacionCompuesta` (2 pruebas)  | Las cuatro variantes (`+= -= *= /=`) y su uso sobre atributos (`self.x`) e índices (`a[0]`).                                                                                                   | ✅         |
| `TestExtensionesIntegradas` (1 prueba) | El ejemplo integrador compila sin errores y contiene todas las construcciones nuevas.                                                                                                          | ✅         |
| `TestErrores` (4 pruebas)              | Error léxico por tabuladores, error sintáctico por `:` faltante, `elif` mal indentado (tratado como identificador no reconocido) y destino inválido en asignación compuesta (`1 += 1`).        | ✅         |
  
### 4.2 Pruebas manuales extremo-a-extremo (traducción + ejecución)

  
Adicionalmente se verificó manualmente el flujo completo `main.py` → `ejecutar.py`:
  
| Caso                                                 | Comando                                             | Resultado                                                                       |
| ---------------------------------------------------- | --------------------------------------------------- | ------------------------------------------------------------------------------- |
| Ejemplo básico (condicionales anidados)              | `python main.py ejemplo.py \| python ejecutar.py -` | ✅ Salida `grande` / `positivo`, igual a la documentada en el README.            |
| Ejemplo ampliado (clases, funciones, `for`, `while`) | ídem con `ejemplo_ampliado.py`                      | ✅ Salida `Hola, equipo` / `1 2 3` / `¡Meta alcanzada!`, igual a la documentada. |
  
### 4.3 Qué no se alcanzó a probar

  

No se realizo un conjunto de pruebas para `ejecutar.py` ni para `app.py`; la suite `test_compilador.py` cubre únicamente `lexer.py`, `parser.py` y `codegen.py`.

Se deben agregar pruebas del ejecutor y pruebas de humo de la GUI.

---
## 5. Limitaciones y trabajo futuro
  
### 5.1 Limitaciones del lenguaje base (documentadas originalmente en el README)

- No se soportan: `import`/`from ... import`, diccionarios/tuplas/conjuntos y sus índices, múltiples líneas dentro de paréntesis, parámetros por defecto, `*args`/`**kwargs`,`try`/`except`, `with`, `lambda`, decoradores, f-strings.

- Las palabras reservadas del lenguaje esotérico (`y`, `o`, `no`, `en`, `gritar`, `rango`,`verdadero`, `falso`) no se renombran automáticamente si el usuario las usa como nombre de variable, función o atributo en el Python de entrada; el programa traducido quedaría roto.

- El ejecutor no hace comprobación estática de tipos ni de nombres: los errores (p. ej. variable no definida) solo aparecen en tiempo de ejecución.

  

### 5.2 Limitaciones de esta revisión

  
  

- El **traductor inverso** (esotérico → Python), expuesto como segunda pestaña en `app.py`, es un *placeholder*: la interfaz ya tiene el botón, el área de texto y el manejo de errores, pero importa un módulo `reverse_codegen.py` que no existe en el repositorio entregado.
- No hay límite ni verificación de recursión/profundidad en el parser (programas con anidamiento extremo podrían agotar la pila de Python).
  

### 5.3 Trabajo futuro

  

1. Extender `ejecutar.py` para que reutilice el mismo lexer/parser del traductor, o al menos una tabla de palabras compartida, para eliminar la divergencia de mantenimiento.

2. Implementar `reverse_codegen.py` con la función `reverse_transpile(code)` esperada por `app.py`, cerrando el ciclo completo Python ⇄ esotérico.

3. Agregar soporte de diccionarios/tuplas y, si el alcance del curso lo permite, `elif` anidado con `break`/`continue` dentro de `for` con `else` (construcción propia de Python no cubierta).

4. Agregar una fase de verificación semántica ligera (detección de nombres no definidos, de colisión con palabras reservadas del lenguaje esotérico) antes de ejecutar.

5. Añadir pruebas automatizadas para `ejecutar.py` y una prueba de humo para `app.py`.

  

---

  

## 6. Contribución de cada integrante


| Integrante      | Módulos / commits principales                                                     |
| --------------- | --------------------------------------------------------------------------------- |
| Juan Montenegro | Creación del lenguaje esoterico base                                              |
| John Moreno     | Creación de el ejecutor del lenguaje esoterico en cli y reporte del trabajo       |
| Diego Ospina    | Creación de una GUI y extensión de las palabras reservadas del lenguaje esoterico |
  

---


## 7. Referencias


### 7.1 Herramientas y bibliotecas


- Biblioteca estándar de Python: módulos `re` (expresiones regulares, usadas en el lexer y en`ejecutar.py`), `dataclasses` (nodos del AST), `ast` (solo para `ast.literal_eval` al parsearliterales de cadena), `pathlib`, `unittest`, `concurrent.futures`, `traceback`.

- [Streamlit](https://docs.streamlit.io/) — framework usado para construir la interfaz gráfica `app.py`.

- [Graphviz / lenguaje DOT](https://graphviz.org/doc/info/lang.html) — usado en `app.py` para generar la visualización del árbol sintáctico.

### 7.3 Referencias conceptuales sugeridas 

Documentación de la [gramática de Python](https://docs.python.org/3/reference/grammar.html)  y del [tokenizador de CPython](https://docs.python.org/3/library/tokenize.html), como referencia para el manejo de indentación.

### 7.4 Herramientas de inteligencia artificial utilizadas

Se utilizo Claude para la creación del codigo.