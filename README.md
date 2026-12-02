# Lenguaje_esoterico_compiladores

Traductor (transpilador) que toma un **subconjunto de Python** y lo convierte a un **lenguaje esotérico en español** con palabras clave inspiradas en el fútbol (`neymar`, `ronaldo`, `messi`, `gritar`, `tarjeta_roja`, ...). Incluye un **ejecutor** que corre los programas escritos en ese lenguaje, una **interfaz gráfica** en Streamlit y **pruebas unitarias**.

El proyecto sigue las fases clásicas de un compilador:

```
código fuente (.py)  →  lexer  →  tokens  →  parser  →  árbol sintáctico (AST)  →  generador de código  →  lenguaje esotérico
                                                                                                          │
                                                                              ejecutar.py (ejecutor)  ◄───┘
                                                                              traduce y corre el programa
```

## Componentes

| Archivo              | Qué hace                                                              |
|----------------------|-----------------------------------------------------------------------|
| `main.py`            | **Traduce** un archivo Python al lenguaje esotérico (línea de comandos) |
| `ejecutar.py`        | **Ejecuta** un programa escrito en el lenguaje esotérico              |
| `app.py`             | **Interfaz gráfica** (Streamlit) con las fases del compilador         |
| `test_compilador.py` | **Pruebas unitarias** del traductor                                   |

## Requisitos

- **Python 3.10 o superior** (el código usa la sintaxis de tipos `int | float`).
- Para `main.py`, `ejecutar.py` y las pruebas **no se necesita instalar nada**: solo usan la biblioteca estándar.
- Para la interfaz gráfica (`app.py`) se necesita **Streamlit** (ver [Interfaz gráfica](#interfaz-gráfica)).

Para verificar tu versión de Python:

```bash
python --version
```

> En Linux/macOS puede que el comando sea `python3` en lugar de `python`.

## Preparación

Clona el repositorio (o descomprime el `.zip`) y entra a la carpeta:

```bash
git clone https://github.com/jumontenegrol/Lenguaje_esoterico_compiladores.git
cd Lenguaje_esoterico_compiladores
```

No hay paso de compilación: Python interpreta los módulos directamente.

## Traducir Python al lenguaje esotérico

`main.py` recibe **un único argumento**: la ruta del archivo Python. El resultado se imprime por la salida estándar.

```bash
python main.py archivo.py
```

### Ejemplo 1: condicionales anidados

Entrada (`ejemplo.py`):

```python
x = 3
if x > 0:
    if x > 2:
        print("grande")
    print("positivo")
else:
    print("no positivo")
```

Comando:

```bash
python main.py ejemplo.py
```

Salida:

```
neymar x = 3
ronaldo x > 0 messi
    ronaldo x > 2 messi
        gritar('grande')
    fin
    gritar('positivo')
sino
    gritar('no positivo')
fin
```

### Ejemplo 2: clases, funciones y ciclos

```bash
python main.py ejemplo_ampliado.py
```

Salida:

```
madrid Contador
    James __init__(self, inicio)
        neymar self.valor = inicio
    fin
    James incrementar(self, cantidad)
        neymar self.valor = self.valor + cantidad
        modric self.valor
    fin
fin
James saludar(nombre)
    gritar('Hola, ' + nombre)
fin
neymar contador = Contador(0)
saludar('equipo')
iniesta numero en rango(1, 4) xavi
    gritar(numero)
fin
maradona contador.valor < 5 pele
    contador.incrementar(1)
fin
ronaldo contador.valor == 5 messi
    gritar('¡Meta alcanzada!')
sino
    gritar('Aún falta')
fin
```

### Ejemplo 3: `elif`, `break`, `continue`, listas y asignación compuesta

`ejemplo_extensiones.py` combina las construcciones añadidas al lenguaje:

```bash
python main.py ejemplo_extensiones.py
```

Fragmento de la salida:

```
James clasificar(valor)
    ronaldo valor < 0 messi
        modric 'negativo'
    sino_ronaldo valor == 0 messi
        modric 'cero'
    sino_ronaldo valor < 10 messi
        modric 'pequeno'
    sino
        modric 'grande'
    fin
fin
neymar numeros = [1, 2, 3, 4, 5]
neymar numeros[0] = 10
maradona indice < 5 pele
    ronaldo numeros[indice] == 3 messi
        neymar indice += 1
        tarjeta_amarilla
    fin
    ronaldo numeros[indice] > 4 messi
        tarjeta_roja
    fin
    neymar total += numeros[indice]
    neymar indice += 1
fin
neymar matriz = [[1, 2], [3, 4]]
neymar valor = matriz[0][1]
```

Un único `fin` cierra toda la cadena `ronaldo` / `sino_ronaldo` / `sino`.

### Guardar la salida en un archivo

```bash
python main.py ejemplo.py > ejemplo.eso
```

## Ejecutar un programa del lenguaje esotérico

`ejecutar.py` recibe la ruta de un programa esotérico (se sugiere la extensión `.eso`) y lo ejecuta:

```bash
python ejecutar.py programa.eso
```

### Flujo completo: traducir y ejecutar

```bash
# 1. Traducir el programa Python al lenguaje esotérico
python main.py ejemplo.py > ejemplo.eso

# 2. Ejecutar el programa esotérico
python ejecutar.py ejemplo.eso
```

Salida del paso 2:

```
grande
positivo
```

Con el ejemplo de las extensiones:

```bash
python main.py ejemplo_extensiones.py > ejemplo_extensiones.eso
python ejecutar.py ejemplo_extensiones.eso
```

```
grande
pequeno
pequeno
pequeno
pequeno
```

La salida coincide con la de ejecutar directamente `python ejemplo_extensiones.py`.

### Opciones

```bash
# Traducir y ejecutar en un solo comando (lee el programa desde la entrada estándar con "-")
python main.py ejemplo.py | python ejecutar.py -

# Mostrar también la traducción interna antes de la salida (útil para explicar las fases)
python ejecutar.py ejemplo.eso --ver-python
```

### Cómo funciona el ejecutor

1. Lee el programa esotérico línea por línea.
2. Reconoce las palabras clave de bloque (`ronaldo`, `sino_ronaldo`, `sino`, `maradona`, `iniesta`, `James`, `madrid`) y usa `fin` para cerrarlos, llevando una pila de bloques abiertos.
3. Reconoce `tarjeta_roja` (salir del ciclo) y `tarjeta_amarilla` (pasar a la siguiente vuelta), y comprueba que estén dentro de un ciclo.
4. Reemplaza las palabras de las expresiones (`gritar`, `rango`, `verdadero`, `falso`, `y`, `o`, `no`, `en`) sin tocar el contenido de las cadenas.
5. Ejecuta el resultado con un conjunto limitado de funciones (`print`, `range`, `len`, `int`, `float`, `str`, `bool`, `abs`, `min`, `max`, `round`, `input`).

### Errores del ejecutor

Los errores indican la línea del **programa esotérico**. El programa termina con código 1 (o 2 si el uso es incorrecto).

| Situación                               | Mensaje de ejemplo                                                   |
|-----------------------------------------|----------------------------------------------------------------------|
| Falta cerrar un bloque                  | `Error de sintaxis: Línea 2: bloque sin cerrar (falta 'fin')`        |
| `fin` sin bloque abierto                | `Error de sintaxis: Línea 1: 'fin' sin un bloque abierto`            |
| `sino` / `sino_ronaldo` sin `ronaldo`   | `Error de sintaxis: Línea 1: 'sino_ronaldo' sin un 'ronaldo' abierto` |
| `tarjeta_roja` / `tarjeta_amarilla` fuera de un ciclo | `Error de sintaxis: Línea 1: 'tarjeta_roja' fuera de un ciclo` |
| Expresión inválida                      | `Error de sintaxis: Línea 2: expresión inválida`                     |
| Error al ejecutar (ej. índice fuera de rango) | `Error de ejecución: Línea 2: IndexError: list index out of range` |
| Archivo inexistente                     | `Error: [Errno 2] No such file or directory: ...`                    |
| Sin argumentos                          | `Uso: python ejecutar.py programa.eso [--ver-python]`                |

## Interfaz gráfica

`app.py` es una interfaz en Streamlit que muestra cada fase del compilador: tokens, árbol sintáctico, código generado y ejecución.

1. Instala la dependencia:

   ```bash
   pip install -r requirements.txt
   ```

2. Inicia la aplicación:

   ```bash
   streamlit run app.py
   ```

   Se abre en el navegador (por defecto en `http://localhost:8501`).

Qué ofrece:

- Selector de ejemplos (`ejemplo.py`, `ejemplo_ampliado.py`, `ejemplo_extensiones.py`) y dos ejemplos con errores (léxico y sintáctico), además de la carga de un archivo `.py`.
- Botones **Compilar** y **Paso a paso**.
- Pestañas: **Análisis léxico** (tokens), **Árbol sintáctico (AST)** (grafo, texto, tabla de símbolos y JSON), **Ejecución** y **Referencia del lenguaje**.
- Tres temas visuales en la barra lateral.

> La pestaña **Ejecución** de la interfaz corre el código **Python original** y muestra su salida. Para ejecutar el programa esotérico usa `ejecutar.py`.
>
> El modo **Esotérico → Python** de la interfaz está como pendiente: espera un módulo `reverse_codegen.py` con una función `reverse_transpile(code)` que aún no existe en el repositorio.

## Pruebas unitarias

Desde la raíz del repositorio:

```bash
python -m unittest test_compilador.py -v
```

Las pruebas cubren que los ejemplos originales sigan produciendo exactamente la misma salida, las construcciones nuevas (`elif`, `break`/`continue`, listas e indexación, asignación compuesta) y los errores léxicos y sintácticos. Se ejecutan desde la raíz porque leen los archivos de ejemplo.

## Tabla de traducción

| Python                      | Lenguaje esotérico                         |
|-----------------------------|--------------------------------------------|
| `x = valor`                 | `neymar x = valor`                         |
| `x += v` (`-=`, `*=`, `/=`) | `neymar x += v` (`-=`, `*=`, `/=`)         |
| `if cond:`                  | `ronaldo cond messi`                       |
| `elif cond:`                | `sino_ronaldo cond messi`                  |
| `else:`                     | `sino`                                     |
| fin de `if` / `while` / `for` / `def` / `class` | `fin`                  |
| `while cond:`               | `maradona cond pele`                       |
| `for v in iterable:`        | `iniesta v en iterable xavi`               |
| `break`                     | `tarjeta_roja`                             |
| `continue`                  | `tarjeta_amarilla`                         |
| `def f(a, b):`              | `James f(a, b)`                            |
| `class C:`                  | `madrid C`                                 |
| `return expr`               | `modric expr`                              |
| `print(...)`                | `gritar(...)`                              |
| `range(...)`                | `rango(...)`                               |
| `True` / `False`            | `verdadero` / `falso`                      |
| `and` / `or` / `not`        | `y` / `o` / `no`                           |
| `in`                        | `en`                                       |
| `[a, b]`, `lista[i]`        | `[a, b]`, `lista[i]` (sin cambios)         |

## Subconjunto de Python soportado

- Asignaciones a variables, atributos (`self.valor = 2`) e índices (`numeros[0] = 10`)
- Asignación compuesta: `+=`, `-=`, `*=`, `/=`
- `if` / `elif` / `else`, `while`, `for ... in ...`, `break`, `continue`
- Definición de funciones (`def`) y clases (`class`, sin herencia), con `return` (con o sin valor)
- Llamadas a funciones y métodos, acceso a atributos
- Listas (también anidadas, como `[[1, 2], [3, 4]]`) e indexación encadenada (`matriz[0][1]`)
- Números enteros y decimales, cadenas, `True` / `False`
- Operadores aritméticos (`+ - * / // % **`), signo negativo, de comparación (`== != < > <= >=`), lógicos (`and or not`) y `in`
- Comentarios con `#` (se ignoran)
- Indentación con **espacios** (los tabuladores no se permiten)

## Manejo de errores del traductor

Los errores de `main.py` se escriben por `stderr` con el número de línea y el programa termina con código distinto de 0.

| Situación                              | Mensaje de ejemplo                                      | Código |
|----------------------------------------|---------------------------------------------------------|--------|
| Sin argumentos o con demasiados        | `Uso: python main.py archivo.py`                        | 2      |
| Archivo inexistente                    | `Error: [Errno 2] No such file or directory: ...`       | 1      |
| Tabulador en la indentación            | `Error: Línea 3: usa espacios para indentar`            | 1      |
| Carácter no reconocido                 | `Error: Línea 1: carácter inesperado '$'`               | 1      |
| Sintaxis inválida (falta `:`)          | `Error: Línea 1: se esperaba COLON, pero se encontró NEWLINE` | 1 |

## Estructura del proyecto

```
.
├── main.py                  # Traductor: lee el archivo Python y encadena las fases
├── lexer.py                 # Análisis léxico: genera tokens, INDENT y DEDENT
├── parser.py                # Análisis sintáctico: construye el AST (descenso recursivo)
├── codegen.py               # Generación de código: recorre el AST y emite el lenguaje esotérico
├── ejecutar.py              # Ejecutor: corre programas escritos en el lenguaje esotérico
├── app.py                   # Interfaz gráfica en Streamlit
├── test_compilador.py       # Pruebas unitarias
├── requirements.txt         # Dependencia de la interfaz (streamlit)
├── .streamlit/config.toml   # Tema y configuración de Streamlit
├── ejemplo.py               # Ejemplo básico (Python)
├── ejemplo_ampliado.py      # Ejemplo con clases, funciones y ciclos (Python)
├── ejemplo_extensiones.py   # Ejemplo con elif, break/continue, listas y +=
├── ejemplo.eso              # ejemplo.py ya traducido al lenguaje esotérico
├── ejemplo_ampliado.eso     # ejemplo_ampliado.py ya traducido
├── ejemplo_extensiones.eso  # ejemplo_extensiones.py ya traducido
└── resumen_guia_proyecto_final.pdf   # Resumen de la guía del proyecto final
```

## Limitaciones conocidas

Estas construcciones de Python **no** están soportadas y producen error:

- `import` / `from ... import`
- Diccionarios, conjuntos y tuplas (`{}`, `(1, 2)`), y cortes de listas (`lista[1:3]`)
- Expresiones que ocupan varias líneas dentro de paréntesis
- Funciones con valores por defecto, `*args` o `**kwargs`
- Herencia de clases (`class A(B):`)
- `try` / `except`, `with`, `lambda`, decoradores, f-strings
- `not in`, `is`, asignación múltiple (`a = b = 1`), desempaquetado en `for a, b in ...` y `else` en ciclos

Otras limitaciones:

- **Palabras reservadas:** no se pueden usar como nombres de variables, funciones o atributos: `neymar`, `ronaldo`, `sino_ronaldo`, `sino`, `messi`, `maradona`, `pele`, `iniesta`, `xavi`, `James`, `madrid`, `modric`, `fin`, `tarjeta_roja`, `tarjeta_amarilla`, `gritar`, `rango`, `verdadero`, `falso`, `y`, `o`, `no`, `en`. `main.py` no renombra estos nombres, así que un programa Python que los use se traduce pero el resultado no se podrá ejecutar.
- `pass` y `None` se copian tal cual al lenguaje esotérico.
- El ejecutor no comprueba nombres ni tipos antes de correr: errores como una variable no definida aparecen durante la ejecución.

## Licencia y créditos

Proyecto académico desarrollado para el curso de Compiladores (Universidad Nacional de Colombia).