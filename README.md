# Shopee Telegram Promo Bot 🚀

Um bot automatizado que busca promoções em em tempo real da API Shopee e as envia para um grupo do Telegram.

## 📋 Funcionalidades

- ✅ Busca de produtos em promoção da API GraphQL do Shopee
- ✅ Envio automático de mensagens formatadas no Telegram
- ✅ Suporte a múltiplos produtos com processamento em lotes
- ✅ Limite de requisições simultâneas para melhor performance
- ✅ Logging detalhado de execução
- ✅ Tratamento robusto de erros
- ✅ Formatação de preços em Real (BRL)
- ✅ Exibição de avaliações com emojis de estrela

## 🛠️ Requisitos

- Python 3.6+
- pip (gerenciador de pacotes Python)

## 📦 Dependências

```
python-dotenv
aiohttp
python-telegram-bot
```

## 🚀 Instalação

### 1. Clone ou faça download do projeto

```bash
cd python-promo-bot
```

### 2. Crie um ambiente virtual (recomendado)

```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

## ⚙️ Configuração

### 1. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto com as seguintes variáveis:

```env
TELEGRAM_TOKEN=seu_token_aqui
TELEGRAM_GROUP_ID=seu_group_id_aqui

SHOPEE_APP_ID=seu_app_id_aqui
SHOPEE_SECRET=sua_secret_aqui
SHOPEE_API_URL=sua_url_da_api_aqui
SHOPEE_PRODUCT_LIMIT=5
```

**Como obter as credenciais:**

- **TELEGRAM_TOKEN**: Crie um bot no [@BotFather](https://t.me/botfather) no Telegram
- **TELEGRAM_GROUP_ID**: Envie uma mensagem no grupo e acesse `https://api.telegram.org/bot<TOKEN>/getUpdates` para obter o ID
- **SHOPEE_APP_ID** e **SHOPEE_SECRET**: Solicite acesso à API Shopee no [portal de desenvolvedores](https://affiliate.shopee.com.br)
- **SHOPEE_API_URL**: URL do endpoint GraphQL fornecida pelo Shopee
- **SHOPEE_PRODUCT_LIMIT**: Número máximo de produtos a buscar (padrão: 5)

## 🎯 Como usar

### Executar manualmente

```bash
python shopee_telegram_promo_bot.py
```

### Agendar execução automática (Windows)

Use o Agendador de Tarefas do Windows:

1. Abra o Agendador de Tarefas
2. Crie uma nova tarefa
3. Configure para executar `python C:\caminho\para\shopee_telegram_promo_bot.py` periodicamente

### Agendar execução automática (Linux/Mac)

Use `cron` para executar a cada 15 minutos:

```bash
*/15 * * * * /usr/bin/python3 /caminho/para/shopee_telegram_promo_bot.py
```

**Explicação da sintaxe:**
- `*/15` - A cada 15 minutos
- `*` - Toda hora
- `*` - Todo dia do mês
- `*` - Todos os meses
- `*` - Todos os dias da semana

## 📊 Estrutura do Código

### Funções principais

- **`write_log(message)`**: Escreve logs no arquivo e console
- **`generate_signature(app_id, timestamp, payload, secret)`**: Gera assinatura SHA256 para autenticação
- **`fetch_products_from_api()`**: Busca produtos da API GraphQL do Shopee
- **`send_telegram_message(bot, product)`**: Envia mensagem formatada ao Telegram
- **`handle_product(product, bot)`**: Processa um produto individual
- **`main(products_data)`**: Orquestra o processamento em lotes

### Limites e Performance

- **Requisições simultâneas**: Máximo de 5 (configurável via `asyncio.Semaphore`)
- **Tamanho do lote**: 2 produtos por lote (configurável em `batch_size`)
- **Timeout**: 30 segundos por requisição HTTP
- **Conexões TCP**: Limite de 5 conexões simultâneas

## 📝 Logging

Os logs são salvos em: `%TEMP%\api-shopee-execution_log.txt`

Exemplo de log:

```
[2026-02-26 14:30:45] ==================================================
[2026-02-26 14:30:45] INICIANDO EXECUÇÃO
[2026-02-26 14:30:45] ==================================================
[2026-02-26 14:30:45] Buscando produtos da API do Shopee...
[2026-02-26 14:30:47] ✓ 5 produtos obtidos da API do Shopee
[2026-02-26 14:30:47] Processando produto: Produto 1
[2026-02-26 14:30:48] ✓ Produto enviado: Produto 1
```

## 🔒 Segurança

**⚠️ IMPORTANTE:**

- ✅ **NÃO** commit credenciais no repositório
- ✅ Adicione `.env` ao `.gitignore`
- ✅ Use variáveis de ambiente para armazenar dados sensíveis
- ✅ Se uma credencial foi exposta, regenere-a imediatamente
- ✅ Mantenha o arquivo `.env.example` como referência, sem valores reais

### Checklist de segurança

```bash
# Verificar se .env está no .gitignore
cat .gitignore
```

## 🐛 Tratamento de Erros

O bot trata automaticamente:

- ❌ Falha na conexão com a API
- ❌ Timeout de requisições
- ❌ Produtos sem imagem ou nome
- ❌ Erros ao enviar mensagens no Telegram
- ❌ Erros de permissão no arquivo de log

## 📧 Exemplo de Mensagem no Telegram

### Mensagens Enviadas pelo Bot

Abaixo estão exemplos reais das mensagens de promoção enviadas no grupo do Telegram:

<table>
  <tr>
    <td align="center"><img src="images/message-product-01.jpg" alt="Mensagem 1" width="300"/></td>
    <td align="center"><img src="images/message-product-02.jpg" alt="Mensagem 2" width="300"/></td>
  </tr>
  <tr>
    <td align="center"><img src="images/message-product-03.jpg" alt="Mensagem 3" width="300"/></td>
    <td align="center"><img src="images/message-product-04.jpg" alt="Mensagem 4" width="300"/></td>
  </tr>
  <tr>
    <td align="center"><img src="images/message-product-05.jpg" alt="Mensagem 5" width="300"/></td>
    <td align="center"><img src="images/message-product-06.jpg" alt="Mensagem 6" width="300"/></td>
  </tr>
  <tr>
    <td align="center" colspan="2"><img src="images/message-product-07.jpg" alt="Mensagem 7" width="300"/></td>
  </tr>
</table>

### Formato de Mensagem

```
🔥 *Produto Incrível* 🔥

🏪 Loja Premium
⭐⭐⭐⭐⭐ 4.8/5 (1,234 vendas)

💰 *25% OFF* 💰
*Preço: R$ 49,90* 💵

🛒 [Comprar Agora](link)

_Promoção sujeita a alteração. Consulte o site._
```

**A mensagem inclui:**
- 🔥 Nome do produto em destaque
- 🏪 Nome da loja
- ⭐ Avaliação em estrelas e número de vendas
- 💰 Percentual de desconto (se houver)
- 💵 Preço formatado em Real (BRL)
- 🛒 Link direto para comprar
- ℹ️ Aviso legal sobre alterações

## 🤝 Contribuições

Se encontrar bugs ou tiver sugestões, sinta-se livre para abrir uma issue ou pull request.

## 📄 Licença

Este projeto está disponível sob licença MIT.

## 📞 Suporte

Para dúvidas ou problemas, verifique:

1. O arquivo `.env` está corretamente configurado?
2. As credenciais do Telegram e Shopee estão válidas?
3. O grupo do Telegram existe e o bot é membro?
4. Verifique o arquivo de log para mensagens de erro detalhadas

---

**Última atualização:** Fevereiro de 2026
