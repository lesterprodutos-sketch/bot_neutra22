import time
from config import INTERVALO_VERIFICACAO_MINUTOS
from fetcher import buscar_ofertas_shopee
from database import ja_foi_enviado, registrar_envio
from formatter import enviar_mensagem_telegram

def iniciar_bot():
    print("🚀 Bot da Shopee iniciado com filtros de preço calibrados!")
    print(f"⏱️ Intervalo configurado: {INTERVALO_VERIFICACAO_MINUTOS} minutos.")

    while True:
        try:
            print("\n🔍 Buscando novas ofertas qualificadas...")
            ofertas = buscar_ofertas_shopee()
            
            enviadas = 0
            for oferta in ofertas:
                if not ja_foi_enviado(oferta['item_id']):
                    sucesso = enviar_mensagem_telegram(oferta)
                    if sucesso:
                        registrar_envio(oferta['item_id'])
                        enviadas += 1
                        time.sleep(3)  # Intervalo de 3 segundos entre mensagens no Telegram
            
            print(f"✅ Ciclo concluído. {enviadas} oferta(s) enviada(s).")
            
        except Exception as e:
            print(f"❌ Erro durante o ciclo de busca: {e}")

        # Aguarda 5 minutos (300 segundos) para o próximo ciclo
        tempo_espera = INTERVALO_VERIFICACAO_MINUTOS * 60
        print(f"⏳ Aguardando {INTERVALO_VERIFICACAO_MINUTOS} minutos até a próxima busca...")
        time.sleep(tempo_espera)

if __name__ == "__main__":
    iniciar_bot()