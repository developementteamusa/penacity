from fastapi.testclient import TestClient
from main import app
from types import SimpleNamespace
from pymongo.errors import PyMongoError

class FakeCollection:
    def __init__(self): self.docs = []
    def insert_one(self, doc):
        self.docs.append(doc)
        return SimpleNamespace(inserted_id="test-id")

def test_submissions():
    db = {k:FakeCollection() for k in ("career_applications","quote_requests","contact_messages")}
    with TestClient(app) as c:
        app.state.db = db
        base = dict(first_name="Test",last_name="User",email="test@example.com",phone="555-0100",message="Test only",consent=True)
        assert c.post("/api/careers",json={**base,"position":"Other","resume_url":""}).status_code == 201
        assert c.post("/api/quote",json={**base,"organization":"Test Org","service":"Other / Not sure"}).status_code == 201
        assert c.post("/api/contact",json={**base,"organization":"Test Org"}).status_code == 201
        assert c.post("/api/careers",json={**base,"position":"Other","consent":False}).status_code == 422
        assert c.post("/api/careers",json={**base,"position":"Other","website":"spam"}).status_code == 422
        assert all(len(v.docs)==1 for v in db.values())

def test_database_error():
    class Unavailable:
        def insert_one(self, doc):
            raise PyMongoError("unavailable")
    with TestClient(app) as c:
        app.state.db = {"quote_requests":Unavailable()}
        response = c.post("/api/quote",json=dict(first_name="Test",last_name="User",email="test@example.com",phone="555-0100",message="Test",consent=True,organization="Test Org",service="Other / Not sure"))
        assert response.status_code == 503
        assert c.post("/api/quote",content="invalid").status_code == 415
