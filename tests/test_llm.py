import httpx
from app import llm
from app.config import settings
from app.schemas import Source

SRC=[Source(id="a",title="Policy",content="Refunds take 5 days.",metadata={})]

def reply(text):
    return httpx.Response(200,json={"choices":[{"message":{"content":text}}]})

def test_local_provider_makes_no_call(monkeypatch):
    monkeypatch.setattr(settings,"llm_provider","local")
    assert llm.grounded_answer("q",SRC)is None

def test_answer_retries_busy_then_returns_text(monkeypatch):
    monkeypatch.setattr(settings,"llm_provider","openai_compatible")
    monkeypatch.setattr(llm.time,"sleep",lambda s:None)
    calls=[]
    def handler(request):
        calls.append(request)
        return httpx.Response(503) if len(calls)==1 else reply("Refunds take 5 days [1].")
    answer,model=llm.grounded_answer("How long do refunds take?",SRC,transport=httpx.MockTransport(handler))
    assert answer=="Refunds take 5 days [1]." and len(calls)==2
    assert b"Refunds take 5 days." in calls[1].content

def test_client_error_falls_back(monkeypatch):
    monkeypatch.setattr(settings,"llm_provider","openai_compatible")
    assert llm.grounded_answer("q",SRC,transport=httpx.MockTransport(lambda r:httpx.Response(401)))is None
