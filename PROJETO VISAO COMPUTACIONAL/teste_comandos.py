from comandos import executar_comando

estado = {"mao_ativa": True, "sair": False}
print(executar_comando("Computador, abrir a calculadora", estado))
print(executar_comando("bom dia turma", estado))
