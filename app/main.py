from fastapi import FastAPI
from pydantic import BaseModel

from app.session_store import store
from app.guardrails import contains_profanity, is_gibberish, detect_temperature_contradiction
from app.nlu import (
    detect_intent,
    extract_time_candidates,
    resolve_choice_from_text,
    extract_party_size,
    find_fact_answer
)
from app.knowledge import MINI_FACTS


app = FastAPI(title="Codiste Chatbot")

# simple health flags
NLU_READY = True
KB_READY = bool(MINI_FACTS)
GUARDRAILS_READY = True


class ChatRequest(BaseModel):
    message: str
    session_id: str = None


@app.get("/healthz")
def healthz():
    if NLU_READY and KB_READY and GUARDRAILS_READY:
        return {"status": "ok"}
    return {"status": "error"}


@app.post("/chat")
def chat(req: ChatRequest):
    # prepare or create session
    sid = store.ensure(req.session_id)
    session = store.get(sid)

    user_msg = (req.message or "").strip()
    session.history.append({"role": "user", "text": user_msg})

    # Guardrails
    # profanity check
    if contains_profanity(user_msg):
        reply = "Let’s keep our conversation respectful, please."
        session.history.append({"role": "bot", "text": reply})
        return {"session_id": sid, "response": reply}

    # gibberish check
    if is_gibberish(user_msg):
        reply = "I’m sorry, I didn’t catch that—could you rephrase?"
        session.history.append({"role": "bot", "text": reply})
        return {"session_id": sid, "response": reply}

    # contradiction check
    contradiction = detect_temperature_contradiction(user_msg)
    if contradiction:
        session.history.append({"role": "bot", "text": contradiction})
        return {"session_id": sid, "response": contradiction}

    # Knowledge-base lookup
    fact = find_fact_answer(user_msg)
    if fact:
        # if we were booking earlier and some slots are already filled
        if session.intent == "BookReservation" and (session.slots["date"] or session.slots["people"]):
            session.waiting_resume = True

        reply = fact + "."
        session.history.append({"role": "bot", "text": reply})
        return {"session_id": sid, "response": reply}

    # resume after answering a fact question
    if session.waiting_resume and session.slots["date"] and session.slots["people"]:
        session.waiting_resume = False
        reply = (
            "Now, back to your reservation—table for "
            + str(session.slots["people"])
            + " this "
            + str(session.slots["date"])
            + ". Should I confirm that?"
        )
        session.history.append({"role": "bot", "text": reply})
        return {"session_id": sid, "response": reply}

    intent = detect_intent(user_msg)

    # continue booking if already in flow or new booking detected
    if session.intent == "BookReservation" or intent == "BookReservation":
        session.intent = "BookReservation"

        # pick date if not known
        if not session.slots["date"]:
            new_candidates = extract_time_candidates(user_msg)

            # merge without duplicates
            for c in new_candidates:
                if c not in session.date_candidates:
                    session.date_candidates.append(c)

            # if multiple possible dates, ask for clarification
            if len(session.date_candidates) > 1:
                items = session.date_candidates
                options_text = ", ".join(items[:-1]) + ", or " + items[-1]
                reply = "Sure—just to confirm, do you mean " + options_text + "?"
                session.history.append({"role": "bot", "text": reply})
                return {"session_id": sid, "response": reply}

            # exactly one date candidate
            if len(session.date_candidates) == 1:
                only = session.date_candidates[0]
                clean_day = only.replace("this ", "").split()[0]
                session.slots["date"] = clean_day
                session.date_candidates = []

        # user answering a previously asked date clarification
        if session.date_candidates and not session.slots["date"]:
            chosen = resolve_choice_from_text(session.date_candidates, user_msg)
            if chosen:
                session.slots["date"] = chosen
                session.date_candidates = []

        # fallback direct day detection
        if not session.slots["date"]:
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            chosen = resolve_choice_from_text(days, user_msg)
            if chosen:
                session.slots["date"] = chosen

        if session.slots["date"] and not session.slots["people"]:
            size = extract_party_size(user_msg)
            if size:
                session.slots["people"] = size
            else:
                reply = (
                    "Great. How many people will be in your party on "
                    + str(session.slots["date"])
                    + "?"
                )
                session.history.append({"role": "bot", "text": reply})
                return {"session_id": sid, "response": reply}

        if session.slots["date"] and session.slots["people"]:
            lower = user_msg.lower()

            if (
                "yes" in lower
                or "confirm" in lower
                or "sure" in lower
                or "ok" in lower
                or "yeah" in lower
            ):
                reply = (
                    "Your table for "
                    + str(session.slots["people"])
                    + " this "
                    + str(session.slots["date"])
                    + " is confirmed. We’ll see you then!"
                )
                session.history.append({"role": "bot", "text": reply})
                store.reset(sid)
                return {"session_id": sid, "response": reply}

            reply = (
                "Perfect. Reservation for "
                + str(session.slots["people"])
                + " on "
                + str(session.slots["date"])
                + ". Anything else you’d like?"
            )
            session.history.append({"role": "bot", "text": reply})
            return {"session_id": sid, "response": reply}

    reply = "Hi! I can help you book a table. When would you like to come?"
    session.history.append({"role": "bot", "text": reply})
    return {"session_id": sid, "response": reply}
