import discord
from discord import app_commands
from utils.storage import TicketConfigStorage
from utils.ticket_manager import TicketManager
from utils.storage import ActiveTicketsStorage
from views.promotion import create_promotion_embed
from views.ticket_views import CreateTicketButton

# ═══════════════════════════════════════════════════════════════════════════════
#  Автор проекта: ImCluzzy
#  Обработчики команд бота
# ═══════════════════════════════════════════════════════════════════════════════


class CommandHandler:
    
    def __init__(
        self,
        bot: discord.Client,
        config_storage: TicketConfigStorage,
        ticket_manager: TicketManager,
        active_tickets: ActiveTicketsStorage
    ):
        self.bot = bot
        self.config_storage = config_storage
        self.ticket_manager = ticket_manager
        self.active_tickets = active_tickets
    
    def register_commands(self):
        @self.bot.tree.command(name='setup_tickets', description='Setup ticket categories (Admin only)')
        @app_commands.describe(
            active_category='Category for active tickets',
            closed_category='Category for closed tickets'
        )
        async def setup_tickets(
            interaction: discord.Interaction,
            active_category: discord.CategoryChannel,
            closed_category: discord.CategoryChannel
        ):
            if not interaction.user.guild_permissions.administrator:
                await interaction.response.send_message(
                    '❌ You need administrator permissions to use this command.',
                    ephemeral=True
                )
                return
            
            guild_id = interaction.guild.id
            existing_counter = self.config_storage.get_counter(guild_id)
            
            self.config_storage.set(guild_id, {
                'active_category_id': active_category.id,
                'closed_category_id': closed_category.id,
                'ticket_counter': existing_counter
            })
            
            await interaction.response.send_message(
                f'✅ Ticket categories configured!\n'
                f'Active tickets: {active_category.mention}\n'
                f'Closed tickets: {closed_category.mention}',
                ephemeral=True
            )
        
        @self.bot.tree.command(
            name='promotion',
            description='Create a promotion message with ticket button'
        )
        @app_commands.describe(channel='The channel to send the promotion message to (optional)')
        async def promotion(interaction: discord.Interaction, channel: discord.TextChannel = None):
            target_channel = channel or interaction.channel
            
            if not target_channel.permissions_for(interaction.user).send_messages:
                await interaction.response.send_message(
                    '❌ You don\'t have permission to send messages in this channel.',
                    ephemeral=True
                )
                return
            
            view = CreateTicketButton(
                ticket_manager=self.ticket_manager,
                active_tickets=self.active_tickets
            )
            
            embed = create_promotion_embed()
            
            await target_channel.send(embed=embed, view=view)
            
            await interaction.response.send_message(
                f'✅ Promotion message has been sent to {target_channel.mention}!',
                ephemeral=True
            )

