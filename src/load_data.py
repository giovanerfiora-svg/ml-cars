from mlcars.dados import carregar_dados

if __name__ == "__main__":
    dados = carregar_dados()
    print(dados.head())
    dados.info()
