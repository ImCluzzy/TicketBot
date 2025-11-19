import os
from dotenv import load_dotenv

# ═══════════════════════════════════════════════════════════════════════════════
#  Автор проекта: ImCluzzy
#  Модуль конфигурации бота
# ═══════════════════════════════════════════════════════════════════════════════

load_dotenv()

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
SUPPORT_ROLE_ID = os.getenv('SUPPORT_ROLE_ID')

TICKET_CONFIG_FILE = 'ticket_config.json'
ACTIVE_TICKETS_FILE = 'active_tickets.json'

INTENTS_CONFIG = {
    'message_content': True,
    'guilds': True,
    'members': True
}

