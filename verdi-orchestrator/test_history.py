import requests
import time

def test_history_flow():
    print("1. Requisitando orquestracao...")
    payload = {
        "theme": "Teste Automatizado do Historico",
        "products": ["artigos"],
        "video_duration": 15,
        "reels_count": 3,
        "article_length": "curto",
        "specialists": [{"name": "AI", "role": "Tester"}]
    }
    
    res = requests.post("http://localhost:8000/api/orchestrate", json=payload)
    if res.status_code == 200:
        print("Orquestracao feita com sucesso.")
    else:
        print("Erro na orquestracao:", res.text)
        return
        
    print("2. Verificando endpoint de historico...")
    res_hist = requests.get("http://localhost:8000/api/history")
    
    if res_hist.status_code == 200:
        data = res_hist.json()
        print(f"Encontrou {len(data)} itens no historico.")
        if len(data) > 0:
            print("Ultimo item:", data[0])
            down_url = f"http://localhost:8000/api/history/{data[0]['id']}/download"
            print(f"Fazendo teste de download para {down_url}")
            res_down = requests.get(down_url)
            print(f"Status do download: {res_down.status_code}, Tamanho: {len(res_down.content)} bytes")
    else:
        print("Erro no historico:", res_hist.text)

if __name__ == "__main__":
    test_history_flow()
