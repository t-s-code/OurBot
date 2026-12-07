# jobs/member_inactivity_job.py

class MemberInactivityJob:
    def __init__(self, discord_client, database, config):
        self._discord_client = discord_client
        self._database = database
        self._config = config
        # TODO 5 - pass member service & remove discord_client param

    async def run(self):
        # TODO 5 - implement
        # read all member activity records from db
        # inactive_date = today - convert_after_days
        # filter down to only records where the member is active and the last post date <= inactive_date
        # for each record:
            # member_service.get_roles(member's user_id)
            # if they are no longer in the guild:
                # logger.log("NAME (USERNAME - ID) is no longer in our server, deleting their member activity record")
                # delete their record
            # elif they have the inactive member role:
                # logger.warn("Member's activity record shows active but they have the inactive role. Updating their record to match their actual roles. NAME (USERNAME - ID)")
                # Uodate the record to show they are already inactive
            # elif they have established member role:
                # logger.warn("Established member hasn't posted in DAYS days. NAME (USERNAME - ID)")
            # elif they have the member role:
                # logger.warn("Converting member to inactive due to not posting in DAYS days. NAME (USERNAME - ID)")
                # member_service.update_roles(userid, roles_to_remove=[member_role_id], roles_to_add=[inactive_member_role_id])
                # update their member activity record in the db
            # else they somehow dont have any of the roles:
                # logger.warn("Expected member to have at least one role. NAME (USERNAME - ID)")
        # do this with a couple of helper methods, like the other job, so this method is easy to read
        # also keep it mostly DRY unless it kills readability to reduce repitition
        pass
