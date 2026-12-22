# nota.py - Classe Nota
# Representa uma nota secreta. O título e o conteúdo ficam guardados CIFRADOS.


class Nota:

    # Construtor: corre quando se cria uma nota, por exemplo Nota("abc", "xyz")
    def __init__(self, titulo, conteudoCifrado):
        # Os "__" tornam os atributos privados (encapsulamento)
        self.__titulo = titulo
        self.__conteudoCifrado = conteudoCifrado

    # Getters (devolvem os valores) e setters (mudam os valores)
    def getTitulo(self):
        return self.__titulo

    def setTitulo(self, titulo):
        self.__titulo = titulo

    def getConteudoCifrado(self):
        return self.__conteudoCifrado

    def setConteudoCifrado(self, conteudoCifrado):
        self.__conteudoCifrado = conteudoCifrado

    # O que aparece quando se faz print(nota)
    def __str__(self):
        tamanho = len(self.__conteudoCifrado)
        return "Nota cifrada com " + str(tamanho) + " caracteres"

    # Transforma a nota num dicionário, para ser gravada no ficheiro JSON
    def to_dict(self):
        return {"titulo": self.__titulo,
                "conteudo_cifrado": self.__conteudoCifrado}
