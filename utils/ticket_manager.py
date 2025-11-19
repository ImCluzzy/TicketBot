import discord
from typing import Dict, Optional
from utils.storage import TicketConfigStorage, ActiveTicketsStorage
from config import SUPPORT_ROLE_ID

# ═══════════════════════════════════════════════════════════════════════════════
#  Автор проекта: ImCluzzy
#  Менеджер управления тикетами
# ═══════════════════════════════════════════════════════════════════════════════


class TicketManager:
    
    def __init__(
        self,
        config_storage: TicketConfigStorage,
        active_tickets_storage: ActiveTicketsStorage
    ):
        self.config_storage = config_storage
        self.active_tickets = active_tickets_storage
    
    def get_next_ticket_number(self, guild_id: int) -> int:
        return self.config_storage.increment_counter(guild_id)
    
    def create_ticket_channel(
        self,
        guild: discord.Guild,
        user: discord.Member,
        ticket_number: int
    ) -> Optional[discord.TextChannel]:
        config = self.config_storage.get(guild.id)
        if not config:
            return None
        
        active_category = guild.get_channel(config['active_category_id'])
        if not active_category:
            return None
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            user: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            ),
            guild.me: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True,
                manage_channels=True
            )
        }
        
        for role in guild.roles:
            if role.permissions.administrator:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True,
                    send_messages=True,
                    read_message_history=True
                )
        
        username_safe = user.name.lower().replace(' ', '-')[:15]
        channel_name = f'ticket-{username_safe}-{ticket_number}'
        
        return active_category.create_text_channel(
            name=channel_name,
            overwrites=overwrites
        )
    
    def get_support_role_mention(self, guild: discord.Guild) -> str:
        if not SUPPORT_ROLE_ID:
            return ''
        
        try:
            support_role = guild.get_role(int(SUPPORT_ROLE_ID))
            if support_role:
                return support_role.mention
        except (ValueError, TypeError):
            pass
        
        return ''
    
    async def close_ticket(
        self,
        channel: discord.TextChannel,
        guild: discord.Guild,
        ticket_owner_id: int
    ) -> bool:
        config = self.config_storage.get(guild.id)
        if not config:
            return False
        
        closed_category = guild.get_channel(config['closed_category_id'])
        if not closed_category:
            return False
        
        ticket_owner = guild.get_member(ticket_owner_id)
        overwrites = channel.overwrites.copy()
        
        if ticket_owner:
            overwrites[ticket_owner] = discord.PermissionOverwrite(
                view_channel=False,
                send_messages=False,
                read_message_history=False
            )
        
        self.active_tickets.remove(channel.id)
        
        try:
            await channel.edit(
                category=closed_category,
                overwrites=overwrites,
                name=f'closed-{channel.name.replace("ticket-", "")}'
            )
            return True
        except Exception:
            return False

