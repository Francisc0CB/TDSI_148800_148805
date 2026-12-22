# utilizador.py - Classe Utilizador
# Representa a conta de um utilizador:
# nome, hash da password, salt e lista de notas.


class Utilizador:

    # Construtor: corre quando se cria um utilizador
    def __init__(self, username, hashPassword, salt):
        self.__username = username
        self.__hashPassword = hashPassword   # nunca guardamos a password verdadeira
        self.__salt = salt
        self.__notas = []                    # começa sem notas (lista vazia)

    # Getters e setters
    def getUsername(self):
        return self.__username

    def setUsername(self, username):
        self.__username = username

    def getHashPassword(self):
        return self.__hashPassword

    def setHashPassword(self, hashPassword):
        self.__hashPassword = hashPassword

    def getSalt(self):
        return self.__salt

    def setSalt(self, salt):
        self.__salt = salt

    def getNotas(self):
        return self.__notas

    # Junta uma nota nova à lista de notas
    def adicionarNota(self, nota):
        self.__notas.append(nota)

    # O que aparece quando se faz print(utilizador)
    def __str__(self):
        quantidade = str(len(self.__notas))
        return "Utilizador " + self.__username + " com " + quantidade + " nota(s)"

    # Transforma o utilizador num dicionário, para ser gravado no ficheiro JSON
    def to_dict(self):
        listaNotas = []
        for nota in self.__notas:
            listaNotas.append(nota.to_dict())
        return {"hash_password": self.__hashPassword,
                "salt": self.__salt,
                "notas": listaNotas}
