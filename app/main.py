import logging
from time import perf_counter
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .database import get_db
from .models import ChatSession, Message, User
from .schemas import Credentials, UserOut, Token, SessionOut, ChatRequest, ChatResponse, MessageOut
from .security import password_hash, create_token, current_user
from .bot import reply_to

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('chat')
app = FastAPI(title='API чат-бота поддержки', version='1.0.0')

@app.middleware('http')
async def log_request(request: Request, call_next):
    start = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception('Ошибка %s %s', request.method, request.url.path)
        raise
    logger.info('%s %s %s %.3fs', request.method, request.url.path, response.status_code, perf_counter() - start)
    return response

@app.post('/auth/register', response_model=UserOut, status_code=201)
async def register(data: Credentials, db: Session = Depends(get_db)):
    user = User(username=data.username, password_hash=password_hash.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Пользователь уже существует')
    db.refresh(user)
    return user

@app.post('/auth/login', response_model=Token)
async def login(data: Credentials, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == data.username))
    if not user or not password_hash.verify(data.password, user.password_hash):
        raise HTTPException(401, 'Неверный логин или пароль')
    return Token(access_token=create_token(user.id))

def owned_session(session_id: int, user: User, db: Session) -> ChatSession:
    session = db.scalar(select(ChatSession).where(ChatSession.id == session_id, ChatSession.user_id == user.id))
    if not session:
        raise HTTPException(404, 'Сессия не найдена')
    return session

@app.post('/chat/session', response_model=SessionOut, status_code=201)
async def create_session(user: User = Depends(current_user), db: Session = Depends(get_db)):
    session = ChatSession(user_id=user.id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

@app.post('/chat/message', response_model=ChatResponse)
async def send_message(data: ChatRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    owned_session(data.session_id, user, db)
    reply = reply_to(data.text)
    db.add_all([Message(session_id=data.session_id, sender='user', text=data.text), Message(session_id=data.session_id, sender='bot', text=reply)])
    db.commit()
    return ChatResponse(reply=reply)

@app.get('/chat/history/{session_id}', response_model=list[MessageOut])
async def history(session_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    owned_session(session_id, user, db)
    return list(db.scalars(select(Message).where(Message.session_id == session_id).order_by(Message.id)))

app.mount('/', StaticFiles(directory=Path(__file__).resolve().parent.parent / 'web', html=True), name='web')
