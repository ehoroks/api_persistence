import asyncio

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="API de Produtos")
lock = asyncio.Lock()

origins = [
    "*",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

produtos_df = pd.read_csv("produtos.csv").astype({"id": int, "preco": float})

contador_id = produtos_df["id"].max() + 1 if not produtos_df.empty else 1

class Produto(BaseModel):
    nome: str
    categoria: str
    preco: float

@app.get("/produtos/maior_preco")
def produto_maior_preco():
    if produtos_df.empty:
        raise HTTPException(status_code=404, detail="Nenhum produto cadastrado")
    maior = produtos_df.loc[produtos_df["preco"].idxmax()]
    return {"nome": maior["nome"], "preco": float(maior["preco"])}

@app.get("/produtos/menor_preco")
def produto_menor_preco():
    if produtos_df.empty:
        raise HTTPException(status_code=404, detail="Nenhum produto cadastrado")
    menor = produtos_df.loc[produtos_df["preco"].idxmin()]
    return {"nome": menor["nome"], "preco": float(menor["preco"])}

@app.get("/produtos/media_preco")
def media_preco():
    if produtos_df.empty:
        raise HTTPException(status_code=404, detail="Nenhum produto cadastrado")
    media = produtos_df["preco"].mean()
    return {"media_precos": round(media, 2)}

@app.get("/produtos/acima_media")
def produtos_acima_media():
    if produtos_df.empty:
        raise HTTPException(status_code=404, detail="Nenhum produto cadastrado")
    media = produtos_df["preco"].mean()
    acima = produtos_df[produtos_df["preco"] >= media]
    return acima.astype({"id": int, "preco": float}).to_dict(orient="records")

@app.get("/produtos/abaixo_media")
def produtos_abaixo_media():
    if produtos_df.empty:
        raise HTTPException(status_code=404, detail="Nenhum produto cadastrado")
    media = produtos_df["preco"].mean()
    abaixo = produtos_df[produtos_df["preco"] < media]
    return abaixo.astype({"id": int, "preco": float}).to_dict(orient="records")

@app.get("/produtos")
def listar_produtos():
    return produtos_df.astype({"id": int, "preco": float}).to_dict(orient="records")

@app.get("/produtos/{id}")
def obter_produto(id: int):
    global produtos_df
    produto = produtos_df[produtos_df["id"] == id]
    if produto.empty:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return produto.iloc[0].to_dict()

@app.post("/produtos")
async def criar_produto(produto: Produto):
    async with lock:
        global produtos_df, contador_id
        existente = produtos_df[produtos_df["nome"].str.lower() == produto.nome.lower()]
        if not existente.empty:
            produtos_df.loc[produtos_df["nome"].str.lower() == produto.nome.lower(),
                            ["categoria", "preco"]] = [produto.categoria, produto.preco]
            produtos_df.to_csv("produtos.csv", index=False)
            return {"mensagem": "Produto já existia e foi atualizado"}

        novo_produto = {
            "id": int(contador_id),
            "nome": produto.nome,
            "categoria": produto.categoria,
            "preco": float(produto.preco)
        }
        contador_id += 1

        produtos_df = pd.concat([produtos_df, pd.DataFrame([novo_produto])], ignore_index=True)
        produtos_df.to_csv("produtos.csv", index=False)

        return {"mensagem": "Produto adicionado com sucesso", "produto": novo_produto}

@app.put("/produtos/{id}")
async def atualizar_produto(id: int, produto: Produto):
    async with lock:
        global produtos_df
        if produtos_df[produtos_df["id"] == id].empty:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        produtos_df.loc[produtos_df["id"] == id, ["nome", "categoria", "preco"]] = [
            produto.nome, produto.categoria, produto.preco
        ]
        produtos_df.to_csv("produtos.csv", index=False)
        return {"mensagem": "Produto atualizado com sucesso"}

@app.delete("/produtos/{id}")
async def deletar_produto(id: int):
    async with lock:
        global produtos_df
        if produtos_df[produtos_df["id"] == id].empty:
            raise HTTPException(status_code=404, detail="Produto não encontrado")
        produtos_df = produtos_df[produtos_df["id"] != id]
        produtos_df.to_csv("produtos.csv", index=False)
        return {"mensagem": "Produto removido com sucesso"}
