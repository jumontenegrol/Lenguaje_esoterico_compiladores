# Lenguaje_esoterico_compiladores

Traductor (transpilador) que toma un **subconjunto de Python** y lo convierte a un **lenguaje esotérico en español** con palabras clave inspiradas en el fútbol (`neymar`, `ronaldo`, `messi`, `gritar`, ...). Además incluye un **ejecutor** que corre los programas escritos en ese lenguaje esotérico.

El proyecto sigue las fases clásicas de un compilador:

```
código fuente (.py)  →  lexer  →  tokens  →  parser  →  árbol sintáctico (AST)  →  generador de código  →  lenguaje esotérico
                                                                                                          │
                                                                              ejecutar.py (ejecutor)  ◄───┘
                                                                              traduce y corre el programa
```

Hay dos programas:

| Programa       | Qué hace                                                        |
|----------------|-----------------------------------------------------------------|
| `main.py`      | **Traduce** un archivo Python al lenguaje esotérico             |
| `ejecutar.py`  | **Ejecuta** un programa escrito en el lenguaje esotérico        |

## Requisitos

- **Python 3.10 o superior** (el código usa la sintaxis de tipos `int | float`).
- No hay dependencias externas: no se necesita `pip install` ni compilar nada. Solo se usa la biblioteca estándar.

Para verificar tu versión:

```bash
python --version
```

> En Linux/macOS puede que el comando sea `python3` en lugar de `python`.

## Preparación

1. Clona el repositorio (o descomprime el `.zip`):

   ```bash
   git clone https://github.com/jumontenegrol/Lenguaje_esoterico_compiladores.git
   cd Lenguaje_esoterico_compiladores
   ```

2. No hay paso de compilación. Python interpreta los módulos directamente.

## Ejecución

El programa recibe **un único argumento**: la ruta del archivo Python que quieres traducir. El resultado se imprime por la salida estándar.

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

### Guardar la salida en un archivo

```bash
python main.py ejemplo.py > salida.txt
```

## Ejecutar un programa del lenguaje esotérico

Para correr un programa esotérico se usa `ejecutar.py`. Recibe la ruta del programa (se sugiere la extensión `.eso`):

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

Con el ejemplo ampliado:

```bash
python main.py ejemplo_ampliado.py > ejemplo_ampliado.eso
python ejecutar.py ejemplo_ampliado.eso
```

```
Hola, equipo
1
2
3
¡Meta alcanzada!
```

El repositorio ya incluye `ejemplo.eso` y `ejemplo_ampliado.eso` para probar el ejecutor directamente.

### Opciones

```bash
# Traducir y ejecutar en un solo comando (lee el programa desde la entrada estándar con "-")
python main.py ejemplo.py | python ejecutar.py -

# Mostrar también la traducción interna antes de la salida (útil para explicar las fases)
python ejecutar.py ejemplo.eso --ver-python
```

### Cómo funciona el ejecutor

1. Lee el programa esotérico línea por línea.
2. Reconoce las palabras clave de bloque (`ronaldo`, `maradona`, `iniesta`, `James`, `madrid`) y usa `fin` y `sino` para cerrar y dividir bloques, llevando una pila de bloques abiertos.
3. Reemplaza las palabras de las expresiones (`gritar`, `rango`, `verdadero`, `falso`, `y`, `o`, `no`, `en`) sin tocar el contenido de las cadenas.
4. Ejecuta el resultado con un conjunto limitado de funciones (`print`, `range`, `len`, `int`, `float`, `str`, `bool`, `abs`, `min`, `max`, `round`, `input`).

> Palabras reservadas: `y`, `o`, `no`, `en`, `gritar`, `rango`, `verdadero` y `falso` no se pueden usar como nombres de variables, funciones o atributos.

### Errores del ejecutor

Los errores indican la línea del **programa esotérico** y el programa termina con código de salida 1 (o 2 si el uso es incorrecto).

| Situación                          | Mensaje de ejemplo                                              |
|------------------------------------|-----------------------------------------------------------------|
| Falta cerrar un bloque             | `Error de sintaxis: Línea 2: bloque sin cerrar (falta 'fin')`   |
| `fin` sin bloque abierto           | `Error de sintaxis: Línea 1: 'fin' sin un bloque abierto`       |
| Expresión inválida                 | `Error de sintaxis: Línea 2: expresión inválida`                |
| Error al ejecutar (ej. dividir entre 0) | `Error de ejecución: Línea 2: ZeroDivisionError: division by zero` |
| Archivo inexistente                | `Error: [Errno 2] No such file or directory: ...`               |
| Sin argumentos                     | `Uso: python ejecutar.py programa.eso [--ver-python]`           |

## Tabla de traducción

| Python                      | Lenguaje esotérico            |
|-----------------------------|-------------------------------|
| `x = valor`                 | `neymar x = valor`            |
| `if cond: ... else: ...`    | `ronaldo cond messi ... sino ... fin` |
| `while cond:`               | `maradona cond pele ... fin`  |
| `for v in iterable:`        | `iniesta v en iterable xavi ... fin` |
| `def f(a, b):`              | `James f(a, b) ... fin`       |
| `class C:`                  | `madrid C ... fin`            |
| `return expr`               | `modric expr`                 |
| `print(...)`                | `gritar(...)`                 |
| `range(...)`                | `rango(...)`                  |
| `True` / `False`            | `verdadero` / `falso`         |
| `and` / `or` / `not`        | `y` / `o` / `no`              |
| `in`                        | `en`                          |

## Subconjunto de Python soportado

- Asignaciones a variables y atributos (`x = 1`, `self.valor = 2`)
- `if` / `else`, `while`, `for ... in ...`
- Definición de funciones (`def`) y clases (`class`), con `return`
- Llamadas a funciones y métodos, acceso a atributos
- Números enteros y decimales, cadenas, `True` / `False`
- Operadores aritméticos (`+ - * / // % **`), de comparación (`== != < > <= >=`), lógicos (`and or not`) y `in`
- Comentarios con `#` (se ignoran)
- Indentación con **espacios** (los tabuladores no se permiten)

## Manejo de errores

Los errores se escriben por `stderr` con el número de línea y el programa termina con código de salida distinto de 0.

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
├── main.py                  # Punto de entrada: lee el archivo y encadena las fases
├── lexer.py                 # Análisis léxico: genera tokens, INDENT y DEDENT
├── parser.py                # Análisis sintáctico: construye el AST (descenso recursivo)
├── codegen.py               # Generación de código: recorre el AST y emite el lenguaje esotérico
├── ejecutar.py              # Ejecutor: corre programas escritos en el lenguaje esotérico
├── ejemplo.py               # Ejemplo básico de entrada (Python)
├── ejemplo_ampliado.py      # Ejemplo con clases, funciones y ciclos (Python)
├── ejemplo.eso              # ejemplo.py ya traducido al lenguaje esotérico
├── ejemplo_ampliado.eso     # ejemplo_ampliado.py ya traducido al lenguaje esotérico
└── resumen_guia_proyecto_final.pdf   # Resumen de la guía del proyecto final
```

## Limitaciones conocidas

Estas construcciones de Python **no** están soportadas y producen error:

- `elif`, `pass`, `break`, `continue`
- `import` / `from ... import`
- Listas, tuplas, diccionarios y conjuntos (`[]`, `{}`), y sus índices
- Múltiples líneas dentro de paréntesis
- Funciones con valores por defecto, `*args` o `**kwargs`
- `try` / `except`, `with`, `lambda`, decoradores, f-strings
- Nombres de variables o funciones que coincidan con una palabra reservada del lenguaje esotérico (`y`, `o`, `no`, `en`, `gritar`, `rango`, `verdadero`, `falso`): `main.py` no los renombra y el programa traducido no se podrá ejecutar.
- El ejecutor no comprueba tipos ni nombres antes de correr: los errores como una variable no definida aparecen durante la ejecución.

## Licencia y créditos

Proyecto académico desarrollado para el curso de Compiladores (Universidad Nacional de Colombia).