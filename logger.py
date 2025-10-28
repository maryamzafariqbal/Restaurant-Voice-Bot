from datetime import datetime

def log_turn(user_text: str, intent: str, ents: dict, response: str):
    with open("conversation.log", "a", encoding="utf-8") as f:
        f.write(
            f"{datetime.now().isoformat()} | "
            f"user={user_text!r} | intent={intent} | ents={ents} | bot={response!r}\n"
        )
