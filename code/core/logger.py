# core/logger.py

class Logger:
    def __init__(self, discord_client, config):
        self._discord_client = discord_client
        self._config = config

    def log(self, text):
        print(text)

    async def warn(self, text):
        self.log(text)
        if self._config.dry_run:
            print(f"[DRY RUN] Would warn in log channel: {text}")
            return

        channel = self._discord_client.get_channel(self._config.log_channel_id)
        await channel.send(text)
