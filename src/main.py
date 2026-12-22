# main.py - PyVault: Cofre Digital em CLI (ficheiro principal)
# Mostra os menus e trata do registo, login, notas e ficheiro JSON.
# A segurança e o temporizador são feitos pelos módulos dos professores.

import json
import os

import segurancaHelper
import gestorThreads
from nota import Nota
from utilizador import Utilizador

# ---------------- Constantes ----------------
# Pasta onde está este ficheiro (src), pasta data/ e caminho para data/cofre.json
PASTA_SRC = os.path.dirname(os.path.abspath(__file__))
PASTA_DATA = os.path.join(PASTA_SRC, "..", "data")
CAMINHO_COFRE = os.path.join(PASTA_DATA, "cofre.json")

MAX_TENTATIVAS = 3
SEGUNDOS_BLOQUEIO = 30

# Conta as falhas de login seguidas
tentativasFalhadas = 0


# ================= FUNÇÕES AUXILIARES =================

def pausa():
    input("Pressione Enter para continuar...")


def cabecalho():
    gestorThreads.limpar_ecra()
    print("========================================")
    print("       PYVAULT: COFRE DIGITAL CLI")
    print("========================================")


# Pergunta até o utilizador escrever alguma coisa
def lerTextoObrigatorio(mensagem):
    texto = input(mensagem).strip()
    while texto == "":
        print("[ERRO] Este campo não pode ficar vazio.")
        texto = input(mensagem).strip()
    return texto


# ================= RF7 - FICHEIRO JSON =================

def carregarDados():
    dados = {"utilizadores": {}}

    # Primeira vez: o ficheiro ainda não existe
    if not os.path.exists(CAMINHO_COFRE):
        return dados

    try:
        with open(CAMINHO_COFRE, "r", encoding="utf-8") as ficheiro:
            conteudo = json.load(ficheiro)

        # Cria um Utilizador (e as suas Notas) para cada utilizador do ficheiro
        for username in conteudo["utilizadores"]:
            info = conteudo["utilizadores"][username]
            utilizador = Utilizador(username, info["hash_password"], info["salt"])
            for n in info["notas"]:
                utilizador.adicionarNota(Nota(n["titulo"], n["conteudo_cifrado"]))
            dados["utilizadores"][username] = utilizador

    except Exception:
        # Ficheiro estragado: não rebenta, começa vazio
        print("[ERRO] O cofre.json está estragado. A iniciar com cofre vazio.")
        pausa()
        dados = {"utilizadores": {}}

    return dados


def guardarDados(dados):
    # Converte cada Utilizador num dicionário
    conteudo = {"utilizadores": {}}
    for username in dados["utilizadores"]:
        utilizador = dados["utilizadores"][username]
        conteudo["utilizadores"][username] = utilizador.to_dict()

    try:
        os.makedirs(PASTA_DATA, exist_ok=True)   # cria a pasta data/ se faltar
        with open(CAMINHO_COFRE, "w", encoding="utf-8") as ficheiro:
            json.dump(conteudo, ficheiro, indent=4, ensure_ascii=False)
    except Exception:
        print("[ERRO] Não foi possível gravar o ficheiro.")


# ================= RF1 - REGISTO =================

def registarUtilizador(dados):
    print("\n--- REGISTO DE UTILIZADOR ---")
    username = lerTextoObrigatorio("Escolha um username: ")

    if username in dados["utilizadores"]:
        print("\n[ERRO] Esse username já existe.")
        return

    password = segurancaHelper.pedir_password_com_asteriscos("Escolha uma password: ")
    if password == "":
        print("\n[ERRO] A password não pode ficar vazia.")
        return

    # Guarda só a hash e o salt, nunca a password
    hashPassword, salt = segurancaHelper.criar_hash_password(password)
    dados["utilizadores"][username] = Utilizador(username, hashPassword, salt)
    guardarDados(dados)
    print("\n[SUCESSO] Utilizador '" + username + "' registado com sucesso!")


# ================= RF2 + RF3 - LOGIN COM BLOQUEIO =================

def autenticarUtilizador(dados, bloqueio):
    global tentativasFalhadas

    if bloqueio.esta_bloqueado():
        print("\n[ERRO] O login está bloqueado. Aguarde até o bloqueio terminar.")
        return None

    print("\n--- INICIAR SESSÃO ---")
    username = lerTextoObrigatorio("Username: ")
    password = segurancaHelper.pedir_password_com_asteriscos("Password: ")

    # Login certo: o utilizador existe e a password confere
    if username in dados["utilizadores"]:
        utilizador = dados["utilizadores"][username]
        hashGuardada = utilizador.getHashPassword()
        salt = utilizador.getSalt()
        if segurancaHelper.verificar_password(password, hashGuardada, salt):
            tentativasFalhadas = 0
            print("\n[SUCESSO] Bem-vindo, " + username + "!")
            return username

    # Login errado
    tentativasFalhadas = tentativasFalhadas + 1
    print("[ERRO] Utilizador ou password incorretos.")

    if tentativasFalhadas >= MAX_TENTATIVAS:
        tentativasFalhadas = 0
        bloqueio.iniciar_bloqueio(SEGUNDOS_BLOQUEIO)

    return None


# Pede a password outra vez (é precisa para cifrar e decifrar)
def confirmarPassword(utilizador, mensagem):
    password = segurancaHelper.pedir_password_com_asteriscos(mensagem)
    hashGuardada = utilizador.getHashPassword()
    salt = utilizador.getSalt()
    if segurancaHelper.verificar_password(password, hashGuardada, salt):
        return password
    print("\n[ERRO] Password incorreta.")
    return None


# ================= RF4 - CRIAR NOTA =================

def adicionarNota(dados, username, password):
    utilizador = dados["utilizadores"][username]
    print("\n--- CRIAR NOVA NOTA ---")
    titulo = lerTextoObrigatorio("Título da nota: ")
    conteudo = lerTextoObrigatorio("Conteúdo secreto: ")

    # Cifra o título e o conteúdo (a função vai buscar o salt ao "info")
    info = utilizador.to_dict()
    tituloCifrado = segurancaHelper.cifrar_para_utilizador(titulo, password, info)
    conteudoCifrado = segurancaHelper.cifrar_para_utilizador(
        conteudo, password, info)

    utilizador.adicionarNota(Nota(tituloCifrado, conteudoCifrado))
    guardarDados(dados)
    print("\n[SUCESSO] Nota criada e cifrada com sucesso!")


# ================= RF5 - LISTAR NOTAS =================

# Usada para ordenar: devolve o título de um par [titulo, conteudo] em minúsculas
def tituloEmMinusculas(par):
    return par[0].lower()


def listarNotas(dados, username, password):
    utilizador = dados["utilizadores"][username]
    notas = utilizador.getNotas()
    print("\n--- AS MINHAS NOTAS ---\n")

    if len(notas) == 0:
        print("Ainda não tem notas guardadas.\n")
        return

    # 1) Decifra cada nota e guarda [titulo, conteudo] numa lista
    info = utilizador.to_dict()
    lista = []
    for nota in notas:
        try:
            titulo = segurancaHelper.decifrar_para_utilizador(
                nota.getTitulo(), password, info)
            conteudo = segurancaHelper.decifrar_para_utilizador(
                nota.getConteudoCifrado(), password, info)
        except Exception:
            # Nota estragada no ficheiro: mostra um aviso em vez de rebentar
            titulo = "(nota danificada)"
            conteudo = "Não foi possível decifrar esta nota."
        lista.append([titulo, conteudo])

    # 2) Ordena por título (ordem alfabética, sem ligar a maiúsculas)
    lista.sort(key=tituloEmMinusculas)

    # 3) Mostra as notas numeradas
    numero = 1
    for par in lista:
        print(str(numero) + ". Título: " + par[0])
        print("   Conteúdo: " + par[1])
        print("------------------------------")
        numero = numero + 1
    print()


# ================= MENUS =================

def menuCofre(dados, username):
    utilizador = dados["utilizadores"][username]
    while True:
        cabecalho()
        print("--- ÁREA AUTENTICADA (" + username + ") ---")
        print("1. Criar Nova Nota Secreta")
        print("2. Listar e Decifrar Notas")
        print("3. Terminar Sessão (Logout)")
        print("========================================")
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            mensagem = "Confirme a sua password para cifrar a nota: "
            password = confirmarPassword(utilizador, mensagem)
            if password is not None:
                adicionarNota(dados, username, password)
            pausa()
        elif opcao == "2":
            mensagem = "Confirme a sua password para decifrar a nota: "
            password = confirmarPassword(utilizador, mensagem)
            if password is not None:
                listarNotas(dados, username, password)
            pausa()
        elif opcao == "3":
            return   # RF6 - logout: volta ao menu principal
        else:
            print("[ERRO] Opção inválida.")
            pausa()


def main():
    dados = carregarDados()
    bloqueio = gestorThreads.TemporizadorBloqueio()

    try:
        while True:
            cabecalho()
            print("--- MENU PRINCIPAL ---")
            print("1. Registo de Utilizador")
            print("2. Iniciar Sessão (Login)")
            print("0. Sair do Programa")
            print("========================================")
            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                registarUtilizador(dados)
                pausa()
            elif opcao == "2":
                username = autenticarUtilizador(dados, bloqueio)
                pausa()
                if username is not None:
                    menuCofre(dados, username)
            elif opcao == "0":
                print("\nA sair do programa...")
                break
            else:
                print("[ERRO] Opção inválida.")
                pausa()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C (ou Ctrl+Z no Windows): sai sem mostrar erros
        print("\nA sair do programa...")
    finally:
        # RNF4 - corre sempre: para as threads e grava os dados
        bloqueio.parar_forcado()
        guardarDados(dados)


main()
