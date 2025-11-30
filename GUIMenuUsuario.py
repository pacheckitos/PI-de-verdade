import tkinter as tk
from tkinter import ttk, messagebox
from conexao_banco import ConexaoBanco
from datetime import datetime

class MenuUsuarioGUI(tk.Tk):
    def __init__(self, id_usuario):
        super().__init__()
        self.id_usuario = id_usuario
        self.title("Menu do Usuário")
        self.geometry("600x600")

        menu_usuario = tk.Menu(self)
        self.config(menu=menu_usuario)
        nome_usuario = self.busca_nome_usuario()
        self.label_bem_vindo = tk.Label(self, text=f"Bem-vindo, {nome_usuario}!")
        self.label_bem_vindo.pack(pady=20)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill='both')

        self.tab_busca_livros = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_busca_livros, text='Buscar Livros')

        self.Label_busca_livros = tk.Label(self.tab_busca_livros, text="Informe dados do livro desejado")
        self.Label_busca_livros.grid(row=0, column=0, columnspan=2)

        self.entry_busca_livros = tk.Entry(self.tab_busca_livros)
        self.entry_busca_livros.grid(row=1, column=0, columnspan=2)

        self.button_buscar_livros = tk.Button(self.tab_busca_livros, text="Buscar", command=self.buscar_livros)
        self.button_buscar_livros.grid(row=2, columnspan=2)

        colunas = ("ID", "Título", "Autor", "Ano", "Preço")

        self.tree_resultados = ttk.Treeview(self.tab_busca_livros, columns=colunas, show='headings')

        self.tree_resultados.column("ID", width=0, stretch=tk.NO)
        self.tree_resultados.heading("Título", text="Título")
        self.tree_resultados.heading("Autor", text="Autor")
        self.tree_resultados.heading("Ano", text="Ano de Publicação")
        self.tree_resultados.heading("Preço", text="Preço (R$)")
        self.tree_resultados.grid(row=3, column=0, columnspan=2, sticky='nsew')

        self.button_adicionar_carrinho = tk.Button(self.tab_busca_livros, text="Adicionar ao Carrinho",
                                                   command=self.adicionar_ao_carrinho,
                                                   state=tk.DISABLED)
        self.button_adicionar_carrinho.grid(row=4, column = 0, columnspan=2, pady=10)

        self.tree_resultados.bind("<<TreeviewSelect>>", self.on_treeview_select)
        
        self.tab_busca_livros.grid_columnconfigure(0, weight=1)
        self.tab_busca_livros.grid_rowconfigure(3, weight=1)

    def on_treeview_select(self, event):
        if self.tree_resultados.selection():
            self.button_adicionar_carrinho.config(state=tk.NORMAL)
        else:
            self.button_adicionar_carrinho.config(state=tk.DISABLED)

    def mostra_busca(self, resultados):
        for i in self.tree_resultados.get_children():
            self.tree_resultados.delete(i)

        if resultados:
            for r in resultados:
                self.tree_resultados.insert("", "end", values=r)

    def buscar_livros(self):
        termo_busca = self.entry_busca_livros.get().strip()
        termo_like = f"%{termo_busca}%"
        resultados = []

        if not termo_busca:
            messagebox.showwarning("Atenção", "Por favor, digite um termo para realizar a busca.")
            return []
    
        try:
            conexao = ConexaoBanco().get_conexao()
            if conexao is None: return []

            cursor = conexao.cursor()
            query = "SELECT id_livro, titulo, autor, ano_publicacao, preco FROM LIVRO WHERE titulo LIKE %s OR autor LIKE %s ORDER BY titulo"
            cursor.execute(query, (termo_like, termo_like))
            resultados = cursor.fetchall()
            if not resultados:
                messagebox.showinfo("Resultados", "Nenhum livro encontrado com o termo de busca.")
            self.mostra_busca(resultados)

            cursor.close()
            conexao.close()
        except Exception as e:
            messagebox.showerror("Erro", f"Nenhum registro encontrado para o termo de busca: {e}")
        return resultados
    
    def busca_nome_usuario(self):
        conexao = ConexaoBanco().get_conexao()
        cursor = conexao.cursor()
        query = "SELECT nome FROM USUARIO WHERE id_usuario = %s"
        cursor.execute(query, (self.id_usuario,))
        nome_usuario = cursor.fetchone()[0]
        cursor.close()
        conexao.close()
        return nome_usuario
    
    def busca_carrinho(self):
        id_usuario = self.id_usuario
        conexao = ConexaoBanco().get_conexao()
        cursor = conexao.cursor()
        query = "SELECT id_pedido from PEDIDO WHERE id_usuario = %s AND status_pedido = 'ABERTO'"
        cursor.execute(query, (id_usuario,))
        resultado = cursor.fetchone()
        if resultado:
            id_pedido = resultado[0]
        else:
            data_atual = datetime.today()
            query = "INSERT INTO PEDIDO (data_pedido, valor_pedido, status_pedido, id_usuario) VALUES (%s, 0.00, 'ABERTO', %s)"
            
            cursor.execute(query, (data_atual, id_usuario))
            conexao.commit()

            query_id = "SELECT LAST_INSERT_ID()"
            cursor.execute(query_id)
            id_pedido = cursor.fetchone()[0]
        cursor.close()
        conexao.close()
        return id_pedido
    
    def adicionar_ao_carrinho(self):
        selecao = self.tree_resultados.selection()
        if not selecao:
            messagebox.showwarning("Atenção", "Selecione um livro para adicionar ao carrinho.")
            return
        
        item = self.tree_resultados.item(selecao[0])
        valores = item['values']
        id_livro = valores[0]
        titulo = valores[1]
        autor = valores[2]
        ano_publicacao = valores[3]
        preco = valores[4]

        conexao = None
        try:
            conexao = ConexaoBanco().get_conexao()
            if conexao is None: return

            cursor = conexao.cursor()
            id_pedido = self.busca_carrinho()
            query_check = "SELECT quantidade FROM PEDIDO_LIVRO WHERE id_pedido = %s AND id_livro = %s"
            cursor.execute(query_check, (id_pedido, id_livro))
            item_existente = cursor.fetchone()

            if item_existente:
                nova_quantidade = item_existente[0] + 1
                query_update = "UPDATE PEDIDO_LIVRO SET quantidade = %s WHERE id_pedido = %s AND id_livro = %s"
                cursor.execute(query_update, (nova_quantidade, id_pedido, id_livro))
                conexao.commit()
                messagebox.showinfo("Carrinho", f"Quantidade do livro '{titulo}' atualizada para {nova_quantidade} no carrinho.")

            else:
                query_insert = "INSERT INTO PEDIDO_LIVRO (id_pedido, id_livro, quantidade, preco_unitario) VALUES (%s, %s, 1, %s)"
                cursor.execute(query_insert, (id_pedido, id_livro, preco))

                messagebox.showinfo("Carrinho", f"Livro '{titulo}' adicionado ao carrinho.")
                conexao.commit()
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao adicionar livro ao carrinho: {e}")
        finally:
            if conexao:
                cursor.close()
                conexao.close()
