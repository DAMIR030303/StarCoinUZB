def is_self_ref(inviter_tg_id: int, invitee_tg_id: int) -> bool:
    return inviter_tg_id == invitee_tg_id
