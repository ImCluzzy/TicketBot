import os
import json
from typing import Dict, Any, Optional
from config import TICKET_CONFIG_FILE, ACTIVE_TICKETS_FILE

# ═══════════════════════════════════════════════════════════════════════════════
#  Автор проекта: ImCluzzy
#  Утилиты для работы с хранилищем данных
# ═══════════════════════════════════════════════════════════════════════════════


class TicketConfigStorage:
    
    def __init__(self):
        self._config: Dict[int, Dict[str, Any]] = {}
        self.load()
    
    def load(self) -> None:
        if not os.path.exists(TICKET_CONFIG_FILE):
            self._config = {}
            return
        
        try:
            with open(TICKET_CONFIG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._config = {
                    int(k): {
                        'active_category_id': v.get('active_category_id'),
                        'closed_category_id': v.get('closed_category_id'),
                        'ticket_counter': v.get('ticket_counter', 0)
                    }
                    for k, v in data.items()
                }
        except Exception as e:
            print(f'Error loading ticket config: {e}')
            self._config = {}
    
    def save(self) -> None:
        try:
            with open(TICKET_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2)
        except Exception as e:
            print(f'Error saving ticket config: {e}')
    
    def get(self, guild_id: int) -> Optional[Dict[str, Any]]:
        return self._config.get(guild_id)
    
    def set(self, guild_id: int, config: Dict[str, Any]) -> None:
        self._config[guild_id] = config
        self.save()
    
    def get_counter(self, guild_id: int) -> int:
        if guild_id not in self._config:
            self._config[guild_id] = {'ticket_counter': 0}
        return self._config[guild_id].get('ticket_counter', 0)
    
    def increment_counter(self, guild_id: int) -> int:
        if guild_id not in self._config:
            self._config[guild_id] = {'ticket_counter': 0}
        
        if 'ticket_counter' not in self._config[guild_id]:
            self._config[guild_id]['ticket_counter'] = 0
        
        self._config[guild_id]['ticket_counter'] += 1
        self.save()
        return self._config[guild_id]['ticket_counter']
    
    def update_counter(self, guild_id: int, counter: int) -> None:
        if guild_id not in self._config:
            self._config[guild_id] = {}
        self._config[guild_id]['ticket_counter'] = counter
        self.save()
    
    @property
    def all_configs(self) -> Dict[int, Dict[str, Any]]:
        return self._config.copy()


class ActiveTicketsStorage:
    
    def __init__(self):
        self._tickets: Dict[int, int] = {}
        self.load()
    
    def load(self) -> None:
        if not os.path.exists(ACTIVE_TICKETS_FILE):
            self._tickets = {}
            return
        
        try:
            with open(ACTIVE_TICKETS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._tickets = {int(k): int(v) for k, v in data.items()}
        except Exception as e:
            print(f'Error loading active tickets: {e}')
            self._tickets = {}
    
    def save(self) -> None:
        try:
            with open(ACTIVE_TICKETS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._tickets, f, indent=2)
        except Exception as e:
            print(f'Error saving active tickets: {e}')
    
    def add(self, channel_id: int, owner_id: int) -> None:
        self._tickets[channel_id] = owner_id
        self.save()
    
    def remove(self, channel_id: int) -> None:
        if channel_id in self._tickets:
            del self._tickets[channel_id]
            self.save()
    
    def get_owner(self, channel_id: int) -> Optional[int]:
        return self._tickets.get(channel_id)
    
    @property
    def all_tickets(self) -> Dict[int, int]:
        return self._tickets.copy()
    
    def __len__(self) -> int:
        return len(self._tickets)

