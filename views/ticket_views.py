import discord
from typing import Optional
from utils.storage import ActiveTicketsStorage
from utils.ticket_manager import TicketManager

# ═══════════════════════════════════════════════════════════════════════════════
#  Автор проекта: ImCluzzy
#  UI компоненты для работы с тикетами (модальные окна, кнопки, views)
# ═══════════════════════════════════════════════════════════════════════════════


class TicketForm(discord.ui.Modal, title='Create Ticket'):
    
    def __init__(
        self,
        ticket_manager: TicketManager,
        active_tickets: ActiveTicketsStorage
    ):
        super().__init__()
        self.ticket_manager = ticket_manager
        self.active_tickets = active_tickets
    
    language = discord.ui.TextInput(
        label='What language do you speak?',
        placeholder='Enter your language (e.g., English, Russian)',
        required=True,
        max_length=50
    )
    
    username = discord.ui.TextInput(
        label='Your in-game username',
        placeholder='Enter your Minecraft username',
        required=True,
        max_length=20
    )
    
    video_link = discord.ui.TextInput(
        label='Link to your video',
        placeholder='Paste the link to your SHORTS/TikTok video',
        required=True,
        max_length=200
    )
    
    views = discord.ui.TextInput(
        label='How many views has it gathered?',
        placeholder='Enter the number of views',
        required=True,
        max_length=10
    )
    
    prize = discord.ui.TextInput(
        label='Which prize are you choosing? (gold or rank)',
        placeholder='e.g., VIP, VIP+, MVP, MVP+, or gold amount',
        required=True,
        max_length=50
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        guild = interaction.guild
        if not guild:
            await interaction.response.send_message(
                '❌ This command can only be used in a server.',
                ephemeral=True
            )
            return
        
        config = self.ticket_manager.config_storage.get(guild.id)
        if not config:
            await interaction.response.send_message(
                '❌ Ticket categories are not configured. Please use `/setup_tickets` command first.',
                ephemeral=True
            )
            return
        
        active_category = guild.get_channel(config['active_category_id'])
        if not active_category:
            await interaction.response.send_message(
                '❌ Active tickets category not found. Please reconfigure with `/setup_tickets`.',
                ephemeral=True
            )
            return
        
        ticket_number = self.ticket_manager.get_next_ticket_number(guild.id)
        
        ticket_channel_coro = self.ticket_manager.create_ticket_channel(
            guild,
            interaction.user,
            ticket_number
        )
        ticket_channel = await ticket_channel_coro
        
        if not ticket_channel:
            await interaction.response.send_message(
                '❌ Failed to create ticket channel.',
                ephemeral=True
            )
            return
        
        embed = discord.Embed(
            title='🎫 New Ticket Created',
            color=discord.Color.green(),
            timestamp=discord.utils.utcnow()
        )
        
        embed.add_field(name='Language', value=self.language.value, inline=False)
        embed.add_field(name='In-game Username', value=self.username.value, inline=False)
        embed.add_field(name='Video Link', value=self.video_link.value, inline=False)
        embed.add_field(name='Views', value=self.views.value, inline=False)
        embed.add_field(name='Prize Choice', value=self.prize.value, inline=False)
        embed.set_footer(
            text=f'Submitted by {interaction.user.display_name}',
            icon_url=interaction.user.avatar.url if interaction.user.avatar else None
        )
        
        close_view = CloseTicketView(
            ticket_owner_id=interaction.user.id,
            ticket_manager=self.ticket_manager,
            active_tickets=self.active_tickets
        )
        
        support_role_mention = self.ticket_manager.get_support_role_mention(guild)
        
        self.active_tickets.add(ticket_channel.id, interaction.user.id)
        
        welcome_message = f'{interaction.user.mention}, your ticket has been created!'
        if support_role_mention:
            welcome_message += f'\n\nPlease wait, our {support_role_mention} will respond to you soon.'
        
        await ticket_channel.send(
            welcome_message,
            embed=embed,
            view=close_view
        )
        
        await interaction.response.send_message(
            f'✅ Your ticket has been created! Check {ticket_channel.mention}',
            ephemeral=True
        )


class CloseTicketView(discord.ui.View):
    
    def __init__(
        self,
        ticket_owner_id: Optional[int] = None,
        ticket_manager: Optional[TicketManager] = None,
        active_tickets: Optional[ActiveTicketsStorage] = None
    ):
        super().__init__(timeout=None)
        self.ticket_owner_id = ticket_owner_id
        self.ticket_manager = ticket_manager
        self.active_tickets = active_tickets
    
    @discord.ui.button(
        label='Close Ticket',
        style=discord.ButtonStyle.danger,
        emoji='🔒',
        custom_id='close_ticket_button'
    )
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        ticket_manager = self.ticket_manager
        active_tickets = self.active_tickets
        
        if not ticket_manager or not active_tickets:
            bot = interaction.client
            if hasattr(bot, 'ticket_manager') and hasattr(bot, 'active_tickets'):
                ticket_manager = bot.ticket_manager
                active_tickets = bot.active_tickets
                self.ticket_manager = ticket_manager
                self.active_tickets = active_tickets
        
        if not ticket_manager or not active_tickets:
            await interaction.response.send_message(
                '❌ Ticket system not initialized.',
                ephemeral=True
            )
            return
        
        channel_id = interaction.channel.id
        ticket_owner_id = self.ticket_owner_id
        
        if not ticket_owner_id and active_tickets:
            ticket_owner_id = active_tickets.get_owner(channel_id)
        
        if not ticket_owner_id:
            await interaction.response.send_message(
                '❌ Could not find ticket owner information.',
                ephemeral=True
            )
            return
        
        is_admin = interaction.user.guild_permissions.administrator
        is_owner = interaction.user.id == ticket_owner_id
        
        if not (is_admin or is_owner):
            await interaction.response.send_message(
                '❌ Only ticket owner or administrators can close this ticket.',
                ephemeral=True
            )
            return
        
        guild = interaction.guild
        channel = interaction.channel
        
        if not guild or not isinstance(channel, discord.TextChannel):
            await interaction.response.send_message(
                '❌ This command can only be used in a ticket channel.',
                ephemeral=True
            )
            return
        
        config = ticket_manager.config_storage.get(guild.id)
        if not config:
            await interaction.response.send_message(
                '❌ Ticket categories are not configured. Cannot close ticket.',
                ephemeral=True
            )
            return
        
        closed_category = guild.get_channel(config['closed_category_id'])
        if not closed_category:
            await interaction.response.send_message(
                '❌ Closed tickets category not found. Cannot close ticket.',
                ephemeral=True
            )
            return
        
        await interaction.response.defer(ephemeral=True)
        
        try:
            success = await ticket_manager.close_ticket(channel, guild, ticket_owner_id)
            
            if success:
                embed = discord.Embed(
                    title='🔒 Ticket Closed',
                    description=f'This ticket has been closed by {interaction.user.mention}',
                    color=discord.Color.red(),
                    timestamp=discord.utils.utcnow()
                )
                
                await channel.send(embed=embed)
                
                button.disabled = True
                try:
                    await interaction.message.edit(view=self)
                except Exception:
                    pass
                
                await interaction.followup.send(
                    '✅ Ticket has been closed successfully!',
                    ephemeral=True
                )
            else:
                await interaction.followup.send(
                    '❌ An error occurred while closing the ticket.',
                    ephemeral=True
                )
        except discord.Forbidden:
            await interaction.followup.send(
                '❌ I don\'t have permission to move this channel.',
                ephemeral=True
            )
        except Exception as e:
            await interaction.followup.send(
                f'❌ An error occurred while closing the ticket: {str(e)}',
                ephemeral=True
            )


class CreateTicketButton(discord.ui.View):
    
    def __init__(
        self,
        ticket_manager: Optional[TicketManager] = None,
        active_tickets: Optional[ActiveTicketsStorage] = None
    ):
        super().__init__(timeout=None)
        self.ticket_manager = ticket_manager
        self.active_tickets = active_tickets
    
    @discord.ui.button(
        label='Create ticket',
        style=discord.ButtonStyle.primary,
        emoji='🎫',
        custom_id='create_ticket_button'
    )
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        bot = interaction.client
        
        if not hasattr(bot, 'ticket_manager') or not hasattr(bot, 'active_tickets'):
            await interaction.response.send_message(
                '❌ Ticket system not initialized. Please restart the bot.',
                ephemeral=True
            )
            return
        
        ticket_manager = bot.ticket_manager
        active_tickets = bot.active_tickets
        
        if ticket_manager is None or active_tickets is None:
            await interaction.response.send_message(
                '❌ Ticket system not initialized. Please restart the bot.',
                ephemeral=True
            )
            return
        
        self.ticket_manager = ticket_manager
        self.active_tickets = active_tickets
        
        await interaction.response.send_modal(
            TicketForm(ticket_manager, active_tickets)
        )

