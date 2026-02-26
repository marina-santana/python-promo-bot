import os
from dotenv import load_dotenv
import asyncio
import aiohttp
import time
import hashlib
from telegram import Bot
from telegram.error import TelegramError
from aiohttp import ClientTimeout, TCPConnector
import tempfile

load_dotenv()

# Configurações do Telegram
TOKEN = os.getenv('TELEGRAM_TOKEN')  # Obtém o TOKEN do arquivo .env
GROUP_ID = os.getenv('TELEGRAM_GROUP_ID')  # Obtém o GROUP_ID do arquivo .env

# Configurações da API Shopee
SHOPEE_APP_ID = os.getenv('SHOPEE_APP_ID')
SHOPEE_SECRET = os.getenv('SHOPEE_SECRET')
SHOPEE_API_URL = os.getenv('SHOPEE_API_URL')
SHOPEE_PRODUCT_LIMIT = int(os.getenv('SHOPEE_PRODUCT_LIMIT'))

# Arquivo de log - usar diretório temporário para evitar problemas de permissão
LOG_FILE = os.path.join(tempfile.gettempdir(), 'api-shopee-execution_log.txt')

# Função para escrever no arquivo de log
def write_log(message):
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    log_message = f"[{timestamp}] {message}\n"
    
    # Tentar escrever no arquivo de log
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_message)
    except (PermissionError, IOError) as e:
        # Se não conseguir escrever, apenas fazer print
        print(f"Aviso: Não foi possível escrever no log: {e}")
    
    print(log_message.strip())

# Limite de tarefas simultâneas
semaphore = asyncio.Semaphore(5)  # Limita a 5 requisições simultâneas

# Função para gerar assinatura SHA256
def generate_signature(app_id, timestamp, payload, secret):
    """
    Gera assinatura SHA256 para autenticação na API do Shopee
    """
    factor = f'{app_id}{timestamp}{payload}{secret}'
    signature = hashlib.sha256(factor.encode()).hexdigest()
    return signature

# Função para buscar dados da API GraphQL do Shopee
async def fetch_products_from_api():
    """
    Busca dados de produtos da API GraphQL do Shopee
    """
    query = """
    query getProduct($limit: Int) {
        productOfferV2(limit: $limit){
            nodes {
                productName
                itemId
                commissionRate
                commission
                price
                sales
                imageUrl
                shopName
                productLink
                offerLink
                periodStartTime
                periodEndTime
                priceMin
                priceMax
                productCatIds
                ratingStar
                priceDiscountRate
                shopId
                shopType
                sellerCommissionRate
                shopeeCommissionRate
            }
            pageInfo{
                page
                limit
                hasNextPage
                scrollId
            }
        }
    }
    """
    
    variables = {
        "limit": SHOPEE_PRODUCT_LIMIT
    }
    
    payload = {
        "query": query,
        "variables": variables
    }
    
    # Preparar corpo da requisição em JSON
    import json
    body = json.dumps(payload)
    
    # Gerar timestamp e assinatura
    timestamp = str(int(time.time()))
    signature = generate_signature(SHOPEE_APP_ID, timestamp, body, SHOPEE_SECRET)
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"SHA256 Credential={SHOPEE_APP_ID}, Timestamp={timestamp}, Signature={signature}"
    }
    
    try:
        timeout = ClientTimeout(total=30)
        connector = TCPConnector(limit=5)
        async with aiohttp.ClientSession(connector=connector, timeout=timeout) as session:
            async with session.post(SHOPEE_API_URL, data=body, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    if "data" in data and "productOfferV2" in data["data"]:
                        products = data["data"]["productOfferV2"]["nodes"]
                        write_log(f"✓ {len(products)} produtos obtidos da API do Shopee")
                        return products
                    elif "errors" in data:
                        write_log(f"✗ Erro na query GraphQL: {data['errors']}")
                        return []
                else:
                    write_log(f"✗ Erro ao conectar à API: Status {response.status}")
                    text = await response.text()
                    write_log(f"Resposta: {text}")
                    return []
    except asyncio.TimeoutError:
        write_log("✗ Timeout ao conectar à API do Shopee")
        return []
    except Exception as e:
        write_log(f"✗ Erro ao buscar produtos: {e}")
        return []

# Função assíncrona para enviar mensagem para o Telegram
async def send_telegram_message(bot, product):
    if not product:
        write_log("Produto não encontrado.")
        return
    
    try:
        if not product.get('imageUrl'):
            raise ValueError("A URL da imagem não está disponível.")
        
        # Formatar preço em BRL
        price = float(product.get('price', 0))
        price_formatted = f"R$ {price:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        
        # Extrair informações adicionais
        discount = int(product.get('priceDiscountRate', 0))
        rating = float(product.get('ratingStar', 0))
        sales = int(product.get('sales', 0))
        shop_name = product.get('shopName', 'Loja')
        product_name = product.get('productName', 'Produto')
        offer_link = product.get('offerLink', '')
        
        # Montar avaliação em stars
        stars = "⭐" * int(rating) if rating > 0 else "⭐⭐⭐⭐⭐"
        
        # Montar a mensagem atrativa
        message = f"🔥 *{product_name}* 🔥\n\n"
        message += f"🏪 {shop_name}\n"
        message += f"{stars} {rating}/5 ({sales:,} vendas)\n\n"
        
        if discount > 0:
            message += f"💰 *{discount}% OFF* 💰\n"
        
        message += f"*Preço: {price_formatted}* 💵\n\n"
        message += f"🛒 [Comprar Agora]({offer_link})\n\n"
        message += f"_Promoção sujeita a alteração. Consulte o site._"

        # Enviar foto para o Telegram com a descrição e link
        await bot.send_photo(
            chat_id=GROUP_ID, 
            photo=product['imageUrl'], 
            caption=message, 
            parse_mode='Markdown'
        )
        write_log(f"✓ Produto enviado: {product_name}")
    except TelegramError as e:
        write_log(f"✗ Erro ao enviar mensagem para o Telegram: {e}")
    except ValueError as e:
        write_log(f"✗ Erro: {e}")
    except Exception as e:
        write_log(f"✗ Erro desconhecido: {e}")

# Função principal que irá obter os dados e enviar para o Telegram
async def main(products_data):
    # Instanciar o bot do Telegram
    bot = Bot(token=TOKEN)

    # Processar as URLs em lotes de 2
    batch_size = 2
    for i in range(0, len(products_data), batch_size):
        batch = products_data[i:i+batch_size]
        tasks = [handle_product(product, bot) for product in batch]
        await asyncio.gather(*tasks)

# Função que lida com a obtenção de dados e envio para o Telegram
async def handle_product(product, bot):
    async with semaphore:  # Limita a 5 requisições simultâneas
        try:
            # Obter os dados do produto
            write_log(f"Processando produto: {product['productName']}")
            
            # Validar dados essenciais
            if not product.get('productName') or not product.get('imageUrl'):
                write_log(f"✗ Produto sem nome ou imagem: {product.get('productName', 'N/A')}")
                return
            
            # Enviar mensagem para o Telegram
            await send_telegram_message(bot, product)
        except Exception as e:
            write_log(f"✗ Erro ao processar produto: {e}")

# Rodar o programa assíncrono
if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    
    write_log("="*50)
    write_log("INICIANDO EXECUÇÃO")
    write_log("="*50)
    
    # Validar credenciais
    if not SHOPEE_APP_ID or not SHOPEE_SECRET:
        write_log("✗ Erro: SHOPEE_APP_ID e SHOPEE_SECRET não estão configurados no .env")
    else:
        try:
            # Buscar produtos da API GraphQL
            write_log("Buscando produtos da API do Shopee...")
            products_data = loop.run_until_complete(fetch_products_from_api())
            
            if products_data:
                loop.run_until_complete(main(products_data))
                write_log("Execução concluída com sucesso.")
            else:
                write_log("Nenhum produto foi recuperado da API.")
        except Exception as e:
            write_log(f"Erro durante execução: {e}")
