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

def e_produto_valido(item, termo_busca):
    try:
        preco_promocional = float(item.get("price", 0))
        if preco_promocional <= 0:
            return False

        termo_limpo = termo_busca.lower().strip()
        # Procura o teto do preço ignorando diferenças de maiúsculas/minúsculas
        teto_maximo = PRECO_MAXIMO_PADRAO
        for chave, valor in LIMITES_PRECO.items():
            if chave.lower().strip() == termo_limpo:
                teto_maximo = valor
                break

        if preco_promocional > teto_maximo:
            print(f"⚠️ Rejeitado por Preço: '{item.get('productName')[:30]}' (R$ {preco_promocional} > Teto R$ {teto_maximo})")
            return False

        # Valida avaliação se existir
        rating = float(item.get("ratingStar") or 0.0)
        if 0 < rating < 4.0:
            print(f"⚠️ Rejeitado por Nota Baixa: '{item.get('productName')[:30]}' (Nota: {rating})")
            return False

        return True
    except Exception as e:
        return False

def gerar_assinatura_shopee(payload_str, timestamp):
    base_string = f"{SHOPEE_APP_KEY}{timestamp}{payload_str}{SHOPEE_APP_SECRET}"
    return hashlib.sha256(base_string.encode('utf-8')).hexdigest()

def buscar_ofertas_shopee():
    termos_pesquisa = list(LIMITES_PRECO.keys())
    random.shuffle(termos_pesquisa)
    
    ofertas_encontradas = []
    url = "https://open-api.affiliate.shopee.com.br/graphql"

    # Seleciona 5 termos por ciclo para evitar requisições pesadas
    termos_ciclo = termos_pesquisa[:5]

    for termo in termos_ciclo:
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
                "limit": 20
            }
        }

        payload_str = json.dumps(payload, separators=(',', ':'))
        signature = gerar_assinatura_shopee(payload_str, timestamp)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"SHA256 Credential={SHOPEE_APP_KEY}, Timestamp={timestamp}, Signature={signature}"
        }

        try:
            response = requests.post(url, headers=headers, data=payload_str, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get("data", {}).get("productOfferV2", {}).get("nodes", []) or []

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
        except Exception as e:
            print(f"❌ Erro na busca de '{termo}': {e}")

    return ofertas_encontradas