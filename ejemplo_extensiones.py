# Ejemplo que combina todas las construcciones nuevas:
# elif, break, continue, listas, indexacion (incluyendo encadenada) y
# asignacion compuesta (+=, -=, *=, /=).

class Marcador:
    def __init__(self, inicio):
        self.goles = inicio

    def anotar(self, cantidad):
        self.goles += cantidad
        return self.goles


def clasificar(valor):
    if valor < 0:
        return "negativo"
    elif valor == 0:
        return "cero"
    elif valor < 10:
        return "pequeno"
    else:
        return "grande"


marcador = Marcador(0)
marcador.anotar(2)

numeros = [1, 2, 3, 4, 5]
numeros[0] = 10

total = 0
indice = 0
while indice < 5:
    if numeros[indice] == 3:
        indice += 1
        continue
    if numeros[indice] > 4:
        break
    total += numeros[indice]
    indice += 1

total -= 1
total *= 2
total /= 2

matriz = [[1, 2], [3, 4]]
valor = matriz[0][1]

for n in numeros:
    print(clasificar(n))
