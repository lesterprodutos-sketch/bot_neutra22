import time
import random
import json
import os
import requests
from fetcher import buscar_ofertas_shopee
from formatter import formatar_mensagem_telegram
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, INTERVALO_VERIFICACAO_MINUTOS

ARQUIVO_HISTORICO = "historico_enviados.json"

PALAVRAS_PROIBIDAS = [
    "cabelo", "barba", "bebedouro", "ar condicionado", "ar-condicionado", 
    "barbeador", "aparador", "cortador", "ventilador de mesa", "umidificador",
    "barbear", "pente", "escova", "massagista", "depilador"
]

def carregar_historico():
    if os.path.exists(ARQUIVO_HISTORICO):
        try:
            with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as f:
                return set(json.load(f))
        except Exception:
            return set()
    return set()

def salvar_historico(historico):
    try:
        lista_ids = list(historico)[-1000:]
        with open(ARQUIVO_HISTORICO, "w", encoding="utf-8") as f:
            json.dump(lista_ids, f)
    except Exception as e:
        print(f"Erro ao salvar histórico: {e}")

def eh_produto_relevante(titulo):
    titulo_lower = titulo.lower()
    for palavra in PALAVRAS_PROIBIDAS:
        if palavra in titulo_lower:
            return False
    return True

def enviar_mensagem_telegram(texto, imagem_url=None):
    try:
        if imagem_url:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
            payload = {
                "chat_id": TELEGRAM_CHAT_ID,
                "photo": imagem_url,
                "caption": texto,
                "parse_mode": "HTML"
            }
        else:
            url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            payload = {
                "chat_id": TELEGRAM_CHAT_ID,
                "text": texto,
                "parse_mode": "HTML",
                "disable_web_page_preview": False
            }

        res = requests.post(url, json=payload, timeout=10)
        return res.status_code == 200
    except Exception as e:
        print(f"❌ Erro no envio Telegram: {e}")
        return False

def rodar_bot():
    print("🚀 Bot iniciado com modo de diagnóstico detalhado!")
    itens_enviados = carregar_historico()
    print(f"📦 Total de itens no histórico persistente: {len(itens_enviados)}")

    while True:
        print("\n🔍 Buscando novas ofertas na Shopee...")
        ofertas = buscar_ofertas_shopee()
        
        print(f"📊 Total de ofertas brutas encontradas no ciclo: {len(ofertas)}")
        
        random.shuffle(ofertas)
        
        enviadas_no_ciclo = 0
        categorias_enviadas_no_ciclo = set()
        MAX_ENVIOS_POR_CICLO = 5

        for oferta in ofertas:
            if enviadas_no_ciclo >= MAX_ENVIOS_POR_CICLO:
                break

            item_id = oferta.get("item_id")
            titulo = oferta.get("title", "")
            categoria = oferta.get("categoria", "")

            # Trava 1: Histórico
            if item_id in itens_enviados:
                print(f"🚫 Ignorado (Já no histórico): {titulo[:35]}")
                continue
            
            # Trava 2: Blacklist
            if not eh_produto_relevante(titulo):
                print(f"🚫 Ignorado (Blacklist): {titulo[:35]}")
                continue

            # Trava 3: Categoria duplicada no mesmo ciclo
            if categoria in categorias_enviadas_no_ciclo:
                print(f"🚫 Ignorado (Categoria '{categoria}' já enviada neste ciclo): {titulo[:35]}")
                continue

            mensagem = formatar_mensagem_telegram(oferta)
            imagem = oferta.get("image")
            
            sucesso = enviar_mensagem_telegram(mensagem, imagem)
            
            if sucesso:
                print(f"✅ Enviado com sucesso: {titulo[:35]}")
                itens_enviados.add(item_id)
                salvar_historico(itens_enviados)
                
                if categoria:
                    categorias_enviadas_no_ciclo.add(categoria)
                    
                enviadas_no_ciclo += 1
                time.sleep(6)
            else:
                print(f"❌ Falha ao enviar para o Telegram: {titulo[:35]}")
        
        print(f"🏁 Ciclo concluído. {enviadas_no_ciclo} oferta(s) enviada(s).")
        print(f"⏳ Aguardando {INTERVALO_VERIFICACAO_MINUTOS} minutos até a próxima busca...")
        time.sleep(INTERVALO_VERIFICACAO_MINUTOS * 60)

if __name__ == "__main__":
    rodar_bot()