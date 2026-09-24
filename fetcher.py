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

# Métricas mínimas de qualidade para recomendação
NOTA_MINIMA = 4.5       # Nota mínima do produto (ex: 4.5 de 5.0)
VENDAS_MINIMAS = 5      # Mínimo de unidades vendidas

def e_produto_valido(item, termo_busca):
    """ Valida preço, limite de orçamento e reputação/vendas do produto """
    try:
        preco_promocional = float(item.get("price", 0))
        if preco_promocional <= 0:
            return False

        # Validação de teto de preço
        termo_limpo = termo_busca.lower().strip()
        teto_maximo = LIMITES_PRECO.get(termo_limpo, PRECO_MAXIMO_PADRAO)
        if preco_promocional > teto_maximo:
            return False

        # Validação de Qualidade (Nota e Vendas)
        rating = float(item.get("ratingStar", 0) or 0)
        vendas = int(item.get("historicalSold", 0) or 0)

        # Se o produto tem nota cadastrada e é abaixo do mínimo, rejeita
        if rating > 0 and rating < NOTA_MINIMA:
            return False

        # Se o produto tem 0 vendas, rejeita (evita produtos sem avaliação)
        if vendas < VENDAS_MINIMAS:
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

    for termo in termos_pesquisa:
        timestamp = int(time.time())

        # GraphQL Query incluindo ratingStar e historicalSold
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
                "limit": 15  # Aumentado para 15 para ter margem após os filtros de qualidade
            }
        }

        payload_str = json.dumps(payload, separators=(',', ':'))
        signature = gerar_assinatura_shopee(payload_str, timestamp)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"SHA256 Credential={SHOPEE_APP_KEY}, Timestamp={timestamp}, Signature={signature}"
        }

        try:
            response = requests.post(url, headers=headers, data=payload_str, timeout=8)
            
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
                            "rating": float(item.get("ratingStar", 0) or 0),
                            "vendas": int(item.get("historicalSold", 0) or 0),
                            "categoria": termo.lower().strip()
                        })
                        count_categoria += 1
                        if count_categoria >= 2:
                            break
        except Exception as e:
            print(f"❌ Erro na busca de '{termo}': {e}")

    return ofertas_encontradas