import uuid


class Session:
    def __init__(self):
        self.intent = None
        self.slots = {"date": None, "people": None}
        self.date_candidates = []
        self.waiting_resume = False
        self.history = []

    def to_dict(self):
        return {
            "intent": self.intent,
            "slots": self.slots,
            "date_candidates": self.date_candidates,
            "waiting_resume": self.waiting_resume,
            "history": self.history,
        }


class InMemoryStore:
    def __init__(self):
        self._sessions = {}

    def create(self):
        sid = str(uuid.uuid4())
        self._sessions[sid] = Session()
        return sid

    def ensure(self, session_id):
        if not session_id or session_id not in self._sessions:
            return self.create()
        return session_id

    def get(self, session_id):
        sid = self.ensure(session_id)
        return self._sessions[sid]

    def reset(self, session_id):
        self._sessions[session_id] = Session()


store = InMemoryStore()
