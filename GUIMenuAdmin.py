import tkinter as tk
from tkinter import ttk, messagebox
from conexao_banco import ConexaoBanco

class MenuAdminGUI(tk.Tk):
    def __init__(self, id_usuario):
        super().__init__()
        self.id_usuario = id_usuario
        self.title("Menu do Usuário")
        self.geometry("600x600")
        nome_usuario = self.busca_nome_usuario()
        self.label_bem_vindo = tk.Label(self, text=f"Bem-vindo, {nome_usuario}!")
        self.label_bem_vindo.pack(pady=20)

    def busca_nome_usuario(self):
        conexao = ConexaoBanco().get_conexao()
        cursor = conexao.cursor()
        query = "SELECT nome FROM USUARIO WHERE id_usuario = %s"
        cursor.execute(query, (self.id_usuario,))
        nome_usuario = cursor.fetchone()[0]
        cursor.close()
        conexao.close()
        return nome_usuario