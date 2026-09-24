import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Credenciais da API e Telegram
SHOPEE_APP_KEY = os.getenv("SHOPEE_APP_KEY")
SHOPEE_APP_SECRET = os.getenv("SHOPEE_APP_SECRET")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Intervalo ajustado para 5 minutos
INTERVALO_VERIFICACAO_MINUTOS = 5

# Exige no mínimo 15% de desconto real na Shopee
DESCONTO_MINIMO_PERCENTUAL = int(os.getenv("DESCONTO_MINIMO_PERCENTUAL", 15))

# TABELA DE LIMITES MÁXIMOS REALISTAS POR TERMO (Teto em R$)
# Se o produto custar acima disso, é ignorado para não enviar absurdo no canal.
LIMITES_PRECO = {
    # Periféricos - Mouses
    "mouse gamer de entrada": 80.0,
    "mouse ultraleve": 180.0,
    "mouse attack shark": 170.0,
    "mouse gamer wireless": 220.0,
    
    # Periféricos - Teclados
    "teclado 60 percent": 150.0,
    "teclado mecanico hotswap": 190.0,
    "teclado magnetico": 320.0,
    
    # Armazenamento (Preços travados por capacidade real)
    "ssd sata 240gb": 120.0,
    "ssd sata 480gb": 180.0,
    "ssd nvme 512gb": 220.0,
    "ssd nvme 1tb": 380.0,
    
    # Refrigeração (Water Coolers e Air Coolers Custo-Benefício)
    "air cooler 120mm": 110.0,
    "air cooler dual tower": 190.0,
    "water cooler 240mm": 270.0,
    "water cooler 360mm": 380.0,
    "kit ventoinhas argb": 130.0,
    
    # Processadores e Placas Mãe
    "ryzen 5 4500": 480.0,
    "ryzen 5 5500": 580.0,
    "ryzen 5 5600": 700.0,
    "ryzen 7 5700g": 1100.0,
    "placa mae a520": 420.0,
    "placa mae b550": 680.0,
    
    # Setup / Acessórios
    "gabinete aquario": 280.0,
    "suporte articulado monitor": 140.0,
    "organizador de cabos": 35.0,
    "deskmat mousepad": 70.0,
}

# Teto padrão para pesquisas genéricas não mapeadas na tabela acima
PRECO_MAXIMO_PADRAO = 400.0