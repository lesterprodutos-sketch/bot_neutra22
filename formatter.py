import config

def calcular_desconto(preco_antigo: float, preco_atual: float) -> int:
    if preco_antigo <= preco_atual or preco_antigo == 0:
        return 0
    return int(round(((preco_antigo - preco_atual) / preco_antigo) * 100))

def validar_oferta(item: dict) -> bool:
    titulo = item.get("titulo", "").lower()
    preco = item.get("preco_atual", 0)
    preco_antigo = item.get("preco_antigo", 0)

    if preco <= 0 or preco > config.PRECO_MAXIMO:
        return False

    desconto = calcular_desconto(preco_antigo, preco)
    if desconto < config.DESCONTO_MINIMO:
        return False

    if any(proibido in titulo for proibido in config.TERMOS_PROIBIDOS):
        return False

    if not any(kw in titulo for kw in config.PALAVRAS_CHAVE_TECH):
        return False

    return True

def formatar_mensagem_telegram(item: dict) -> str:
    desconto = calcular_desconto(item["preco_antigo"], item["preco_atual"])
    
    msg = (
        f"🔥 <b>PROMOÇÃO IMPERDÍVEL SHOPEE!</b>\n\n"
        f"📦 <b>{item['titulo']}</b>\n\n"
        f"❌ De: <s>R$ {item['preco_antigo']:.2f}</s>\n"
        f"✅ Por: <b>R$ {item['preco_atual']:.2f}</b> ({desconto}% OFF)\n\n"
        f"🛒 <b>Compre aqui:</b> <a href='{item['url']}'>Acessar Oferta na Shopee</a>\n\n"
        f"⚠️ <i>Estoque e preço sujeitos a alteração.</i>"
    )
    return msg