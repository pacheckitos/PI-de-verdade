import tkinter as tk
from tkinter import messagebox
from conexao_banco import ConexaoBanco
import hashlib

class CadastroUsuariosGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cadastro de Usuários")
        self.geometry("500x300")

        self.Frame = tk.Frame(self, padx=20, pady=20)
        self.Frame.pack()

        self.label_nome = tk.Label(self.Frame, text="Nome Completo: ")
        self.label_nome.grid(row=0, column=0, sticky=tk.W)
        self.entry_nome = tk.Entry(self.Frame)
        self.entry_nome.grid(row=0, column=1)

        self.label_cpf = tk.Label(self.Frame, text="CPF (somente números): ")
        self.label_cpf.grid(row=1, column=0, sticky=tk.W)
        self.entry_cpf = tk.Entry(self.Frame)
        self.entry_cpf.grid(row=1, column=1)

        self.label_fone = tk.Label(self.Frame, text="Telefone (somente números): ")
        self.label_fone.grid(row=2, column=0, sticky=tk.W)
        self.entry_fone = tk.Entry(self.Frame)
        self.entry_fone.grid(row=2, column=1)

        self.label_endereco = tk.Label(self.Frame, text="Endereço: ")
        self.label_endereco.grid(row=3, column=0, sticky=tk.W)
        self.entry_endereco = tk.Entry(self.Frame)
        self.entry_endereco.grid(row=3, column=1)

        self.label_email = tk.Label(self.Frame, text="Email: ")
        self.label_email.grid(row=4, column=0, sticky=tk.W)
        self.entry_email = tk.Entry(self.Frame)
        self.entry_email.grid(row=4, column=1)

        self.label_senha = tk.Label(self.Frame, text="Senha: ")
        self.label_senha.grid(row=5, column=0, sticky=tk.W)
        self.entry_senha = tk.Entry(self.Frame, show="*")
        self.entry_senha.grid(row=5, column=1)

        self.button_cadastrar = tk.Button(self.Frame, text="Cadastrar", command=self.verificar_dados)
        self.button_cadastrar.grid(row=6, columnspan=3, pady=10)

    def verificar_dados(self):
        nome = self.entry_nome.get().strip()
        cpf = self.entry_cpf.get().strip()
        fone = self.entry_fone.get().strip()
        endereco = self.entry_endereco.get().strip()
        email = self.entry_email.get().strip()
        senha = self.entry_senha.get().strip()

        if not nome or not cpf or not fone or not endereco or not email or not senha:
            messagebox.showerror("Erro", "Preencha todos os campos!")
            return

        if not fone.isdigit() or len(fone) < 10:
            messagebox.showerror("Erro", "Telefone inválido! Deve conter pelo menos 10 números.")
            return
        
        if not cpf.isdigit() or len(cpf) != 11:
            messagebox.showerror("Erro", "CPF inválido!")
            return
        
        self.cadastrar_usuario(nome, cpf, fone, endereco, email, senha)

    def cadastrar_usuario(self, nome, cpf, fone, endereco, email, senha):
        try:
            conexao = ConexaoBanco().get_conexao()
            cursor = conexao.cursor()
            senha_hash = hashlib.sha256(senha.encode()).hexdigest()
            query = "INSERT INTO USUARIO (nome, cpf, telefone, endereco, senha_hash, email, id_perfil) VALUES (%s, %s, %s, %s, %s, %s, %s)"
            valores = (nome, cpf, fone, endereco, senha_hash, email, 1) # definindo id_perfil como 1 para novos clientes cadastrados
            cursor.execute(query, valores)
            conexao.commit()
            cursor.close()
            conexao.close()
            messagebox.showinfo("Sucesso", "Usuário cadastrado com sucesso!")
            self.destroy()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao cadastrar usuário: {e}")