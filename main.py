import discord
from discord.ext import commands

from config import DISCORD_TOKEN, INTENTS_CONFIG
from utils.storage import TicketConfigStorage, ActiveTicketsStorage
from utils.ticket_manager import TicketManager
from handlers.commands import CommandHandler
from handlers.events import EventHandler

# ═══════════════════════════════════════════════════════════════════════════════
#  Автор проекта: ImCluzzy
# ═══════════════════════════════════════════════════════════════════════════════


def create_bot() -> commands.Bot:
    intents = discord.Intents.default()
    for key, value in INTENTS_CONFIG.items():
        setattr(intents, key, value)
    
    bot = commands.Bot(command_prefix='!', intents=intents)
    return bot


def setup_bot(bot: commands.Bot) -> None:
    config_storage = TicketConfigStorage()
    active_tickets_storage = ActiveTicketsStorage()
    ticket_manager = TicketManager(config_storage, active_tickets_storage)
    
    command_handler = CommandHandler(
        bot,
        config_storage,
        ticket_manager,
        active_tickets_storage
    )
    event_handler = EventHandler(
        bot,
        config_storage,
        active_tickets_storage,
        ticket_manager
    )
    
    command_handler.register_commands()
    event_handler.register_events()
    
    bot.ticket_manager = ticket_manager
    bot.active_tickets = active_tickets_storage
    bot.config_storage = config_storage


def main():
    if not DISCORD_TOKEN:
        print('Error: DISCORD_TOKEN not found in environment variables!')
        print('Please create a .env file with DISCORD_TOKEN=your_token_here')
        return
    
    bot = create_bot()
    setup_bot(bot)
    bot.run(DISCORD_TOKEN)


if __name__ == '__main__':
    main()

