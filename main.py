import time
import random
import re
import json
import os
import requests
from fetcher import buscar_ofertas_shopee
from formatter import formatar_mensagem_telegram
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, INTERVALO_VERIFICACAO_MINUTOS

ARQUIVO_HISTORICO = "historico_enviados.json"

# Palavras que eliminam produtos fora do foco de PC Gamer / Tecnologia
PALAVRAS_PROIBIDAS = [
    "cabelo", "barba", "bebedouro", "ar condicionado", "ar-condicionado", 
    "barbeador", "aparador", "cortador", "ventilador de mesa", "umidificador"
]

def carregar_historico():
    """ Carrega os IDs já enviados do arquivo JSON para não perder memória no restart """
    if os.path.exists(ARQUIVO_HISTORICO):
        try:
            with open(ARQUIVO_HISTORICO, "r", encoding="utf-8") as f:
                return set(json.load(f))
        except Exception:
            return set()
    return set()

def salvar_historico(historico):
    """ Salva o histórico de IDs no arquivo JSON """
    try:
        # Mantém apenas os últimos 1000 IDs para o arquivo não crescer infinitamente
        lista_ids = list(historico)[-1000:]
        with open(ARQUIVO_HISTORICO, "w", encoding="utf-8") as f:
            json.dump(lista_ids, f)
    except Exception as e:
        print(f"Erro ao salvar histórico: {e}")

def eh_produto_relevante(titulo):
    """ Verifica se o título contém alguma palavra proibida """
    titulo_lower = titulo.lower()
    for palavra in PALAVRAS_PROIBIDAS:
        if palavra in titulo_lower:
            return False
    return True

def extrair_palavras_chave(titulo):
    """ Extrai as palavras principais do título para evitar modelos parecidos """
    texto_limpo = re.sub(r'[^a-zA-Z0-9\s]', ' ', titulo.lower())
    palavras = [p for p in texto_limpo.split() if len(p) > 2]
    return set(palavras)

def sao_similares(set1, set2, threshold=0.5):
    """ Calcula a similaridade entre dois títulos (Jaccard Index) """
    if not set1 or not set2:
        return False
    intersecao = set1.intersection(set2)
    uniao = set1.union(set2)
    return (len(intersecao) / len(uniao)) >= threshold

def enviar_mensagem_telegram(texto, imagem_url=None):
    """ Envia mensagem com foto ou texto para o canal do Telegram via API HTTP """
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
        print(f"❌ Erro ao enviar mensagem para o Telegram: {e}")
        return False

def rodar_bot():
    print("🚀 Bot iniciado com filtro avançado e histórico persistente!")
    itens_enviados = carregar_historico()

    while True:
        print("\n🔍 Buscando novas ofertas qualificadas...")
        ofertas = buscar_ofertas_shopee()
        
        # Embaralha para alternar entre diferentes categorias
        random.shuffle(ofertas)
        
        enviadas_no_ciclo = 0
        palavras_enviadas_no_ciclo = []
        MAX_ENVIOS_POR_CICLO = 4  # Envia no máximo 4 ofertas por ciclo para manter o canal limpo

        for oferta in ofertas:
            if enviadas_no_ciclo >= MAX_ENVIOS_POR_CICLO:
                break

            item_id = oferta.get("item_id")
            titulo = oferta.get("title", "")
            
            # 1. Ignora produtos já enviados no passado
            if item_id in itens_enviados:
                continue
            
            # 2. Ignora produtos fora do escopo (Blacklist)
            if not eh_produto_relevante(titulo):
                continue

            # 3. Ignora produtos com títulos muito parecidos no mesmo ciclo
            palavras_atuais = extrair_palavras_chave(titulo)
            produto_repetido = False
            for palavras_anteriores in palavras_enviadas_no_ciclo:
                if sao_similares(palavras_atuais, palavras_anteriores, threshold=0.45):
                    produto_repetido = True
                    break

            if produto_repetido:
                continue

            mensagem = formatar_mensagem_telegram(oferta)
            imagem = oferta.get("image")
            
            sucesso = enviar_mensagem_telegram(mensagem, imagem)
            
            if sucesso:
                itens_enviados.add(item_id)
                salvar_historico(itens_enviados)
                palavras_enviadas_no_ciclo.append(palavras_atuais)
                enviadas_no_ciclo += 1
                
                # Aguarda 8 segundos entre cada envio
                time.sleep(8)
        
        print(f"✅ Ciclo concluído. {enviadas_no_ciclo} oferta(s) selecionada(s) e enviada(s).")
        print(f"⏳ Aguardando {INTERVALO_VERIFICACAO_MINUTOS} minutos até a próxima busca...")
        time.sleep(INTERVALO_VERIFICACAO_MINUTOS * 60)

if __name__ == "__main__":
    rodar_bot()