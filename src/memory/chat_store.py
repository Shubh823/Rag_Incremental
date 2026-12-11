from sqlalchemy import select

from src.database.database import SessionLocal, Base, engine
from src.database.models import Chat, Message


# Create tables if they don't exist
Base.metadata.create_all(bind=engine)


def create_chat(user_id, title):

    with SessionLocal() as db:

        chat = Chat(user_id=user_id, title=title)

        db.add(chat)
        db.commit()
        db.refresh(chat)

        return chat.id


def get_chats(user_id):

    with SessionLocal() as db:

        chats = db.query(Chat).filter(
            Chat.user_id == user_id
        ).all()

        return [
            {
                "chat_id": chat.id,
                "title": chat.title
            }
            for chat in chats
        ]


def save_chat_message(user_id, chat_id, role, content):

    with SessionLocal() as db:

        chat = db.query(Chat).filter(
            Chat.id == chat_id,
            Chat.user_id == user_id
        ).first()

        if not chat:
            return False

        message = Message(
            chat_id=chat_id,
            role=role,
            content=content
        )

        db.add(message)
        db.commit()

        return True


def get_chat_messages(user_id, chat_id):

    with SessionLocal() as db:

        chat = db.query(Chat).filter(
            Chat.id == chat_id,
            Chat.user_id == user_id
        ).first()

        if not chat:
            return []

        messages = db.query(Message).filter(
            Message.chat_id == chat_id
        ).order_by(Message.id).all()

        return [
            {
                "role": message.role,
                "content": message.content
            }
            for message in messages
        ]