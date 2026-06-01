"""
14/05/2026 - atualizado 
trabalho de Sistemas de Cadastro de Alunos e Notas
Desenvolvimento Rápido de Aplicações em Python
Prof. Yuri R. Fialho
aluno: Kaio lucas Ferreira Barbosa
"""

import tkinter as tk
from banco.conexao import inicializar_banco
from telas.tela_principal import TelaPrincipal

def main():
    inicializar_banco()   
    root = tk.Tk()
    app = TelaPrincipal(root)
    root.mainloop()
if __name__ == "__main__":
    main()
#inicializando o sistema de banco de dados, e abrindo a primeira tela 