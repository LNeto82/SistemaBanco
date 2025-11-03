from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from models import UsuarioCreate, UsuarioLogin, TransacaoCreate, TransferenciaCreate
from crud import UsuarioCRUD, TransacaoCRUD
from auth import criar_token_acesso, verificar_token_acesso
import os

app = FastAPI(title="Sistema Bancário")

# Configurar CORS para mobile
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite acesso de qualquer origem (mobile, web, etc)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir arquivos estáticos (CSS, JS, imagens)
app.mount("/static", StaticFiles(directory="."), name="static")

# Dependência para verificar token
async def obter_usuario_atual(authorization: str = Header(...)):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Token inválido")
    
    token = authorization.split(" ")[1]
    payload = verificar_token_acesso(token)
    
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado")
    
    return payload

# Single Page Application
@app.get("/", response_class=HTMLResponse)
async def read_root():
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Banco App - Backend Rodando</h1><p>API está funcionando! Use o frontend mobile.</p>")

# API Routes
@app.post("/api/cadastro")
async def cadastrar_usuario(usuario: UsuarioCreate):
    try:
        if UsuarioCRUD.criar_usuario(usuario):
            return {"message": "Usuário criado com sucesso"}
        raise HTTPException(status_code=400, detail="Erro ao criar usuário")
    except Exception as e:
        print(f"Erro no cadastro: {e}")
        raise HTTPException(status_code=400, detail="Erro ao criar usuário")

@app.post("/api/login")
async def login_usuario(usuario: UsuarioLogin):
    try:
        usuario_db = UsuarioCRUD.autenticar_usuario(usuario.email, usuario.senha)
        if usuario_db:
            token = criar_token_acesso({"sub": usuario_db['email'], "user_id": usuario_db['id']})
            return {
                "access_token": token,
                "token_type": "bearer",
                "user_id": usuario_db['id'],
                "nome": usuario_db['nome']
            }
        raise HTTPException(status_code=401, detail="Credenciais inválidas")
    except Exception as e:
        print(f"Erro no login: {e}")
        raise HTTPException(status_code=500, detail="Erro interno no servidor")

@app.get("/api/usuario")
async def obter_dados_usuario(payload: dict = Depends(obter_usuario_atual)):
    try:
        usuario = UsuarioCRUD.obter_usuario_por_id(payload['user_id'])
        if usuario:
            return usuario
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    except Exception as e:
        print(f"Erro ao obter usuário: {e}")
        raise HTTPException(status_code=500, detail="Erro interno no servidor")

@app.post("/api/deposito")
async def realizar_deposito(transacao: TransacaoCreate, payload: dict = Depends(obter_usuario_atual)):
    try:
        if TransacaoCRUD.depositar(payload['user_id'], transacao.valor, transacao.descricao):
            return {"message": "Depósito realizado com sucesso"}
        raise HTTPException(status_code=400, detail="Erro ao realizar depósito")
    except Exception as e:
        print(f"Erro no depósito: {e}")
        raise HTTPException(status_code=400, detail="Erro ao realizar depósito")

@app.post("/api/saque")
async def realizar_saque(transacao: TransacaoCreate, payload: dict = Depends(obter_usuario_atual)):
    try:
        if TransacaoCRUD.sacar(payload['user_id'], transacao.valor, transacao.descricao):
            return {"message": "Saque realizado com sucesso"}
        raise HTTPException(status_code=400, detail="Saldo insuficiente ou erro ao realizar saque")
    except Exception as e:
        print(f"Erro no saque: {e}")
        raise HTTPException(status_code=400, detail="Saldo insuficiente ou erro ao realizar saque")

@app.post("/api/transferencia")
async def realizar_transferencia(transferencia: TransferenciaCreate, payload: dict = Depends(obter_usuario_atual)):
    try:
        resultado = TransacaoCRUD.transferir(
            payload['user_id'], 
            transferencia.email_destinatario, 
            transferencia.valor, 
            transferencia.descricao
        )
        
        if resultado == "sucesso":
            return {"message": "Transferência realizada com sucesso"}
        elif resultado == "saldo_insuficiente":
            raise HTTPException(status_code=400, detail="Saldo insuficiente")
        elif resultado == "destinatario_nao_encontrado":
            raise HTTPException(status_code=404, detail="Destinatário não encontrado")
        else:
            raise HTTPException(status_code=400, detail="Erro ao realizar transferência")
    except Exception as e:
        print(f"Erro na transferência: {e}")
        raise HTTPException(status_code=500, detail="Erro interno no servidor")

@app.get("/api/transacoes")
async def obter_transacoes(payload: dict = Depends(obter_usuario_atual)):
    try:
        transacoes = TransacaoCRUD.obter_transacoes(payload['user_id'])
        return {"transacoes": transacoes}
    except Exception as e:
        print(f"Erro ao obter transações: {e}")
        raise HTTPException(status_code=500, detail="Erro ao carregar transações")

# Rota de saúde para verificar se o servidor está rodando
@app.get("/api/health")
async def health_check():
    return {"status": "online", "message": "Banco App API está funcionando!"}

if __name__ == "__main__":
    import uvicorn
    # Rodar em 0.0.0.0 para aceitar conexões de qualquer IP (incluindo mobile)
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        access_log=True
    )