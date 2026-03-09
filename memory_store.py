# memory_store.py

sessions = {}

def get_session_history(session_id: str):
    if session_id not in sessions:
        sessions[session_id] = []
    return sessions[session_id]

def append_message(session_id: str, role: str, content: str):
    sessions.setdefault(session_id, []).append(
        {"role": role, "content": content}
    )