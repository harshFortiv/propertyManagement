def is_super_admin(user) -> bool:
    return user.role == "super_admin"


def can_manage_property(user, property) -> bool:
    return is_super_admin(user) or (property.owner_id is not None and property.owner_id == user.id)
