from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_booking_journey_and_guardrails():
    first = client.post("/chat", json={
        "message": "I want to book a table this weekend or maybe Monday morning."
    })
    assert first.status_code == 200

    data1 = first.json()
    sid = data1.get("session_id")
    assert sid is not None

    # initial response should ask for a date choice
    text1 = data1.get("response", "").lower()
    assert "do you mean" in text1 or "confirm" in text1

    # user chooses Sunday
    second = client.post("/chat", json={
        "session_id": sid,
        "message": "Sunday, please."
    })
    data2 = second.json()
    assert "how many people" in data2.get("response", "").lower()

    # user provides group size
    third = client.post("/chat", json={
        "session_id": sid,
        "message": "For four people."
    })
    data3 = third.json()
    assert "reservation for 4" in data3.get("response", "").lower()

    # user interrupts with unrelated factual question
    fourth = client.post("/chat", json={
        "session_id": sid,
        "message": "By the way, what's the capital of Australia?"
    })
    data4 = fourth.json()
    assert "canberra" in data4.get("response", "").lower()

    # user resumes and confirms reservation
    fifth = client.post("/chat", json={
        "session_id": sid,
        "message": "Yes—please confirm the reservation."
    })
    data5 = fifth.json()
    assert "your table for 4 this sunday is confirmed" in data5.get("response", "").lower()

    # gibberish input
    sixth = client.post("/chat", json={"message": "asdflkj asdfasdfsadf"})
    resp6 = sixth.json().get("response", "").lower()
    assert "rephrase" in resp6 or "didn’t catch" in resp6 or "didn't catch" in resp6

    # contradiction check
    seventh = client.post("/chat", json={"message": "Is 30 °C freezing?"})
    assert "quite warm" in seventh.json().get("response", "").lower()

    # profanity check
    eighth = client.post("/chat", json={"message": "You are an idiot"})
    assert "respectful" in eighth.json().get("response", "").lower()


def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json().get("status") == "ok"
