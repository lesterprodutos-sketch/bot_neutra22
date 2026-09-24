import time
from fetcher import buscar_ofertas_shopee
from formatter import formatar_mensagem_telegram
from telegram import enviar_mensagem_telegram
from config import INTERVALO_VERIFICACAO_MINUTOS

# Conjunto para salvar os IDs dos produtos que já foram enviados
itens_enviados = set()

def rodar_bot():
    print("🚀 Bot iniciado!")
    
    while True:
        print("\n🔍 Buscando novas ofertas qualificadas...")
        ofertas = buscar_ofertas_shopee()
        
        enviadas_no_ciclo = 0
        
        for oferta in ofertas:
            item_id = oferta.get("item_id")
            
            # Se o produto já foi postado antes, pula ele
            if item_id in itens_enviados:
                continue
            
            mensagem = formatar_mensagem_telegram(oferta)
            imagem = oferta.get("image")
            
            sucesso = enviar_mensagem_telegram(mensagem, imagem)
            
            if sucesso:
                itens_enviados.add(item_id)
                enviadas_no_ciclo += 1
                time.sleep(3)  # Pausa de 3 segundos entre envios
        
        print(f"✅ Ciclo concluído. {enviadas_no_ciclo} oferta(s) enviada(s).")
        print(f"⏳ Aguardando {INTERVALO_VERIFICACAO_MINUTOS} minutos até a próxima busca...")
        time.sleep(INTERVALO_VERIFICACAO_MINUTOS * 60)

if __name__ == "__main__":
    rodar_bot()