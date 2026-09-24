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
        
        # Se preço for 0 ou inválido, descarta
        if preco_promocional <= 0:
            return False

        # Validação do Teto Máximo de Preço por Categoria
        termo_limpo = termo_busca.lower().strip()
        teto_maximo = LIMITES_PRECO.get(termo_limpo, PRECO_MAXIMO_PADRAO)

        # Regra de Ouro: Se o produto custa até o limite que você definiu, ele é VÁLIDO!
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
    termos_rodada = termos_pesquisa[:40]

    for termo in termos_rodada:
        teto = LIMITES_PRECO.get(termo, PRECO_MAXIMO_PADRAO)
        print(f"🔎 Pesquisando termo: '{termo}' (Teto Máximo: R$ {teto:.2f})")
        
        url = "https://open-api.affiliate.shopee.com.br/graphql"
        timestamp = int(time.time())

        # GraphQL Query otimizada
        query = """
        query ProductOfferV2($keyword: String) {
          productOfferV2(keyword: $keyword, limit: 20) {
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
            "variables": {"keyword": termo}
        }

        payload_str = json.dumps(payload)
        signature = gerar_assinatura_shopee(payload_str, timestamp)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"SHA256 Credential={SHOPEE_APP_KEY}, Timestamp={timestamp}, Signature={signature}"
        }

        try:
            response = requests.post(url, headers=headers, data=payload_str, timeout=10)
            if response.status_code == 200:
                data = response.json()
                items = data.get("data", {}).get("productOfferV2", {}).get("nodes", [])
                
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
                print(f"⚠️ Erro na resposta da Shopee para '{termo}': {response.status_code}")
        except Exception as e:
            print(f"❌ Falha de conexão ao buscar '{termo}': {e}")

    return ofertas_encontradas