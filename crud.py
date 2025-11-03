from database import create_connection
from auth import criar_hash_senha, verificar_senha
import mysql.connector
from decimal import Decimal

class UsuarioCRUD:
    @staticmethod
    def criar_usuario(usuario_data):
        connection = create_connection()
        if connection:
            try:
                cursor = connection.cursor()
                hash_senha = criar_hash_senha(usuario_data.senha)
                
                cursor.execute("""
                    INSERT INTO usuarios (nome, email, senha) 
                    VALUES (%s, %s, %s)
                """, (usuario_data.nome, usuario_data.email, hash_senha))
                
                connection.commit()
                return True
            except mysql.connector.Error as e:
                print(f"Erro ao criar usuário: {e}")
                return False
            finally:
                cursor.close()
                connection.close()
    
    @staticmethod
    def autenticar_usuario(email: str, senha: str):
        connection = create_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
                usuario = cursor.fetchone()
                
                if usuario and verificar_senha(senha, usuario['senha']):
                    return usuario
                return None
            finally:
                cursor.close()
                connection.close()
    
    @staticmethod
    def obter_usuario_por_id(usuario_id: int):
        connection = create_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("SELECT id, nome, email, saldo FROM usuarios WHERE id = %s", (usuario_id,))
                usuario = cursor.fetchone()
                if usuario and usuario['saldo'] is not None:
                    usuario['saldo'] = float(usuario['saldo'])
                return usuario
            finally:
                cursor.close()
                connection.close()
    
    @staticmethod
    def obter_usuario_por_email(email: str):
        connection = create_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("SELECT id, nome, email FROM usuarios WHERE email = %s", (email,))
                return cursor.fetchone()
            finally:
                cursor.close()
                connection.close()

class TransacaoCRUD:
    @staticmethod
    def depositar(usuario_id: int, valor: float, descricao: str = "Depósito"):
        connection = create_connection()
        if connection:
            try:
                cursor = connection.cursor()
                
                valor_decimal = Decimal(str(valor))
                
                cursor.execute("UPDATE usuarios SET saldo = saldo + %s WHERE id = %s", (valor_decimal, usuario_id))
                
                cursor.execute("""
                    INSERT INTO transacoes (usuario_id, tipo, valor, descricao)
                    VALUES (%s, 'deposito', %s, %s)
                """, (usuario_id, valor_decimal, descricao))
                
                connection.commit()
                return True
            except mysql.connector.Error as e:
                print(f"Erro no depósito: {e}")
                return False
            finally:
                cursor.close()
                connection.close()
    
    @staticmethod
    def sacar(usuario_id: int, valor: float, descricao: str = "Saque"):
        connection = create_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                
                valor_decimal = Decimal(str(valor))
                
                cursor.execute("SELECT saldo FROM usuarios WHERE id = %s", (usuario_id,))
                usuario = cursor.fetchone()
                
                if usuario and Decimal(str(usuario['saldo'])) >= valor_decimal:
                    cursor.execute("UPDATE usuarios SET saldo = saldo - %s WHERE id = %s", (valor_decimal, usuario_id))
                    
                    cursor.execute("""
                        INSERT INTO transacoes (usuario_id, tipo, valor, descricao)
                        VALUES (%s, 'saque', %s, %s)
                    """, (usuario_id, valor_decimal, descricao))
                    
                    connection.commit()
                    return True
                return False
            except mysql.connector.Error as e:
                print(f"Erro no saque: {e}")
                return False
            finally:
                cursor.close()
                connection.close()
    
    @staticmethod
    def transferir(usuario_id: int, email_destinatario: str, valor: float, descricao: str = "Transferência"):
        connection = create_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                
                valor_decimal = Decimal(str(valor))
                
                # Buscar dados COMPLETOS do remetente (incluindo nome)
                cursor.execute("SELECT id, nome, saldo FROM usuarios WHERE id = %s", (usuario_id,))
                remetente = cursor.fetchone()
                
                # Verificar se destinatário existe
                cursor.execute("SELECT id, nome FROM usuarios WHERE email = %s", (email_destinatario,))
                destinatario = cursor.fetchone()
                
                if not destinatario:
                    return "destinatario_nao_encontrado"
                
                if remetente and Decimal(str(remetente['saldo'])) >= valor_decimal:
                    # Debitar do remetente
                    cursor.execute("UPDATE usuarios SET saldo = saldo - %s WHERE id = %s", (valor_decimal, usuario_id))
                    
                    # Creditar no destinatário
                    cursor.execute("UPDATE usuarios SET saldo = saldo + %s WHERE id = %s", (valor_decimal, destinatario['id']))
                    
                    # Registrar transações
                    desc_remetente = f"Transferência para {destinatario['nome']}"
                    desc_destinatario = f"Transferência recebida de {remetente['nome']}"
                    
                    cursor.execute("""
                        INSERT INTO transacoes (usuario_id, tipo, valor, descricao)
                        VALUES (%s, 'transferencia', %s, %s)
                    """, (usuario_id, valor_decimal, desc_remetente))
                    
                    cursor.execute("""
                        INSERT INTO transacoes (usuario_id, tipo, valor, descricao)
                        VALUES (%s, 'transferencia', %s, %s)
                    """, (destinatario['id'], valor_decimal, desc_destinatario))
                    
                    connection.commit()
                    return "sucesso"
                return "saldo_insuficiente"
            except mysql.connector.Error as e:
                print(f"Erro na transferência: {e}")
                return "erro"
            finally:
                cursor.close()
                connection.close()
    
    @staticmethod
    def obter_transacoes(usuario_id: int):
        connection = create_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("""
                    SELECT tipo, valor, descricao, created_at 
                    FROM transacoes 
                    WHERE usuario_id = %s 
                    ORDER BY created_at DESC
                """, (usuario_id,))
                transacoes = cursor.fetchall()
                for transacao in transacoes:
                    if transacao['valor'] is not None:
                        transacao['valor'] = float(transacao['valor'])
                return transacoes
            finally:
                cursor.close()
                connection.close()