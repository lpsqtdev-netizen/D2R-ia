"""Minimal allow-listed keyboard controller. It never clicks or moves the mouse."""
from pynput.keyboard import Controller, Key

class SafeController:
    def __init__(self, allowed_keys):
        self.allowed = {str(k) for k in allowed_keys}
        self.keyboard = Controller()

    def tap(self, key_name):
        key_name = str(key_name)
        if key_name not in self.allowed:
            raise ValueError(f"Touche non autorisée : {key_name!r}")
        key = getattr(Key, key_name[4:], None) if key_name.startswith("Key.") else key_name
        if key is None:
            raise ValueError(f"Touche spéciale inconnue : {key_name}")
        self.keyboard.press(key)
        self.keyboard.release(key)
