import discord
from discord import app_commands
from discord.ext import commands
import json
import os
from datetime import datetime, timedelta
import random
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv('DISCORD_BOT_TOKEN')

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix='!', intents=intents)

CHANNEL_SCHEDULE = 1436813742221557866
CHANNEL_RESULTS = 1436813742221557867
CHANNEL_CLASSIFICATION = 1436813742674411673
CHANNEL_ISSUES = 1436813741697138778
CHANNEL_TEAM_CREATE = 1440663994401685617

EMOJI_TROPHY_PRO = "<:trophy_pro:1437340365379080244>"
EMOJI_TIMER = "<:timer:1424865786517786798>"
EMOJI_TROPHY_WIN = "<:trophywin:1342130141093957663>"

MAP_POOL = {
    "Brawl Ball": ["Center Stage", "Pinball Dreams", "Beach Ball", "Sunny Soccer"],
    "Gem Grab": ["Hard Rock Mine", "Last Stop", "Double Swoosh", "Undermine"],
    "Knockout": ["Flaring Phoenix", "Goldarm Gulch", "New Horizons", "Out in the Open"],
    "Heist": ["Kaboom Canyon", "Safe Zone", "Hot Potato", "Bridge Too Far"],
    "Hot Zone": ["Dueling Beetles", "Ring of Fire", "Open Business", "Parallel Plays"],
    "Bounty": ["Shooting Star", "Canal Grande", "Snake Prairie", "Hideout"]
}

DATA_FILE = 'data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'teams': {}, 'matches': {}, 'match_counter': 0, 'team_id_counter': 0, 'user_teams': {}}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def generate_random_maps():
    modes = random.sample(list(MAP_POOL.keys()), 3)
    selected_maps = []
    for mode in modes:
        map_name = random.choice(MAP_POOL[mode])
        selected_maps.append({'mode': mode, 'map': map_name})
    return selected_maps

def generate_team_id():
    data = load_data()
    if 'team_id_counter' not in data:
        data['team_id_counter'] = 0
    data['team_id_counter'] += 1
    team_id = f"AX{data['team_id_counter']:04d}"
    save_data(data)
    return team_id

def get_user_team(user_id):
    data = load_data()
    return data.get('user_teams', {}).get(str(user_id))

class CreateTeamModal(discord.ui.Modal, title='Crear Equipo'):
    team_name = discord.ui.TextInput(
        label='Name of the Team',
        placeholder='Put the name of your team...',
        required=True,
        max_length=50
    )
    
    logo_url = discord.ui.TextInput(
        label='Logo URL',
        placeholder='https://ejemplo.com/logo.png',
        required=True
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        
        data = load_data()
        
        user_id_str = str(interaction.user.id)
        if user_id_str in data.get('user_teams', {}):
            await interaction.followup.send("❌ You are already in a team. You must first leave your current one to join.", ephemeral=True)
            return
        
        if self.team_name.value in data['teams']:
            await interaction.followup.send(f"❌ The team **{self.team_name.value}** already exists.", ephemeral=True)
            return
        
        team_id = generate_team_id()
        data = load_data()
        guild = interaction.guild
        
        try:
            role = await guild.create_role(name=self.team_name.value, mentionable=True)
            await interaction.user.add_roles(role)
            
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(read_messages=False),
                role: discord.PermissionOverwrite(read_messages=True, send_messages=True),
                guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
            }
            
            staff_role = discord.utils.get(guild.roles, name="Staff")
            if staff_role:
                overwrites[staff_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
            
            category = discord.utils.get(guild.categories, name="Teams")
            if not category:
                category = await guild.create_category("Teams")
            
            text_channel = await guild.create_text_channel(
                name=f"team-{self.team_name.value.lower().replace(' ', '-')}",
                category=category,
                overwrites=overwrites
            )
            
            voice_channel = await guild.create_voice_channel(
                name=f"🎤 {self.team_name.value}",
                category=category,
                overwrites=overwrites
            )
            
            team_data = {
                'team_id': team_id,
                'name': self.team_name.value,
                'logo': self.logo_url.value,
                'captain_id': interaction.user.id,
                'players': [interaction.user.id],
                'role_id': role.id,
                'text_channel_id': text_channel.id,
                'voice_channel_id': voice_channel.id,
                'points': 0,
                'matches_played': 0,
                'won_matches': 0,
                'lost_matches': 0
            }
            
            data['teams'][self.team_name.value] = team_data
            if 'user_teams' not in data:
                data['user_teams'] = {}
            data['user_teams'][user_id_str] = self.team_name.value
            save_data(data)
            
            embed = discord.Embed(
                title=f"{EMOJI_TROPHY_PRO} Team Created: {self.team_name.value}",
                description=f"Your team has been succesfully created.",
                color=discord.Color.green()
            )
            embed.set_thumbnail(url=self.logo_url.value)
            embed.add_field(name="ID of the Team", value=f"`{team_id}`", inline=True)
            embed.add_field(name="Team Captain", value=interaction.user.mention, inline=True)
            embed.add_field(name="Players", value=f"1/3 players", inline=True)
            embed.add_field(name="Channels", value=f"Text: {text_channel.mention}\nVoice: {voice_channel.mention}", inline=False)
            embed.add_field(name="📢 Important", value=f"Share the ID `{team_id}` with your teammates so they join your team.", inline=False)
            
            await interaction.followup.send(embed=embed, ephemeral=True)
            
        except Exception as e:
            await interaction.followup.send(f"❌ Error in creating a team: {str(e)}", ephemeral=True)

class JoinTeamModal(discord.ui.Modal, title='Join a Team'):
    team_id = discord.ui.TextInput(
        label='ID of the Team',
        placeholder='AX0001',
        required=True,
        max_length=10
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        
        data = load_data()
        user_id_str = str(interaction.user.id)
        
        if user_id_str in data.get('user_teams', {}):
            await interaction.followup.send("❌ You are already in a team. You must first leave your current one to join.", ephemeral=True)
            return
        
        team_found = None
        for team_name, team_data in data['teams'].items():
            if team_data.get('team_id') == self.team_id.value.upper():
                team_found = (team_name, team_data)
                break
        
        if not team_found:
            await interaction.followup.send(f"❌ No team was found with this ID. `{self.team_id.value}`", ephemeral=True)
            return
        
        team_name, team_data = team_found
        
        if len(team_data['players']) >= 5:
            await interaction.followup.send(f"❌ The team **{team_name}** is already full (5/5 players).", ephemeral=True)
            return
        
        try:
            guild = interaction.guild
            role = guild.get_role(team_data['role_id'])
            if role:
                await interaction.user.add_roles(role)
            
            team_data['players'].append(interaction.user.id)
            if 'user_teams' not in data:
                data['user_teams'] = {}
            data['user_teams'][user_id_str] = team_name
            save_data(data)
            
            embed = discord.Embed(
                title=f"{EMOJI_TROPHY_WIN} You joined the team!",
                description=f"You are now part of **{team_name}**",
                color=discord.Color.green()
            )
            embed.add_field(name="Players", value=f"{len(team_data['players'])}/5 players", inline=True)
            embed.add_field(name="Channel", value=f"<#{team_data['text_channel_id']}>", inline=True)
            
            await interaction.followup.send(embed=embed, ephemeral=True)
            
            text_channel = guild.get_channel(team_data['text_channel_id'])
            if text_channel:
                await text_channel.send(f"¡{interaction.user.mention} joined the team! 🎉")
                
        except Exception as e:
            await interaction.followup.send(f"❌ Error in joining the team: {str(e)}", ephemeral=True)

class TeamManagementView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label='Create a Team', style=discord.ButtonStyle.green, custom_id='create_team', emoji='➕')
    async def create_team(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(CreateTeamModal())
    
    @discord.ui.button(label='Join a Team', style=discord.ButtonStyle.primary, custom_id='join_team', emoji='🔗')
    async def join_team(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(JoinTeamModal())
    
    @discord.ui.button(label='View my Team', style=discord.ButtonStyle.secondary, custom_id='view_team', emoji='👥')
    async def view_team(self, interaction: discord.Interaction, button: discord.ui.Button):
        data = load_data()
        user_id_str = str(interaction.user.id)
        
        team_name = data.get('user_teams', {}).get(user_id_str)
        if not team_name:
            await interaction.response.send_message("❌ You are not in any team yet.", ephemeral=True)
            return
        
        team_data = data['teams'][team_name]
        
        members_list = []
        for player_id in team_data['players']:
            member = interaction.guild.get_member(player_id)
            if member:
                role_emoji = "👑" if player_id == team_data['captain_id'] else "⚔️"
                members_list.append(f"{role_emoji} {member.mention}")
        
        embed = discord.Embed(
            title=f"{EMOJI_TROPHY_PRO} {team_name}",
            description=f"Team ID: `{team_data.get('team_id', 'N/A')}`",
            color=discord.Color.blue()
        )
        embed.set_thumbnail(url=team_data['logo'])
        embed.add_field(name="Players", value="\n".join(members_list) if members_list else "Without any players.", inline=False)
        embed.add_field(name="Statistics", value=f"PJ: {team_data['played_games']} | PG: {team_data['won_games']} | PP: {team_data['lost_games']} | Pts: {team_data['points']}", inline=False)
        embed.add_field(name="Channel", value=f"<#{team_data['text_channel_id']}>", inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @discord.ui.button(label='Find a Team', style=discord.ButtonStyle.secondary, custom_id='search_team', emoji='🔍')
    async def search_team(self, interaction: discord.Interaction, button: discord.ui.Button):
        data = load_data()
        
        incomplete_teams = []
        for team_name, team_data in data['teams'].items():
            if len(team_data['players']) < 3:
                incomplete_teams.append((team_name, team_data))
        
        if not incomplete_teams:
            await interaction.response.send_message("✅ There are no teams available right now. All teams have 5 out of 5 members!", ephemeral=True)
            return
        
        embed = discord.Embed(
            title="🔍 Teams searching for Players",
            description="Teams that are not full and need a member.",
            color=discord.Color.orange()
        )
        
        for team_name, team_data in incomplete_teams:
            spots_left = 3 - len(team_data['players'])
            embed.add_field(
                name=f"{team_name}",
                value=f"ID: `{team_data.get('team_id', 'N/A')}`\nPlayers: {len(team_data['players'])}/3\nAvailable spots: {spots_left}",
                inline=True
            )
        
        embed.set_footer(text="Use the button "Join a Team" to join one of these teams.")
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

@bot.event
async def on_ready():
    bot.add_view(TeamManagementView())
    
    try:
        synced = await bot.tree.sync()
        print(f'Bot connected as: {bot.user}')
        print(f'Sincronizados {len(synced)} comandos slash')
        
        channel = bot.get_channel(CHANNEL_TEAM_CREATE)
        if channel:
            async for message in channel.history(limit=50):
                if message.author == bot.user and message.embeds:
                    if "Team Management" in message.embeds[0].title:
                        print("Embed of Management of Teams already exists.")
                        return
            
            embed = discord.Embed(
                title=f"{EMOJI_TROPHY_PRO} Management of Teams - Axis League 2025",
                description=" Welcome to the management system of the teams! Use the buttons below to create or join a team.",
                color=discord.Color.gold()
            )
            embed.add_field(
                name="➕ Create a Team",
                value="Create your own team and be the Team Captain. You will be assigned a unique ID to share with your friends.",
                inline=False
            )
            embed.add_field(
                name="🔗 Join a Team",
                value="Join a team already created with their ID. Ask the Team Captain for the ID in order to join.",
                inline=False
            )
            embed.add_field(
                name="👥 View my Team",
                value="Show the current information of your team such as statistics, players, and logo.",
                inline=False
            )
            embed.add_field(
                name="🔍 Find a Team",
                value="Find teams that need players to fulfill the required amount of players.",
                inline=False
            )
            embed.set_footer(text="Each team needs at least 3 players to be able to participate in the league and 5 players to be considered full.")
            
            await channel.send(embed=embed, view=TeamManagementView())
            print(f"Embed of team management sent to {channel.name}")
        else:
            print(f"Channel for team management wasn't found (ID: {CHANNEL_TEAM_CREATE})")
            
    except Exception as e:
        print(f'Error al sincronizar comandos: {e}')

@bot.tree.command(name="register", description="Register a new Team to the League")
@app_commands.describe(
    team_name="Team Name",
    logo_url="Team Logo",
    captain="Captain of the Team (@mention)",
    player2="Player 2 (@mention)",
    player3="Player 3 (@mention)",
    substitute1="Substitute 1 (@mention) - Optional",
    substitute2="Substitute 2 (@mention) - Optional"
)
async def register(
    interaction: discord.Interaction,
    team_name: str,
    logo_url: str,
    captain: discord.Member,
    player2: discord.Member,
    player3: discord.Member,
    substitute1: discord.Member = None,
    substitute2: discord.Member = None
):
    await interaction.response.defer()
    
    data = load_data()
    
    if team_name in data['teams']:
        await interaction.followup.send(f"❌ The team **{team_name}** is already registered.", ephemeral=True)
        return
    
    players = [captain, player2, player3]
    if substitute1:
        players.append(substitute1)
    if substitute2:
        players.append(substitute2)
    
    guild = interaction.guild
    
    try:
        role = await guild.create_role(name=team_name, mentionable=True)
        
        for player in players:
            await player.add_roles(role)
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            role: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        
        staff_role = discord.utils.get(guild.roles, name="Staff")
        if staff_role:
            overwrites[staff_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        
        category = discord.utils.get(guild.categories, name="Teams")
        if not category:
            category = await guild.create_category("Teams")
        
        text_channel = await guild.create_text_channel(
            name=f"team-{team_name.lower().replace(' ', '-')}",
            category=category,
            overwrites=overwrites
        )
        
        voice_channel = await guild.create_voice_channel(
            name=f"🎤 {team_name}",
            category=category,
            overwrites=overwrites
        )
        
        team_data = {
            'name': team_name,
            'logo': logo_url,
            'captain_id': captain.id,
            'players': [p.id for p in players],
            'role_id': role.id,
            'text_channel_id': text_channel.id,
            'voice_channel_id': voice_channel.id,
            'points': 0,
            'played_games': 0,
            'won_games': 0,
            'lost_games': 0
        }
        
        data['teams'][team_name] = team_data
        save_data(data)
        
        embed = discord.Embed(
            title=f"{EMOJI_TROPHY_PRO} Registered team: {team_name}",
            description=f"The team was successfully registered in the Axis League 2025.",
            color=discord.Color.green()
        )
        embed.set_thumbnail(url=logo_url)
        embed.add_field(name="Captain", value=captain.mention, inline=True)
        embed.add_field(name="Players", value=f"{player2.mention}\n{player3.mention}", inline=True)
        if substitute1 or substitute2:
            substitutes = []
            if substitute1:
                substitutes.append(substitute1.mention)
            if substitute2:
                substitutes.append(substitute2.mention)
            embed.add_field(name="Substitutes", value="\n".join(substitutes), inline=True)
        embed.add_field(name="Text Channel", value=text_channel.mention, inline=False)
        embed.add_field(name="Voice Channel", value=voice_channel.mention, inline=False)
        
        await interaction.followup.send(embed=embed)
        
    except Exception as e:
        await interaction.followup.send(f"❌ Error on creating the team: {str(e)}", ephemeral=True)

@bot.tree.command(name="generate_schedule", description="Generate the schedule of the League (Solo Admin)")
async def generate_schedule(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Only administrators may use this command.", ephemeral=True)
        return
    
    await interaction.response.defer()
    
    data = load_data()
    teams = list(data['teams'].keys())
    
    if len(teams) < 4:
        await interaction.followup.send("❌ There must be at least 4 teams to create a League.", ephemeral=True)
        return
    
    matches = []
    match_id = data['match_counter']
    
    for i, team_a in enumerate(teams):
        for team_b in teams[i+1:]:
            match_id += 1
            maps = generate_random_maps()
            
            match_data = {
                'id': match_id,
                'team_a': team_a,
                'team_b': team_b,
                'date': 'Yet to decide.',
                'status': 'Pending.',
                'maps': maps,
                'result': None,
                'winner': None
            }
            
            data['matches'][str(match_id)] = match_data
            matches.append(match_data)
    
    data['match_counter'] = match_id
    save_data(data)
    
    channel = bot.get_channel(CHANNEL_SCHEDULE)
    if channel:
        embed = discord.Embed(
            title=f"{EMOJI_TROPHY_PRO} Axis League 2026 Schedule",
            description=f"There have been **{len(matches)}** matches in a Round Robin format.",
            color=discord.Color.blue()
        )
        
        for match in matches:
            maps_str = "\n".join([f"• {m['mode']}: **{m['map']}**" for m in match['maps']])
            embed.add_field(
                name=f"Match #{match['id']}: {match['team_a']} vs {match['team_b']}",
                value=f"{EMOJI_TIMER} Date: {match['date']}\n**Maps:**\n{maps_str}",
                inline=False
            )
        
        await channel.send(embed=embed)
        await interaction.followup.send(f"✅ Schedule generated with {len(matches)} matches and published in {channel.mention}")
    else:
        await interaction.followup.send("✅ Schedule generated but the channel for schedules wasn't found (no channel assigned).")

@bot.tree.command(name="start_match", description="Start a match (only Admin)")
@app_commands.describe(match_id="ID for the match to start")
async def start_match(interaction: discord.Interaction, match_id: int):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Only administrators may use this command.", ephemeral=True)
        return
    
    await interaction.response.defer()
    
    data = load_data()
    
    if str(match_id) not in data['matches']:
        await interaction.followup.send(f"❌ No match was found with ID {match_id}", ephemeral=True)
        return
    
    match = data['matches'][str(match_id)]
    
    if match['status'] == 'Finalized':
        await interaction.followup.send(f"❌ This match was finalized", ephemeral=True)
        return
    
    if match['status'] == 'In Play':
        if 'channel_id' in match:
            existing_channel = interaction.guild.get_channel(match['channel_id'])
            if existing_channel:
                await interaction.followup.send(f"❌ This match is already in play at {existing_channel.mention}", ephemeral=True)
                return
    
    guild = interaction.guild
    
    category = discord.utils.get(guild.categories, name="Active Matches")
    if not category:
        category = await guild.create_category("Active Matches")
    
    channel_name = f"match-{match['team_a'].lower().replace(' ', '-')}-vs-{match['team_b'].lower().replace(' ', '-')}"
    match_channel = await guild.create_text_channel(name=channel_name, category=category)
    
    match['channel_id'] = match_channel.id
    match['status'] = 'In Play'
    save_data(data)
    
    team_a_data = data['teams'][match['team_a']]
    team_b_data = data['teams'][match['team_b']]
    
    captain_a = guild.get_member(team_a_data['captain_id'])
    captain_b = guild.get_member(team_b_data['captain_id'])
    
    embed = discord.Embed(
        title=f"{EMOJI_TROPHY_WIN} Match #{match_id}",
        description=f"**{match['team_a']}** vs **{match['team_b']}**",
        color=discord.Color.gold()
    )
    
    maps_str = ""
    for i, m in enumerate(match['maps'], 1):
        maps_str += f"**Map {i}:** {m['mode']} - **{m['map']}**\n"
    
    embed.add_field(name=f"{EMOJI_TIMER} Time Limit", value="You have **15 minutes** to start the match; if not done, it will be a **Free Win**.", inline=False)
    embed.add_field(name="🗺️ Maps (Best of 3)", value=maps_str, inline=False)
    embed.add_field(name="📋 Instructions", value="The local team must create the lobby and send the invitation code in the channel.", inline=False)
    embed.add_field(name="Captains", value=f"{captain_a.mention} vs {captain_b.mention}", inline=False)
    
    await match_channel.send(content=f"{captain_a.mention} {captain_b.mention}", embed=embed)
    await interaction.followup.send(f"✅ Match started in {match_channel.mention}")

@bot.tree.command(name="report_result", description="Report the result of a match (Only Admins)")
@app_commands.describe(
    id_partido="Match ID",
    winner="Name of the winning team."
)
async def report_result(interaction: discord.Interaction, id_partido: int, winner: str):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Only administrators may use this command.", ephemeral=True)
        return
    
    await interaction.response.defer()
    
    data = load_data()
    
    if str(id_partido) not in data['matches']:
        await interaction.followup.send(f"❌ No match was found with ID {id_partido}", ephemeral=True)
        return
    
    match = data['matches'][str(id_partido)]
    
    if winner not in [match['team_a'], match['team_b']]:
        await interaction.followup.send(f"❌ The winner must be '{match['team_a']}' o '{match['team_b']}'", ephemeral=True)
        return
    
    loser = match['team_b'] if winner == match['team_a'] else match['team_a']
    
    match['status'] = 'Finalizado'
    match['winner'] = winner
    match['result'] = f"{winner} gana"
    
    data['teams'][winner]['points'] += 3
    data['teams'][winner]['matches_played'] += 1
    data['teams'][winner]['won_matches'] += 1
    
    data['teams'][loser]['matches_played'] += 1
    data['teams'][loser]['lost_matches'] += 1
    
    save_data(data)
    
    CHANNEL_RESULTS = bot.get_channel(CHANNEL_RESULTS)
    if CHANNEL_RESULTS:
        embed = discord.Embed(
            title=f"{EMOJI_TROPHY_WIN} Result of Match #{id_partido}",
            description=f"**{match['team_a']}** vs **{match['team_b']}**",
            color=discord.Color.green()
        )
        embed.add_field(name="Winner", value=f"🏆 **{winner}** (+3 points)", inline=False)
        embed.add_field(name="Loser", value=f"❌ **{loser}**", inline=False)
        
        await CHANNEL_RESULTS.send(embed=embed)
    
    await update_classification(interaction.guild, data)
    
    if 'channel_id' in match:
        match_channel = bot.get_channel(match['channel_id'])
        if match_channel:
            try:
                await match_channel.delete()
            except:
                pass
    
    await interaction.followup.send(f"✅ result reported: **{winner}** wins the match #{id_partido}")

async def update_classification(guild, data):
    channel = bot.get_channel(CHANNEL_CLASSIFICATION)
    if not channel:
        return
    
    teams_sorted = sorted(
        data['teams'].items(),
        key=lambda x: (x[1]['points'], x[1]['won_matches']),
        reverse=True
    )
    
    embed = discord.Embed(
        title=f"{EMOJI_TROPHY_PRO} Axis League 2025 Classification",
        description="League Table updated.",
        color=discord.Color.blue()
    )
    
    clasificacion_text = "```\n"
    clasificacion_text += f"{'POS':<4} {'Team':<20} {'M':<4} {'W':<4} {'L':<4} {'PTS':<4}\n"
    clasificacion_text += "-" * 50 + "\n"
    
    for i, (team_name, team_data) in enumerate(teams_sorted, 1):
        clasificacion_text += f"{i:<4} {team_name[:20]:<20} {team_data['matches_played']:<4} {team_data['won_matches']:<4} {team_data['lost_matches']:<4} {team_data['points']:<4}\n"
    
    clasificacion_text += "```"
    
    embed.description = clasificacion_text
    
    async for message in channel.history(limit=10):
        if message.author == guild.me and message.embeds:
            if EMOJI_TROPHY_PRO in message.embeds[0].title:
                await message.edit(embed=embed)
                return
    
    await channel.send(embed=embed)

@bot.tree.command(name="change_schedule", description="Change the date of a match.")
@app_commands.describe(
    id_partido="Match ID",
    new_date="New date and hour (ej: 2025-01-20 18:00)"
)
async def change_schedule(interaction: discord.Interaction, id_partido: int, new_date: str):
    await interaction.response.defer()
    
    data = load_data()
    
    if str(id_partido) not in data['matches']:
        await interaction.followup.send(f"❌ No match was found with ID {id_partido}", ephemeral=True)
        return
    
    match = data['matches'][str(id_partido)]
    
    if match['status'] == 'Finalizado':
        await interaction.followup.send(f"❌ A schedule of a finalized match cannot be changed.", ephemeral=True)
        return
    
    team_a_data = data['teams'][match['team_a']]
    team_b_data = data['teams'][match['team_b']]
    
    is_captain = interaction.user.id in [team_a_data['captain_id'], team_b_data['captain_id']]
    is_admin = interaction.user.guild_permissions.administrator
    
    if not is_captain and not is_admin:
        await interaction.followup.send(f"❌ Only Team Captains and Administrators may change the schedule of a match.", ephemeral=True)
        return
    
    try:
        new_date_dt = datetime.strptime(new_date, "%Y-%m-%d %H:%M")
        time_left = new_date_dt - datetime.now()
        
        if time_left < timedelta(hours=24) and not is_admin:
            await interaction.followup.send(
                f"❌ Less than 24 hours are left to start a match. Only an Administrator may change the schedule.",
                ephemeral=True
            )
            CHANNEL_ISSUES = bot.get_channel(CHANNEL_ISSUES)
            if CHANNEL_ISSUES:
                embed_reclamacion = discord.Embed(
                    title="⚠️ Intento de Change of Schedule Rechazado",
                    description=f"The schedule of match #{id_partido} was tried to be changed with less than 24 hours of the start of the match.",
                    color=discord.Color.red()
                )
                embed_reclamacion.add_field(name="Match", value=f"{match['team_a']} vs {match['team_b']}", inline=False)
                embed_reclamacion.add_field(name="Requested by", value=interaction.user.mention, inline=False)
                embed_reclamacion.add_field(name="New date proposed", value=new_date, inline=False)
                await CHANNEL_ISSUES.send(embed=embed_reclamacion)
            return
        
        match['date'] = new_date
        save_data(data)
        
        CHANNEL_SCHEDULE = bot.get_channel(CHANNEL_SCHEDULE)
        if CHANNEL_SCHEDULE:
            embed = discord.Embed(
                title=f"{EMOJI_TIMER} Change of Schedule",
                description=f"The match #{id_partido} has a new date.",
                color=discord.Color.orange()
            )
            embed.add_field(name="Match", value=f"{match['team_a']} vs {match['team_b']}", inline=False)
            embed.add_field(name="New date", value=new_date, inline=False)
            embed.add_field(name="Changed by", value=interaction.user.mention, inline=False)
            
            await CHANNEL_SCHEDULE.send(embed=embed)
        
        if time_left < timedelta(hours=24) and is_admin:
            CHANNEL_ISSUES = bot.get_channel(CHANNEL_ISSUES)
            if CHANNEL_ISSUES:
                embed_admin_override = discord.Embed(
                    title="⚠️ Urgent Change of Schedule",
                    description=f"An administrator changed the schedule of match #{id_partido} with less than 24 hours remaining for its start.",
                    color=discord.Color.gold()
                )
                embed_admin_override.add_field(name="Match", value=f"{match['team_a']} vs {match['team_b']}", inline=False)
                embed_admin_override.add_field(name="Admin", value=interaction.user.mention, inline=False)
                embed_admin_override.add_field(name="New Date", value=new_date, inline=False)
                await CHANNEL_ISSUES.send(embed=embed_admin_override)
        
        await interaction.followup.send(f"✅ Schedule of the match #{id_partido} updated to: {new_date}")
        
    except ValueError:
        await interaction.followup.send(
            f"❌ Date format invalid. Usa el format: YYYY-MM-DD HH:MM (example: 2025-01-20 18:00)",
            ephemeral=True
        )

@bot.tree.command(name="list_teams", description="Ver todos los teams registrados")
async def list_teams(interaction: discord.Interaction):
    data = load_data()
    
    if not data['teams']:
        await interaction.response.send_message("❌ No teams have been registered yet.", ephemeral=True)
        return
    
    embed = discord.Embed(
        title=f"{EMOJI_TROPHY_PRO} Teams Registered - Axis League 2025",
        description=f"Total number of teams: **{len(data['teams'])}**",
        color=discord.Color.blue()
    )
    
    for team_name, team_data in data['teams'].items():
        captain = interaction.guild.get_member(team_data['captain_id'])
        embed.add_field(
            name=team_name,
            value=f"Captain: {captain.mention if captain else 'Unknown'}\nplayers: {len(team_data['players'])}",
            inline=True
        )
    
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="list_matches", description="View all programmed matches")
async def list_matches(interaction: discord.Interaction):
    data = load_data()
    
    if not data['matches']:
        await interaction.response.send_message("❌ No matches have been generated yet.", ephemeral=True)
        return
    
    embed = discord.Embed(
        title=f"{EMOJI_TIMER} Matches Programmed - Axis 2025",
        description=f"Total number of matches: **{len(data['matches'])}**",
        color=discord.Color.blue()
    )
    
    for match_id, match in data['matches'].items():
        status_emoji = "⏳" if match['status'] == 'Pending' else "🎮" if match['status'] == 'In Play' else "✅"
        embed.add_field(
            name=f"{status_emoji} Match #{match_id}",
            value=f"{match['team_a']} vs {match['team_b']}\Date: {match['date']}\nstatus: {match['status']}",
            inline=False
        )
    
    await interaction.response.send_message(embed=embed)

if __name__ == '__main__':
    if not TOKEN:
        print("ERROR: No se encontró DISCORD_BOT_TOKEN en el archivo .env")
        print("Por favor, crea un archivo .env con tu token de Discord")
    else:
        bot.run(TOKEN)
