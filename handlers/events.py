from utils.storage import TicketConfigStorage, ActiveTicketsStorage
from views.ticket_views import CreateTicketButton, CloseTicketView
from utils.ticket_manager import TicketManager

# ═══════════════════════════════════════════════════════════════════════════════
#  Автор проекта: ImCluzzy
#  Обработчики событий бота
# ═══════════════════════════════════════════════════════════════════════════════


class EventHandler:
    
    def __init__(
        self,
        bot,
        config_storage: TicketConfigStorage,
        active_tickets: ActiveTicketsStorage,
        ticket_manager: TicketManager
    ):
        self.bot = bot
        self.config_storage = config_storage
        self.active_tickets = active_tickets
        self.ticket_manager = ticket_manager
    
    def register_events(self):
        @self.bot.event
        async def on_ready():
            print(f'{self.bot.user} has logged in!')
            
            self.bot.ticket_manager = self.ticket_manager
            self.bot.active_tickets = self.active_tickets
            self.bot.config_storage = self.config_storage
            
            self.config_storage.load()
            self.active_tickets.load()
            
            print(f'Loaded ticket config for {len(self.config_storage.all_configs)} guild(s)')
            print(f'Loaded {len(self.active_tickets)} active ticket(s)')
            
            if not hasattr(self.bot, 'ticket_manager') or not hasattr(self.bot, 'active_tickets'):
                print('WARNING: Bot object does not have ticket_manager or active_tickets attributes!')
            else:
                print('✓ Bot object has all required attributes')
            
            self.bot.add_view(CreateTicketButton())
            self.bot.add_view(CloseTicketView())
            
            try:
                synced = await self.bot.tree.sync()
                print(f'Synced {len(synced)} command(s)')
            except Exception as e:
                print(f'Failed to sync commands: {e}')

