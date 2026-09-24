import time
import requests
import random
import json
import hashlib
from config import (
    LIMITES_PRECO, 
    PRECO_MAXIMO_PADRAO, 
    SHOPEE_APP_KEY,
    SHOPEE_APP_SECRET
)

# Filtro de qualidade mais flexível para destravar o bot
NOTA_MINIMA = 4.0
VENDAS_MINIMAS = 1

def e_produto_valido(item, termo_busca):
    try:
        preco_promocional = float(item.get("price", 0))
        if preco_promocional <= 0:
            return False

        termo_limpo = termo_busca.lower().strip()
        teto_maximo = LIMITES_PRECO.get(termo_limpo, PRECO_MAXIMO_PADRAO)

        if preco_promocional > teto_maximo:
            return False

        # Validação de Qualidade
        rating = float(item.get("ratingStar") or 0.0)
        vendas = int(item.get("historicalSold") or 0)

        # Só rejeita se o item TIVER nota cadastrada e for menor que 4.0
        if 0 < rating < NOTA_MINIMA:
            return False

        # Garante ao menos 1 venda realizada
        if vendas < VENDAS_MINIMAS:
            return False

        return True
    except Exception:
        return False

def gerar_assinatura_shopee(payload_str, timestamp):
    base_string = f"{SHOPEE_APP_KEY}{timestamp}{payload_str}{SHOPEE_APP_SECRET}"
    return hashlib.sha256(base_string.encode('utf-8')).hexdigest()

def buscar_ofertas_shopee():
    termos_pesquisa = list(LIMITES_PRECO.keys())
    random.shuffle(termos_pesquisa)
    
    ofertas_encontradas = []
    url = "https://open-api.affiliate.shopee.com.br/graphql"

    for termo in termos_pesquisa:
        timestamp = int(time.time())

        query = """
        query productOfferV2($keyword: String, $limit: Int) {
          productOfferV2(keyword: $keyword, limit: $limit) {
            nodes {
              itemId
              productName
              price
              offerLink
              imageUrl
              ratingStar
              historicalSold
            }
          }
        }
        """

        payload = {
            "query": query,
            "variables": {
                "keyword": termo,
                "limit": 10
            }
        }

        payload_str = json.dumps(payload, separators=(',', ':'))
        signature = gerar_assinatura_shopee(payload_str, timestamp)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"SHA256 Credential={SHOPEE_APP_KEY}, Timestamp={timestamp}, Signature={signature}"
        }

        try:
            # Timeout aumentado de 8s para 25s para evitar erros de conexão na Shopee
            response = requests.post(url, headers=headers, data=payload_str, timeout=25)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get("data", {}).get("productOfferV2", {}).get("nodes", []) or []

                count_categoria = 0
                for item in items:
                    if e_produto_valido(item, termo):
                        preco = float(item.get("price", 0))
                        
                        ofertas_encontradas.append({
                            "item_id": str(item.get("itemId")),
                            "title": item.get("productName"),
                            "price": preco,
                            "old_price": preco,
                            "link": item.get("offerLink"),
                            "image": item.get("imageUrl"),
                            "rating": float(item.get("ratingStar") or 0.0),
                            "vendas": int(item.get("historicalSold") or 0),
                            "categoria": termo.lower().strip()
                        })
                        count_categoria += 1
                        if count_categoria >= 2:
                            break
        except Exception as e:
            print(f"❌ Erro/Timeout na busca de '{termo}': {e}")

    return ofertas_encontradas