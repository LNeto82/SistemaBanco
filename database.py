import mysql.connector
from mysql.connector import Error
from decimal import Decimal

def create_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='banco_app',
            user='root',
            password='root',
            auth_plugin='mysql_native_password'
        )
        return connection
    except Error as e:
        print(f"Erro ao conectar ao MySQL: {e}")
        return None

def init_db():
    connection = None
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='root',
            auth_plugin='mysql_native_password'
        )
        
        if connection:
            cursor = connection.cursor()
            
            cursor.execute("CREATE DATABASE IF NOT EXISTS banco_app")
            cursor.execute("USE banco_app")
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nome VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    senha VARCHAR(255) NOT NULL,
                    saldo DECIMAL(15,2) DEFAULT 0.00,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transacoes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    usuario_id INT,
                    tipo ENUM('deposito', 'saque', 'transferencia'),
                    valor DECIMAL(15,2),
                    descricao VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                )
            """)
            
            connection.commit()
            print("Banco de dados inicializado com sucesso!")
            
    except Error as e:
        print(f"Erro ao inicializar banco: {e}")
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

init_db()