import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

SHOPEE_APP_KEY = os.getenv("SHOPEE_APP_KEY")
SHOPEE_APP_SECRET = os.getenv("SHOPEE_APP_SECRET")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Intervalo ajustado para 2 minutos
INTERVALO_VERIFICACAO_MINUTOS = 2

# Exige no mínimo 10% de desconto real
DESCONTO_MINIMO_PERCENTUAL = int(os.getenv("DESCONTO_MINIMO_PERCENTUAL", 10))

# Lista expandida com mais de 40 termos e tetos calibrados
LIMITES_PRECO = {
    # Mouses & Mousepads
    "mouse gamer": 120.0,
    "mouse ultraleve": 220.0,
    "mouse attack shark": 200.0,
    "mouse sem fio gamer": 250.0,
    "mouse ajazz": 220.0,
    "mouse vxe": 230.0,
    "deskmat": 80.0,
    "mousepad gamer grande": 60.0,
    
    # Teclados & Keycaps
    "teclado 60 percent": 180.0,
    "teclado mecanico": 220.0,
    "teclado magnetico": 380.0,
    "teclado machenike": 250.0,
    "teclado aula f75": 320.0,
    "keycaps pbt": 90.0,
    
    # Áudio & Microfones
    "headset gamer": 220.0,
    "headset fifine": 250.0,
    "fone in ear gamer": 90.0,
    "microfone usb condensador": 180.0,
    "microfone fifine": 240.0,
    "braço articulado microfone": 110.0,
    
    # Armazenamento
    "ssd sata 480gb": 220.0,
    "ssd nvme 512gb": 260.0,
    "ssd nvme 1tb": 450.0,
    "pendrive 128gb": 60.0,
    
    # Refrigeração & Airflow
    "air cooler": 140.0,
    "water cooler 240mm": 320.0,
    "water cooler 360mm": 450.0,
    "kit ventoinhas argb": 160.0,
    "pasta termica": 50.0,
    
    # Hardware & Componentes
    "ryzen 5 5500": 650.0,
    "ryzen 5 5600": 780.0,
    "placa mae b550": 750.0,
    "placa mae a520": 480.0,
    "memoria ram ddr4 8gb": 130.0,
    "memoria ram ddr4 16gb": 240.0,
    
    # Setup & Iluminação
    "gabinete aquario": 320.0,
    "suporte monitor articulado": 160.0,
    "fita led rgb": 450.0,
    "barbeador vintage": 40.0,
    "lampbar monitor": 140.0,
    "suporte gpu argb": 70.0,
    "organizador de cabos": 35.0,
    "hub usb 3.0": 50.0,
    "webcam 1080p": 120.0
}

PRECO_MAXIMO_PADRAO = 1000.0