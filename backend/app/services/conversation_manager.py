class ConversationManager:

    def __init__(self):
        self.history = []
        self.language = "English"

    def add_message(self, role, message):
        self.history.append({
            "role": role,
            "message": message
        })

    def get_history(self):
        return self.history

    def set_language(self, language):
        self.language = language

    def get_language(self):
        return self.language

    def clear_history(self):
        self.history = []