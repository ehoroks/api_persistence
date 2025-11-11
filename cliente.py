import httpx

BASE_URL = "http://127.0.0.1:8000"

def testar_api():
    r = httpx.get(f"{BASE_URL}/produtos")
    print(r.json())

    r = httpx.get(f"{BASE_URL}/produtos/1")
    print(r.json())

    novo = {"nome": "Monitor Gamer", "categoria": "Eletrônicos", "preco": 1599.90}
    r = httpx.post(f"{BASE_URL}/produtos", json=novo)
    print(r.json())

    atualizado = {"nome": "Monitor Gamer 27”", "categoria": "Eletrônicos", "preco": 1699.90}
    r = httpx.put(f"{BASE_URL}/produtos/1", json=atualizado)
    print(r.json())

    r = httpx.delete(f"{BASE_URL}/produtos/999")
    print(r.json())

    r = httpx.get(f"{BASE_URL}/produtos/maior_preco")
    print(r.json())

    r = httpx.get(f"{BASE_URL}/produtos/menor_preco")
    print(r.json())

    r = httpx.get(f"{BASE_URL}/produtos/media_preco")
    print(r.json())

    r = httpx.get(f"{BASE_URL}/produtos/acima_media")
    print(r.json())

    r = httpx.get(f"{BASE_URL}/produtos/abaixo_media")
    print(r.json())

if __name__ == "__main__":
    testar_api()
