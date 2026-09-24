import time
import requests
import random
import json
import hashlib
import unicodedata
from config import (
    LIMITES_PRECO, 
    PRECO_MAXIMO_PADRAO, 
    SHOPEE_APP_KEY,
    SHOPEE_APP_SECRET
)

def remover_acentos(texto):
    """ Remove acentos e caracteres especiais para nao quebrar a busca da Shopee """
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )

def e_produto_valido(item, termo_busca):
    try:
        preco_promocional = float(item.get("price", 0))
        if preco_promocional <= 0:
            return False

        termo_limpo = termo_busca.lower().strip()
        
        # Define o teto de preco
        teto_maximo = PRECO_MAXIMO_PADRAO
        for chave, valor in LIMITES_PRECO.items():
            if chave.lower().strip() == termo_limpo:
                teto_maximo = valor
                break

        if preco_promocional > teto_maximo:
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

    # Pega os primeiros 6 termos da lista
    termos_ciclo = termos_pesquisa[:6]

    for termo in termos_ciclo:
        timestamp = int(time.time())
        termo_formatado = remover_acentos(termo.strip())

        # Query GraphQL Simplificada (Compativel com 100% das chaves da Shopee)
        query = """
        query productOfferV2($keyword: String, $limit: Int) {
          productOfferV2(keyword: $keyword, limit: $limit) {
            nodes {
              itemId
              productName
              price
              offerLink
              imageUrl
            }
          }
        }
        """

        payload = {
            "query": query,
            "variables": {
                "keyword": termo_formatado,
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
            response = requests.post(url, headers=headers, data=payload_str, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                # Se houver erro retornado pela API da Shopee, imprime no log
                if "errors" in data:
                    print(f"❌ Erro na API Shopee para '{termo_formatado}': {data['errors']}")
                    continue

                items = data.get("data", {}).get("productOfferV2", {}).get("nodes", []) or []
                print(f"🔎 Pesquisa por '{termo_formatado}' devolveu {len(items)} produtos da API.")

                count_por_termo = 0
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
                            "categoria": termo.lower().strip()
                        })
                        count_por_termo += 1
                        if count_por_termo >= 2:
                            break
        except Exception as e:
            print(f"❌ Erro de conexao na busca de '{termo_formatado}': {e}")

    return ofertas_encontradas