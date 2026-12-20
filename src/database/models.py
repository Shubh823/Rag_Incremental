from datetime import datetime

from sqlalchemy import Column, Integer, String, ForeignKey, JSON, DateTime

from src.database.database import Base

# ==================================================
# Chat
# ==================================================


class Chat(Base):

    __tablename__ = "chats"

    id = Column(Integer, primary_key=True)
    user_id = Column(String)
    title = Column(String)


# ==================================================
# Message
# ==================================================


class Message(Base):

    __tablename__ = "messages"

    id = Column(Integer, primary_key=True)
    chat_id = Column(Integer, ForeignKey("chats.id"))
    role = Column(String)
    content = Column(String)


# ==================================================
# Claim
# ==================================================


class Claim(Base):

    __tablename__ = "claims"

    claim_id = Column(String, primary_key=True)

    policy_number = Column(String)
    incident_date = Column(String)
    claim_status = Column(String)

    vehicle_type = Column(String)
    damage_type = Column(String)
    severity = Column(String)

    reported_description = Column(String)
    estimated_damage_amount = Column(Integer)

    assigned_team = Column(String)

    evidence_present = Column(JSON)
    evidence_missing = Column(JSON)

    preliminary_assessment = Column(JSON, nullable=True)

    user_id = Column(String, default="user_01")


# ==================================================
# Human Review
# ==================================================


class Review(Base):

    __tablename__ = "reviews"

    review_id = Column(String, primary_key=True)

    # Only one review is allowed per claim
    claim_id = Column(String, unique=True, nullable=False)

    thread_id = Column(String)
    status = Column(String)
    recommendation = Column(String)
    reviewer_id = Column(String)
    decision = Column(String)
    reason = Column(String)

    created_at = Column(DateTime, default=datetime.now)
    decided_at = Column(DateTime)


# ==================================================
# Review Audit
# ==================================================


class ReviewAudit(Base):

    __tablename__ = "review_audit"

    id = Column(Integer, primary_key=True)

    review_id = Column(String)
    claim_id = Column(String)
    reviewer_id = Column(String)
    decision = Column(String)

    old_status = Column(String)
    new_status = Column(String)
    reason = Column(String)

    original_recommendation = Column(String)
    revised_recommendation = Column(String)

    created_at = Column(DateTime, default=datetime.now)


# we have two review tables becouse, if suppose the claim was rejected and again sen for review so the review table was
# show the currunt state if review while review audit was to save all the chnages happen to review and when all
# changes happen Since our current KnowledgeHub supports:

# One reviewer
# One decision per review
# No repeated review cycles
# No override


# 3. Why keeping two tables is better

# The important difference is:

# Review = Current state

# ReviewAudit = Historical record

# Suppose we later support:

# Reviewer requests additional documents.
# Officer submits missing documents.
# Reviewer examines the claim again.
# Reviewer approves or rejects it.
