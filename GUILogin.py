import tkinter as tk
from tkinter import  ttk, messagebox
from conexao_banco import ConexaoBanco
import hashlib
from GUICadastroUsuarios import CadastroUsuariosGUI
from GUIMenuUsuario import MenuUsuarioGUI
from GUIMenuAdmin import MenuAdminGUI

class LoginGUI:
        def __init__(self, janela):
                self.janela = janela
                self.janela.title("Tela de Login")

                self.frame = tk.Frame(janela, padx= 40, pady=40)
                self.frame.pack()

                self.label_email = tk.Label(self.frame, text="Login: ")
                self.label_email.grid(row=0, column=0, sticky=tk.W)
                self.entry_email = tk.Entry(self.frame)
                self.entry_email.grid(row=0, column=1)

                self.label_senha = tk.Label(self.frame, text="senha: ")
                self.label_senha.grid(row=1, column=0, sticky=tk.W)
                self.entry_senha = tk.Entry(self.frame, show="*")
                self.entry_senha.grid(row=1, column=1)

                self.label_perfil = tk.Label(self.frame, text="Perfil: ")
                self.label_perfil.grid(row=2, column=0, sticky=tk.W)
                self.combobox_perfil = ttk.Combobox(self.frame, state="readonly")
                self.combobox_perfil.grid(row=2, column=1)

                self.button_login = tk.Button(self.frame, text="Login", command=self.verificar_login)
                self.button_login.grid(row=3, columnspan=2, pady=10)

                self.button_cadastro = tk.Button(self.frame, text="Cadastre-se", command=self.abrir_cadastro_usuario)
                self.button_cadastro.grid(row=4, columnspan=2, pady=0)

                self.carregar_perfis()

        def carregar_perfis(self):
                try:
                        conexao = ConexaoBanco().get_conexao()
                        cursor = conexao.cursor()
                        query = "SELECT id_perfil, nome_perfil FROM perfil ORDER BY nome_perfil"
                        cursor.execute(query)
                        resultados = cursor.fetchall()
                        # Preencher o ComboBox com os perfis e garantindo que idperfil seja int
                        self.perfis = {row[1]: int(row[0]) for row in resultados}
                        self.combobox_perfil['values'] = list(self.perfis.keys())
                        cursor.close()
                        conexao.close()

                except Exception as e:
                        messagebox.showerror("Erro", f"Erro ao carregar perfis: {e}")

        def verificar_login(self):
                email = self.entry_email.get().strip()
                senha = self.entry_senha.get().strip()
                nome_perfil = self.combobox_perfil.get().strip()

                if not email or not senha or not nome_perfil:
                        messagebox.showerror("Erro", "Preencha todos os campos!")
                        return
                
                id_perfil = self.perfis.get(nome_perfil)
                if id_perfil is None:
                        messagebox.showerror("Erro", "Perfil inválido!")
                        return
                
                # Gerar hash SHA-256 da senha digitada
                senha_hash = senha.encode('utf-8')
                senha_hash = hashlib.sha256(senha_hash).hexdigest()

                try:
                        conexao = ConexaoBanco().get_conexao()
                        cursor = conexao.cursor()
                        query = "SELECT COUNT(*) FROM usuario WHERE email = %s AND senha_hash = %s AND id_perfil = %s"
                        cursor.execute(query, (email, senha_hash, id_perfil))
                        print()
                        resultado = cursor.fetchone()
                        if resultado[0] == 1:
                                query = "SELECT id_usuario from USUARIO WHERE email = %s"
                                cursor.execute(query, (email,))
                                id_usuario = cursor.fetchone()[0]
                                messagebox.showinfo("Sucesso", "Login realizado com sucesso!")
                                if id_perfil == 1:  # Cliente
                                        self.janela.destroy()
                                        app = MenuUsuarioGUI(id_usuario)
                                        app.mainloop()
                                else: # Admin
                                        self.janela.destroy()
                                        app = MenuAdminGUI(id_usuario)
                                        app.mainloop()
                        else:
                                messagebox.showerror("Erro", "Email ou senha inválidos!")
                        cursor.close()
                        conexao.close()
                except Exception as e:
                        messagebox.showerror("Erro", f"Erro ao verificar login: {e}")

        def abrir_cadastro_usuario(self):
                self.janela.destroy()
                CadastroUsuariosGUI()
                

if __name__ == "__main__":
    janela = tk.Tk()
    app = LoginGUI(janela)
    janela.mainloop()