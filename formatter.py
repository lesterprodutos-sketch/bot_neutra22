import requests
from config import TELEGRAM_TOKEN, TELEGRAM_CHAT_ID

def enviar_mensagem_telegram(oferta):
    """ Formata a mensagem e envia diretamente para o Telegram """
    preco_antigo = f"~R$ {oferta['old_price']:.2f}~" if oferta.get('old_price') and oferta['old_price'] > oferta['price'] else ""
    
    texto = (
        f"🔥 **{oferta['title']}**\n\n"
        f"💰 De: {preco_antigo}\n"
        f"🏷️ **Por: R$ {oferta['price']:.2f}**\n\n"
        f"🔗 [GARANTIR OFERTA AQUI]({oferta['link']})"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "caption": texto,
        "parse_mode": "Markdown",
        "photo": oferta.get('image', '')
    }

    try:
        # Tenta enviar com foto
        response = requests.post(url, data=payload, timeout=10)
        if response.status_code == 200:
            return True
        else:
            # Se falhar a foto, envia apenas o texto
            url_txt = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
            payload_txt = {
                "chat_id": TELEGRAM_CHAT_ID,
                "text": texto,
                "parse_mode": "Markdown"
            }
            res_txt = requests.post(url_txt, data=payload_txt, timeout=10)
            return res_txt.status_code == 200
    except Exception as e:
        print(f"❌ Erro ao enviar mensagem para o Telegram: {e}")
        return False