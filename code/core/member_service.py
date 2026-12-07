# core/member_service.py

import discord

class MemberService:
    def __init__(self, discord_client, config):
        self._discord_client = discord_client
        self._config = config

    def get_roles(self, user_id):
        guild = self._discord_client.get_guild(self._config.server_id)
        member = guild.get_member(user_id)
        if member is None:
            return None
        return [role.id for role in member.roles]

    async def update_roles(self, user_id, roles_to_remove, roles_to_add):
        if self._config.dry_run:
            print(f"[DRY RUN] Would update roles for user_id={user_id}: remove={roles_to_remove}, add={roles_to_add}")
            return

        guild = self._discord_client.get_guild(self._config.server_id)
        member = guild.get_member(user_id)

        if roles_to_remove:
            await member.remove_roles(*[discord.Object(id=role_id) for role_id in roles_to_remove])
        if roles_to_add:
            await member.add_roles(*[discord.Object(id=role_id) for role_id in roles_to_add])
