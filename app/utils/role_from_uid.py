

async def site_role_from_uid(user_id: str):
    try:
        if user_id[0] == "c":
            return "customer"
        elif user_id[0] == "p":
            return "provider"
        else:
            return None
    except Exception as e:
        print(e)
        pass

