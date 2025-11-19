import discord

# ═══════════════════════════════════════════════════════════════════════════════
#  Автор проекта: ImCluzzy
#  Утилиты для создания промо-сообщений
# ═══════════════════════════════════════════════════════════════════════════════


def create_promotion_embed() -> discord.Embed:
    embed = discord.Embed(
        title='🎬 RagePixel Promotion - Create Content & Get Rewards!',
        description='Hello everyone! 👋',
        color=discord.Color.blue()
    )
    
    embed.add_field(
        name='📋 Promotion Details',
        value=(
            'You will receive a donation/in-game currency on RagePixel for your SHORTS/TikTok video that must include gameplay from our server RagePixel.\n\n'
            '**Requirements:**\n'
            '• The server IP `mc.RagePixel.net` must be clearly visible on the screen\n'
            '• The server IP `mc.fakepixel.fun` must be included in the comments or title of the video'
        ),
        inline=False
    )
    
    embed.add_field(
        name='🎁 Rewards for Reaching View Counts',
        value=(
            '**VIP** or **200 gold** — 2,000 views\n'
            '**VIP+** or **600 gold** — 10,000 views\n'
            '**MVP** or **1000 gold** — 20,000 views\n'
            '**MVP+** or **2000 gold** — 50,000 views'
        ),
        inline=False
    )
    
    embed.add_field(
        name='⚠️ Important',
        value='To receive the reward, your video must reach the required number of views **within 2 weeks**.',
        inline=False
    )
    
    embed.add_field(
        name='📝 How to Claim Your Reward',
        value=(
            'Once your SHORTS/TikTok has reached the required number of views, click the **"Create ticket"** button below and fill out the form for a faster response and reward delivery.'
        ),
        inline=False
    )
    
    embed.set_footer(text='Good luck to everyone! 🍀')
    
    return embed

