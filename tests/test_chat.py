import os
os.environ['SECRET_KEY'] = 'test-secret-key-with-at-least-32-characters'

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base, get_db
from app.main import app

@pytest.fixture
def client(tmp_path):
    engine = create_engine(f'sqlite:///{tmp_path / "test.db"}', connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    def override():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db] = override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    engine.dispose()

def auth(client, username='student'):
    credentials = {'username': username, 'password': 'password123'}
    assert client.post('/auth/register', json=credentials).status_code == 201
    token = client.post('/auth/login', json=credentials).json()['access_token']
    return {'Authorization': f'Bearer {token}'}

def test_session_and_message_history(client):
    headers = auth(client)
    session = client.post('/chat/session', headers=headers)
    assert session.status_code == 201
    session_id = session.json()['id']
    response = client.post('/chat/message', headers=headers, json={'session_id': session_id, 'text': 'Как оформить возврат?'})
    assert response.status_code == 200
    messages = client.get(f'/chat/history/{session_id}', headers=headers).json()
    assert [message['sender'] for message in messages] == ['user', 'bot']
    assert messages[1]['text'] == response.json()['reply']

def test_session_is_private(client):
    first = auth(client, 'first')
    session_id = client.post('/chat/session', headers=first).json()['id']
    second = auth(client, 'second')
    assert client.get(f'/chat/history/{session_id}', headers=second).status_code == 404
    assert client.get(f'/chat/history/{session_id}').status_code == 401

def test_empty_message_rejected(client):
    headers = auth(client)
    session_id = client.post('/chat/session', headers=headers).json()['id']
    assert client.post('/chat/message', headers=headers, json={'session_id': session_id, 'text': '   '}).status_code == 422
    assert client.get(f'/chat/history/{session_id}', headers=headers).json() == []
