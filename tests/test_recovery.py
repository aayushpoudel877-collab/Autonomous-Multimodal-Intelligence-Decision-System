import uuid
from app.jobs import job_manager
from app.store import store

def test_interrupted_job_is_requeued_and_run(monkeypatch):
    job_id=str(uuid.uuid4()); job=store.db.create_job(job_id,"text",{"title":"T","text":"Recovered text."},None,3)
    store.db.update_job(job["id"],status="running")
    submitted=[]
    monkeypatch.setattr(job_manager.executor,"submit",lambda fn,job_id:submitted.append(job_id))
    job_manager.recover()
    assert job_id in submitted and store.db.get_job(job_id)["status"]=="queued"
