from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import AliasChoices, BaseModel, Field
from typing import Optional
import mysql.connector
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="API NucleoDeDados")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", include_in_schema=False)
def pagina_inicial():
    return FileResponse(Path(__file__).with_name("index.html"))

def get_db():
    password = os.getenv("DB_PASSWORD")
    if not password:
        raise HTTPException(
            status_code=503,
            detail="Configure DB_PASSWORD no arquivo .env local. Não coloque a senha em .env.example.",
        )
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "NucleoDeDados"),
        user=os.getenv("DB_USER", "root"),
        password=password,
        ssl_disabled=True,
    )

class Cliente(BaseModel):
    nome: str
    Documento: Optional[str] = Field(default=None, validation_alias=AliasChoices("Documento", "documento"))
    Telefone: Optional[str] = Field(default=None, validation_alias=AliasChoices("Telefone", "telefone"))
    email: Optional[str] = Field(default=None, validation_alias=AliasChoices("email", "Email"))
    Endereco: Optional[str] = Field(default=None, validation_alias=AliasChoices("Endereco", "endereco"))
    Estado: Optional[str] = Field(default=None, validation_alias=AliasChoices("Estado", "estado"))

class Fornecedor(BaseModel):
    nome: str
    Documento: Optional[str] = Field(default=None, validation_alias=AliasChoices("Documento", "documento", "cnpj"))
    Telefone: Optional[str] = Field(default=None, validation_alias=AliasChoices("Telefone", "telefone"))
    email: Optional[str] = Field(default=None, validation_alias=AliasChoices("email", "Email"))
    Endereco: Optional[str] = Field(default=None, validation_alias=AliasChoices("Endereco", "endereco"))
    Estado: Optional[str] = Field(default=None, validation_alias=AliasChoices("Estado", "estado"))

class Produto(BaseModel):
    Idfornecedor: int = Field(validation_alias=AliasChoices("Idfornecedor", "idfornecedor", "fornecedor_id"))
    Codigo: Optional[str] = Field(default=None, validation_alias=AliasChoices("Codigo", "codigo"))
    Descricao: Optional[str] = Field(default=None, validation_alias=AliasChoices("Descricao", "descricao", "nome"))
    Estoque: int = Field(validation_alias=AliasChoices("Estoque", "estoque"))
    preco: float = Field(validation_alias=AliasChoices("preco", "Preco"))

class Venda(BaseModel):
    idCliente: int = Field(validation_alias=AliasChoices("idCliente", "cliente_id"))
    idProduto: int = Field(validation_alias=AliasChoices("idProduto", "produto_id"))
    Quantidade: int = Field(validation_alias=AliasChoices("Quantidade", "quantidade"))
    valor: float = Field(validation_alias=AliasChoices("valor", "valor_total"))

# --- CLIENTES ---
@app.get("/clientes")
def listar_clientes(nome: Optional[str] = None, email: Optional[str] = None):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    sql = """
        SELECT id, Documento, Nome AS nome, Telefone AS telefone,
               Email AS email, Endereco, Estado
        FROM TdClientes
        WHERE 1=1
    """
    params = []
    if nome:
        sql += " AND nome LIKE %s"
        params.append(f"%{nome}%")
    if email:
        sql += " AND email LIKE %s"
        params.append(f"%{email}%")
    cursor.execute(sql, tuple(params))
    dados = cursor.fetchall()
    cursor.close()
    db.close()
    return dados

@app.post("/clientes")
def criar_cliente(cliente: Cliente):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO TdClientes (Documento,nome,Telefone,Email,Endereco,Estado) VALUES (%s, %s, %s, %s, %s, %s)",
        (cliente.Documento, cliente.nome, cliente.Telefone, cliente.email, cliente.Endereco, cliente.Estado),
    )
    db.commit()
    novo_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"id": novo_id, **cliente.model_dump()}

@app.put("/clientes/{id}")
def atualizar_cliente(id: int, cliente: Cliente):
    db = get_db()  # use a mesma função de conexão que você já tem
    cursor = db.cursor()
    cursor.execute(
        """UPDATE TdClientes
           SET Documento=%s, nome=%s, Telefone=%s, Email=%s, Endereco=%s, Estado=%s
           WHERE id=%s""",
        (cliente.Documento, cliente.nome, cliente.Telefone,
         cliente.email, cliente.Endereco, cliente.Estado, id))
    db.commit()
    if cursor.rowcount == 0:
        cursor.close()
        db.close()
        return {"mensagem": "Cliente não encontrado"}
    cursor.close()
    db.close()
    return {"id": id, **cliente.model_dump()}

@app.delete("/clientes/{id}")
def deletar_cliente(id: int):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM TdClientes WHERE id=%s", (id,))
    db.commit()
    cursor.close()
    db.close()
    return {"mensagem": "Cliente removido"}

# --- FORNECEDORES ---
@app.get("/fornecedores")
def listar_fornecedores(nome: Optional[str] = None):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    sql = """
        SELECT Id AS id, Documento, Nome AS nome, Email AS email,
               Telefone AS telefone, Endereco, Estado
        FROM tdFornecedores
        WHERE 1=1
    """
    params = []
    if nome:
        sql += " AND nome LIKE %s"
        params.append(f"%{nome}%")
    cursor.execute(sql, tuple(params))
    dados = cursor.fetchall()
    cursor.close()
    db.close()
    return dados

@app.post("/fornecedores")
def criar_fornecedor(fornecedor: Fornecedor):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO tdFornecedores (Documento,nome,Telefone,Email,Endereco,Estado) VALUES (%s, %s, %s, %s, %s, %s)",
        (fornecedor.Documento, fornecedor.nome, fornecedor.Telefone, fornecedor.email, fornecedor.Endereco, fornecedor.Estado),
    )
    db.commit()
    novo_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"id": novo_id, **fornecedor.model_dump()}

@app.put("/fornecedores/{id}")
def atualizar_fornecedor(id: int, fornecedor: Fornecedor):
    db = get_db()  # use a mesma função de conexão que você já tem
    cursor = db.cursor()
    cursor.execute(
        """UPDATE tdFornecedores
           SET Documento=%s, nome=%s, Telefone=%s, Email=%s, Endereco=%s, Estado=%s
           WHERE id=%s""",
        (fornecedor.Documento, fornecedor.nome, fornecedor.Telefone,
         fornecedor.email, fornecedor.Endereco, fornecedor.Estado, id)
    )
    db.commit()
    if cursor.rowcount == 0:
        cursor.close()
        db.close()
        return {"mensagem": "Fornecedor não encontrado"}
    cursor.close()
    db.close()
    return {"id": id, **fornecedor.model_dump()}

@app.delete("/fornecedores/{id}")
def deletar_fornecedor(id: int):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM tdFornecedores WHERE id=%s", (id,))
    db.commit()
    cursor.close()
    db.close()
    return {"mensagem": "Fornecedor removido"}

# --- PRODUTOS ---
@app.get("/produtos")
def listar_produtos(nome: Optional[str] = None, preco_max: Optional[float] = None):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    sql = """
        SELECT p.Id AS id, p.Codigo, p.Descricao, p.Nome,
               COALESCE(NULLIF(p.Nome, ''), p.Descricao) AS nome,
               p.Estoque AS estoque, p.preco,
               p.IdFornecedor AS fornecedor_id, f.Nome AS fornecedor_nome
        FROM tdProdutos p
        LEFT JOIN tdFornecedores f ON p.IdFornecedor = f.id
        WHERE 1=1
    """
    params = []
    if nome:
        sql += " AND (p.Nome LIKE %s OR p.Descricao LIKE %s)"
        params.extend((f"%{nome}%", f"%{nome}%"))
    if preco_max is not None:
        sql += " AND p.preco <= %s"
        params.append(preco_max)
    cursor.execute(sql, tuple(params))
    dados = cursor.fetchall()
    cursor.close()
    db.close()
    return dados

@app.post("/produtos")
def criar_produto(produto: Produto):
    db = get_db()
    cursor = db.cursor()
    codigo = produto.Codigo or produto.Descricao or ""
    nome = produto.Descricao or codigo
    cursor.execute(
        "INSERT INTO tdProdutos (IdFornecedor,Codigo,Nome,Descricao,Estoque,preco) VALUES (%s, %s, %s, %s, %s, %s)",
        (produto.Idfornecedor, codigo, nome, produto.Descricao, produto.Estoque, produto.preco),
    )
    db.commit()
    novo_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"id": novo_id, **produto.model_dump()}

@app.put("/produtos/{id}")
def atualizar_produto(id: int, produto: Produto):
    db = get_db()  # use a mesma função de conexão que você já tem
    cursor = db.cursor()
    codigo = produto.Codigo or produto.Descricao or ""
    nome = produto.Descricao or codigo
    cursor.execute(
        """UPDATE tdProdutos
           SET IdFornecedor=%s, Codigo=%s, Nome=%s, Descricao=%s, Estoque=%s, Preco=%s
           WHERE id=%s""",
        (produto.Idfornecedor, codigo, nome, produto.Descricao, produto.Estoque, produto.preco, id))
    db.commit()
    if cursor.rowcount == 0:
        cursor.close()
        db.close()
        return {"mensagem": "Produto não encontrado"}
    cursor.close()
    db.close()
    return {"id": id, **produto.model_dump()}

@app.delete("/produtos/{id}")
def deletar_produto(id: int):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM tdProdutos WHERE id=%s", (id,))
    db.commit()
    cursor.close()
    db.close()
    return {"mensagem": "Produto removido"}

# --- VENDAS ---
@app.get("/vendas")
def listar_vendas(cliente_id: Optional[int] = None):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    sql = """
        SELECT v.Id AS id, v.idCliente, v.idProduto,
               v.Quantidade AS quantidade, v.Valor AS valor_total,
               c.Nome AS cliente_nome,
               COALESCE(NULLIF(p.Nome, ''), p.Descricao, p.Codigo) AS produto_nome
        FROM tdVendas v
        INNER JOIN TdClientes c ON v.idCliente = c.id
        INNER JOIN tdProdutos p ON v.idProduto = p.id
        WHERE 1=1
    """
    params = []
    if cliente_id:
        sql += " AND v.idCliente = %s"
        params.append(cliente_id)
    cursor.execute(sql, tuple(params))
    dados = cursor.fetchall()
    cursor.close()
    db.close()
    return dados

@app.post("/vendas")
def registrar_venda(venda: Venda):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO tdVendas (idCliente, idProduto, quantidade, valor) VALUES (%s, %s, %s, %s)",
        (venda.idCliente, venda.idProduto, venda.Quantidade, venda.valor),
    )
    db.commit()
    novo_id = cursor.lastrowid
    cursor.close()
    db.close()
    return {"id": novo_id, **venda.model_dump()}

@app.put("/vendas/{id}")
def atualizar_venda(id: int, venda: Venda):
    db = get_db()  # use a mesma função de conexão que você já tem
    cursor = db.cursor()
    cursor.execute(
        """UPDATE tdVendas
           SET idCliente=%s, idProduto=%s, quantidade=%s, valor=%s
           WHERE id=%s""",
        (venda.idCliente, venda.idProduto, venda.Quantidade, venda.valor, id))
    db.commit()
    if cursor.rowcount == 0:
        cursor.close()
        db.close()
        return {"mensagem": "Venda não encontrada"}
    cursor.close()
    db.close()
    return {"id": id, **venda.model_dump()}

@app.delete("/vendas/{id}")
def deletar_venda(id: int):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("DELETE FROM tdVendas WHERE id=%s", (id,))
    db.commit()
    cursor.close()
    db.close()
    return {"mensagem": "Venda cancelada"}
