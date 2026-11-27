# Núcleo de Dados

Aplicação web com FastAPI para gestão de clientes, fornecedores, produtos e vendas.

## Executar

```bash
python3 -m pip install -r requirements.txt
cp .env.example .env
python3 -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Acesse http://127.0.0.1:8000/.

Configure a conexão MySQL no arquivo `.env`.
