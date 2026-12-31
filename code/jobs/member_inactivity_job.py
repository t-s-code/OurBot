# jobs/member_inactivity_job.py

import asyncio
from datetime import datetime, time, timedelta
try:
    from zoneinfo import ZoneInfo
except ImportError:
    from backports.zoneinfo import ZoneInfo


from models.database.member_activity import MemberActivityStatus

class MemberInactivityJob:
    _EASTERN_TZ = ZoneInfo("America/New_York")
    _RUN_TIME = time(hour=20, minute=0)

    def __init__(self, database, config, member_service, logger):
        self._database = database
        self._config = config
        self._member_service = member_service
        self._logger = logger

    async def run(self):
        while True:
            await asyncio.sleep(self._seconds_until_next_run())
            async with self._database.get_job_lock():
              print("MemberInactivityJob running")
              await self._convert_members()
              print("MemberInactivityJob finished")

    def _seconds_until_next_run(self):
        now = datetime.now(self._EASTERN_TZ)
        next_run = datetime.combine(now.date(), self._RUN_TIME, tzinfo=self._EASTERN_TZ)
        if next_run <= now:
            next_run += timedelta(days=1)
        return (next_run - now).total_seconds()

    async def _convert_members(self):
        cutoff_days = self._config.member_inactivity_config.convert_after_days
        now = datetime.now(self._EASTERN_TZ)
        inactive_cutoff = now - timedelta(days=cutoff_days)

        records = await self._database.get_member_activities()
        stale_records = [
            r for r in records
            if r.status == MemberActivityStatus.ACTIVE
            and r.last_seen_message_timestamp <= inactive_cutoff
        ]

        for record in stale_records:
            days_since_last_post = (now - record.last_seen_message_timestamp).days
            await self._handle_inactive_member(record, days_since_last_post)

        await self._database.flush_updates()

    async def _handle_inactive_member(self, record, days):
        roles = self._member_service.get_roles(record.member_id)
        member_label = f"{record.member_name} ({record.member_id})"
        inactivity_config = self._config.member_inactivity_config

        if roles is None:
            self._logger.log(f"{member_label} is no longer in our server, deleting their member activity record")
            await self._database.delete_member_activity(record.member_id)
        elif inactivity_config.inactive_member_role_id in roles:
            await self._logger.warn(
                f"Member's activity record shows active but they have the inactive role. "
                f"Updating their record to match their actual roles. {member_label}"
            )
            await self._database.upsert_record(record.replace_status(MemberActivityStatus.INACTIVE))
        elif inactivity_config.established_member_role_id in roles:
            await self._logger.warn(f"Established member hasn't posted in {days} days. {member_label}")
        elif inactivity_config.member_role_id in roles:
            await self._logger.warn(f"Converting member to inactive due to not posting in {days} days. {member_label}")
            await self._member_service.update_roles(
                record.member_id,
                roles_to_remove=[inactivity_config.member_role_id],
                roles_to_add=[inactivity_config.inactive_member_role_id]
            )
            await self._database.upsert_record(record.replace_status(MemberActivityStatus.INACTIVE))
        else:
            await self._logger.warn(f"Expected member to have at least one role. {member_label}")
