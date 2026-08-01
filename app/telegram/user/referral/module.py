"""Package entry point for the user referral module."""

from app.telegram.user.referral import callbacks, messages

MODULE_NAME = "user.referral"
MODULE_ENABLED = True
MODULE_ORDER = 1000
MODULE_DESCRIPTION = "User referral (invite friends → free config) flow"

_registered_clients: set[int] = set()


def setup(client):
    client_id = id(client)
    if client_id in _registered_clients:
        return
    messages.register(client)
    callbacks.register(client)
    _registered_clients.add(client_id)
