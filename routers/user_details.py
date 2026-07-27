class User:
    def __init__(self, user_id, role="user"):
        self.user_id = user_id
        self._role = role

    def get_role(self):
        """Return the user's role."""
        return self._role

    def set_role(self, role):
        """Update the user's role."""
        self._role = role

    def get_user_id(self):
        """Return the user ID."""
        return self.user_id


