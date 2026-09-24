def formatar_mensagem_telegram(oferta):
    titulo = oferta.get("title", "Produto sem título")
    preco = oferta.get("price", 0.0)
    preco_antigo = oferta.get("old_price", 0.0)
    link = oferta.get("link", "")

    texto = f"🔥 <b>{titulo}</b>\n\n"
    
    # Exibe o "De:" APENAS se o preço antigo for estritamente maior que o preço promocional
    if preco_antigo > preco:
        texto += f"🏷️ <s>De: R$ {preco_antigo:.2f}</s>\n"
    
    texto += f"💥 <b>Por: R$ {preco:.2f}</b>\n\n"
    texto += f"🛒 <a href='{link}'>GARANTIR OFERTA AQUI</a>"

    return texto