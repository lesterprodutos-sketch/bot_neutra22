import time
import random
import re
import requests
from fetcher import buscar_ofertas_shopee
from formatter import formatar_mensagem_telegram
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID, INTERVALO_VERIFICACAO_MINUTOS

# Histórico para evitar enviar o mesmo produto exatamente (por ID)
itens_enviados = set()

def normalizar_titulo(titulo):
    """
    Extrai as primeiras 3 palavras principais do título para identificar 
    se é um produto similar/variante no mesmo ciclo.
    """
    # Remove caracteres especiais e passa para minúsculo
    texto_limpo = re.sub(r'[^a-zA-Z0-9\s]', '', titulo.lower())
    palavras = texto_limpo.split()
    # Pega as 3 primeiras palavras (ex: 'mouse gamer sem', 'placa mae b550')
    return " ".join(palavras[:3]) if len(palavras) >= 3 else texto_limpo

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
    print("🚀 Bot iniciado com sucesso e sistema de variação ativado!")
    
    while True:
        print("\n🔍 Buscando novas ofertas qualificadas...")
        ofertas = buscar_ofertas_shopee()
        
        # 1. EMBARALHA todas as ofertas coletadas para misturar categorias (Mouse, Teclado, Monitor, etc.)
        random.shuffle(ofertas)
        
        enviadas_no_ciclo = 0
        titulos_enviados_no_ciclo = set()
        
        for oferta in ofertas:
            item_id = oferta.get("item_id")
            titulo = oferta.get("title", "")
            
            # Se o produto exato já foi enviado em ciclos anteriores, pula
            if item_id in itens_enviados:
                continue
            
            # 2. FILTRO DE SIMILARIDADE: Evita variações parecidas no mesmo ciclo (ex: Kit 2 fans, Kit 3 fans)
            chave_titulo = normalizar_titulo(titulo)
            if chave_titulo in titulos_enviados_no_ciclo:
                continue
            
            mensagem = formatar_mensagem_telegram(oferta)
            imagem = oferta.get("image")
            
            sucesso = enviar_mensagem_telegram(mensagem, imagem)
            
            if sucesso:
                itens_enviados.add(item_id)
                titulos_enviados_no_ciclo.add(chave_titulo)
                enviadas_no_ciclo += 1
                
                # Intervalo de 5 segundos entre cada postagem para não poluir o grupo de uma vez
                time.sleep(5)
        
        print(f"✅ Ciclo concluído. {enviadas_no_ciclo} oferta(s) variada(s) enviada(s).")
        print(f"⏳ Aguardando {INTERVALO_VERIFICACAO_MINUTOS} minutos até a próxima busca...")
        time.sleep(INTERVALO_VERIFICACAO_MINUTOS * 60)

if __name__ == "__main__":
    rodar_bot()