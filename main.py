import time
import requests
from fetcher import buscar_ofertas_shopee
from formatter import formatar_mensagem_telegram
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, INTERVALO_VERIFICACAO_MINUTOS

# Conjunto para salvar os IDs dos produtos já enviados e evitar duplicações
itens_enviados = set()

def enviar_mensagem_telegram(texto, imagem_url=None):
    """ Envia mensagem com foto ou texto para o canal do Telegram via API HTTP """
    try:
        if imagem_url:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto"
            payload = {
                "chat_id": TELEGRAM_CHAT_ID,
                "photo": imagem_url,
                "caption": texto,
                "parse_mode": "HTML"
            }
        else:
            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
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
    print("🚀 Bot iniciado com sucesso!")
    
    while True:
        print("\n🔍 Buscando novas ofertas qualificadas...")
        ofertas = buscar_ofertas_shopee()
        
        enviadas_no_ciclo = 0
        
        for oferta in ofertas:
            item_id = oferta.get("item_id")
            
            # Se o produto já foi enviado anteriormente, ignora
            if item_id in itens_enviados:
                continue
            
            mensagem = formatar_mensagem_telegram(oferta)
            imagem = oferta.get("image")
            
            sucesso = enviar_mensagem_telegram(mensagem, imagem)
            
            if sucesso:
                itens_enviados.add(item_id)
                enviadas_no_ciclo += 1
                time.sleep(3)  # Pausa de 3s entre envios para evitar flood
        
        print(f"✅ Ciclo concluído. {enviadas_no_ciclo} oferta(s) nova(s) enviada(s).")
        print(f"⏳ Aguardando {INTERVALO_VERIFICACAO_MINUTOS} minutos até a próxima busca...")
        time.sleep(INTERVALO_VERIFICACAO_MINUTOS * 60)

if __name__ == "__main__":
    rodar_bot()