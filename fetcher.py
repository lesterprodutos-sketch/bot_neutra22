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
    """ Valida se o produto cabe no teto do orçamento e tem preço válido """
    try:
        preco_promocional = float(item.get("price", 0))
        
        if preco_promocional <= 0:
            return False

        termo_limpo = termo_busca.lower().strip()
        teto_maximo = LIMITES_PRECO.get(termo_limpo, PRECO_MAXIMO_PADRAO)

        if preco_promocional > teto_maximo:
            return False

        return True
    except Exception as e:
        print(f"Erro ao validar item: {e}")
        return False

def gerar_assinatura_shopee(payload_str, timestamp):
    base_string = f"{SHOPEE_APP_KEY}{timestamp}{payload_str}{SHOPEE_APP_SECRET}"
    return hashlib.sha256(base_string.encode('utf-8')).hexdigest()

def buscar_ofertas_shopee():
    termos_pesquisa = list(LIMITES_PRECO.keys())
    random.shuffle(termos_pesquisa)
    
    ofertas_encontradas = []
    # Testamos 15 termos por ciclo para evitar throttling da API
    termos_rodada = termos_pesquisa[:15]

    url = "https://open-api.affiliate.shopee.com.br/graphql"

    for termo in termos_rodada:
        teto = LIMITES_PRECO.get(termo, PRECO_MAXIMO_PADRAO)
        timestamp = int(time.time())

        # Query GraphQL simplificada
        query = """
        query productOfferV2($keyword: String, $limit: Int) {
          productOfferV2(keyword: $keyword, limit: $limit) {
            nodes {
              itemId
              productName
              price
              priceBeforeDiscount
              offerLink
              imageUrl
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

        # Formatacao estrita do JSON para a assinatura SHA256
        payload_str = json.dumps(payload, separators=(',', ':'))
        signature = gerar_assinatura_shopee(payload_str, timestamp)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"SHA256 Credential={SHOPEE_APP_KEY}, Timestamp={timestamp}, Signature={signature}"
        }

        try:
            response = requests.post(url, headers=headers, data=payload_str, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Exibe se a API GraphQL retornou erros internos de autenticacao/query
                if "errors" in data:
                    print(f"⚠️ API Shopee Recusou '{termo}': {data['errors'][0].get('message')}")
                    continue

                items = data.get("data", {}).get("productOfferV2", {}).get("nodes", []) or []
                print(f"🔎 Termo '{termo}' -> Retornou {len(items)} produtos da API.")

                for item in items:
                    if e_produto_valido(item, termo):
                        preco_antigo = float(item.get("priceBeforeDiscount") or item.get("price") or 0)
                        
                        ofertas_encontradas.append({
                            "item_id": str(item.get("itemId")),
                            "title": item.get("productName"),
                            "price": float(item.get("price")),
                            "old_price": preco_antigo if preco_antigo > float(item.get("price")) else float(item.get("price")),
                            "link": item.get("offerLink"),
                            "image": item.get("imageUrl")
                        })
            else:
                print(f"❌ Erro HTTP {response.status_code} na Shopee para '{termo}'")
        except Exception as e:
            print(f"❌ Falha de conexão ao buscar '{termo}': {e}")

    return ofertas_encontradas