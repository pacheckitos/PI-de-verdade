#  pip install mysql-connector-python

# python.exe -m pip install --upgrade pip

import mysql.connector
from mysql.connector import Error
from tkinter import messagebox

class ConexaoBanco:
    def get_conexao(self):
        conexao = None
        try:
            conexao = mysql.connector.connect(
                host='localhost',
                database='livraria_db',
                user='root',
                password=''
            )
        except Error as e:
            messagebox.showerror("Erro de conexão", f"Erro ao conectar ao banco de dados: {e}")
        return conexao