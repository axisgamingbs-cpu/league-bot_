# Overview

This is a Discord bot for managing a competitive Brawl Stars league called "Liga Axis 2025". The bot handles team registration, automatic round-robin calendar generation, match management with Best of 3 format, point tracking, and standings. It creates private team channels, manages temporary match channels, and randomly selects maps from the competitive LCQ pool for each match.

# Recent Changes

**November 19, 2025 (Latest):**
- Implemented interactive team management system with persistent buttons
- Added unique team ID system (AX0001 format) for self-service team joining
- Created 4 interactive buttons: Create Team, Join Team, View Team, Search Team
- Fixed data synchronization bugs in CreateTeamModal to preserve team_id_counter
- Fixed JoinTeamModal to properly initialize user_teams for backward compatibility
- Team channels are now private (only visible to team members and staff)
- Embedded team management interface in dedicated channel for better UX

**November 19, 2025 (Earlier):**
- Implemented complete Discord bot with all core functionality
- Added security controls: admin-only permissions for match start and result reporting
- Integrated reclamations channel for tracking schedule change attempts and admin overrides
- Added duplicate match channel prevention when matches are already in progress
- Created comprehensive setup documentation in README.md

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Bot Framework
- **Discord.py Library**: Uses the modern `discord.py` library with slash commands (`app_commands`) for user interactions
- **Command System**: Hybrid approach using both traditional prefix commands (`!`) and slash commands for better UX
- **Intents**: Requires privileged gateway intents for full functionality:
  - Message Content Intent (reading message content)
  - Server Members Intent (managing team rosters)
  - Guilds Intent (server management)

## Data Persistence
- **File-based Storage**: Uses JSON files (`data.json`) for persisting data
- **Data Structure**: Three main collections:
  - `teams`: Stores team information (name, logo, captain ID, player IDs)
  - `matches`: Stores match data (teams, date/time, status, results, selected maps)
  - `match_counter`: Simple incrementing ID for match tracking
- **Rationale**: JSON chosen for simplicity and easy human readability; allows for quick setup without database configuration

## Discord Server Structure
- **Channel Management**: Bot creates and manages channels dynamically:
  - Private team channels (text + voice) created on team registration
  - Temporary match channels created when matches begin
  - Fixed channels for schedules, results, standings, and disputes
- **Role Management**: Each team gets a dedicated role for permission management
- **Permission System**: Uses Discord's permission overwrites to control channel visibility

## Match System Architecture
- **Round Robin Algorithm**: Generates all-vs-all matchups for fair competition
- **Best of 3 Format**: Each match consists of 3 games with different modes
- **Map Selection Logic**:
  - Randomly selects 3 different game modes from 6 available modes
  - For each mode, randomly selects one map from mode-specific pool
  - Uses the competitive LCQ map pool (4 maps per mode)
- **Match States**: Tracks matches through lifecycle (Pending → Playing → Finished)

## Game Modes and Maps
The bot includes a hardcoded competitive map pool based on Brawl Stars LCQ format:
- **6 Game Modes**: Brawl Ball, Gem Grab, Knockout, Heist, Hot Zone, Bounty
- **4 Maps per Mode**: Ensures variety while maintaining competitive integrity
- **Random Selection**: Prevents predictability and encourages diverse strategy

## Point System
- Automatic tracking of wins/losses for standings calculation
- Real-time updates to classification/standings channel
- Supports match result validation and dispute resolution

## Security and Permissions
- **Admin Commands**: `/iniciar_partido`, `/report_result`, and `/generar_calendario` are restricted to administrators only
- **Captain Commands**: `/change_schedule` can be used by team captains or admins, with 24-hour rule enforcement
- **Reclamations Channel**: Tracks rejected schedule changes and admin overrides for transparency
- **Duplicate Prevention**: Guards against recreating match channels when already in progress

## Key Design Decisions

### Channel IDs Hardcoded
- **Problem**: Need to reference specific Discord channels for different purposes
- **Solution**: Hardcoded channel IDs as constants at top of file
- **Pros**: Fast, no configuration needed, direct channel access
- **Cons**: Requires code changes if channels are recreated; not portable across servers
- **Alternative Considered**: Database/config file storage would be more flexible but adds complexity

### JSON over Database
- **Problem**: Need persistent storage for teams and matches
- **Solution**: Simple JSON file storage
- **Pros**: No database setup, human-readable, easy backup, quick development
- **Cons**: Not suitable for high concurrency, limited query capabilities, grows with data
- **Alternative Considered**: SQLite or PostgreSQL would scale better but adds infrastructure overhead

### Slash Commands
- **Problem**: Modern Discord UX expectations
- **Solution**: Implemented using `app_commands` for native slash command support
- **Pros**: Better discoverability, type validation, cleaner UI
- **Cons**: Requires command sync with Discord API, more setup than prefix commands

### Emoji Integration
- **Problem**: Visual appeal for competitive league atmosphere
- **Solution**: Custom emoji IDs hardcoded for trophies, timers, etc.
- **Pros**: Branded experience, visual clarity
- **Cons**: Emoji IDs are server-specific, need updating if emojis are recreated

# External Dependencies

## Discord API
- **discord.py**: Main framework for Discord bot functionality
- **Purpose**: Handles all Discord interactions, events, commands, and API communication
- **Version**: Uses modern async/await patterns with slash command support

## Python Standard Library
- **json**: Data serialization for file-based storage
- **os**: File system operations and environment variable access
- **datetime/timedelta**: Match scheduling and time-based validations (24-hour reschedule window)
- **random**: Map and mode selection randomization

## Environment Management
- **python-dotenv**: Loads environment variables from `.env` file
- **Purpose**: Secure token management (DISCORD_BOT_TOKEN) outside of source code
- **Required Variable**: `DISCORD_BOT_TOKEN` for bot authentication

## Discord Server Configuration
- **Required Bot Permissions**: Administrator (or specific permissions for roles, channels, messages)
- **Required Gateway Intents**: Presence, Server Members, Message Content
- **Server Structure Dependencies**: Expects specific channel IDs for schedules, results, standings, and disputes to exist

## Asset Dependencies
- **Custom Emojis**: Server must have specific custom emojis uploaded with matching IDs
- **Team Logos**: Expects URL inputs for team logos (external image hosting required)