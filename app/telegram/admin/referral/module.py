"""Package entry point for the admin referral settings module."""

from app.telegram.admin.referral import callbacks, messages

MODULE_NAME = "admin.referral"
MODULE_ENABLED = True
MODULE_ORDER = 1010
MODULE_DESCRIPTION = "Admin settings for the referral (invite → free config) feature"

_registered_clients: set[int] = set()


def setup(client):
    client_id = id(client)
    if client_id in _registered_clients:
        return
    messages.register(client)
    callbacks.register(client)
    _registered_clients.add(client_id)
