from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.models import User, Document, Conversation, Message


# ── Users ──────────────────────────────────────────────────────────────────────

async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, **kwargs) -> User:
    user = User(**kwargs)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


# ── Documents ──────────────────────────────────────────────────────────────────

async def get_document(db: AsyncSession, document_id: str) -> Optional[Document]:
    result = await db.execute(select(Document).where(Document.document_id == document_id))
    return result.scalar_one_or_none()


async def list_documents(db: AsyncSession, tenant_id: str) -> list[Document]:
    result = await db.execute(select(Document).where(Document.tenant_id == tenant_id))
    return list(result.scalars().all())


async def create_document(db: AsyncSession, **kwargs) -> Document:
    doc = Document(**kwargs)
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return doc


async def update_document_status(db: AsyncSession, document_id: str, status: str, total_chunks: int = 0) -> None:
    doc = await get_document(db, document_id)
    if doc:
        doc.status = status
        if total_chunks:
            doc.total_chunks = total_chunks
        await db.commit()


# ── Conversations ──────────────────────────────────────────────────────────────

async def create_conversation(db: AsyncSession, **kwargs) -> Conversation:
    conv = Conversation(**kwargs)
    db.add(conv)
    await db.commit()
    await db.refresh(conv)
    return conv


async def get_conversation(db: AsyncSession, conversation_id: str) -> Optional[Conversation]:
    result = await db.execute(select(Conversation).where(Conversation.conversation_id == conversation_id))
    return result.scalar_one_or_none()


async def list_conversations(db: AsyncSession, user_id: int) -> list[Conversation]:
    result = await db.execute(select(Conversation).where(Conversation.user_id == user_id))
    return list(result.scalars().all())


# ── Messages ───────────────────────────────────────────────────────────────────

async def add_message(db: AsyncSession, **kwargs) -> Message:
    msg = Message(**kwargs)
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    return msg


async def get_messages(db: AsyncSession, conversation_id: int) -> list[Message]:
    result = await db.execute(
        select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at)
    )
    return list(result.scalars().all())
