from datetime import datetime

from src.database.database import SessionLocal, Base, engine
from src.database.models import Review, ReviewAudit
from sqlalchemy.exc import IntegrityError

# Create tables
Base.metadata.create_all(bind=engine)


def review_to_dict(review):

    return {
        "review_id": review.review_id,
        "claim_id": review.claim_id,
        "thread_id": review.thread_id,
        "status": review.status,
        "recommendation": review.recommendation,
        "reviewer_id": review.reviewer_id,
        "decision": review.decision,
        "reason": review.reason,
        "created_at": str(review.created_at) if review.created_at else None,
        "decided_at": str(review.decided_at) if review.decided_at else None
    }


def save_review(review_id, claim_id, thread_id, recommendation):

    with SessionLocal() as db:

        existing = db.query(Review).filter(Review.claim_id == claim_id).first()

        if existing:
            return False

        review = Review(
            review_id=review_id,
            claim_id=claim_id,
            thread_id=thread_id,
            status="pending_human_review",
            recommendation=recommendation,
        )

        db.add(review)

        try:
            db.commit()
            return True

        except IntegrityError:
            db.rollback()
            return False


def get_review(review_id):

    with SessionLocal() as db:

        review = db.get(Review, review_id)

        if not review:
            return None

        return review_to_dict(review)


def get_pending_reviews():

    with SessionLocal() as db:

        reviews = db.query(Review).filter(
            Review.status == "pending_human_review"
        ).all()

        return [
            review_to_dict(review)
            for review in reviews
        ]


def get_claim_review(claim_id):

    with SessionLocal() as db:

        review = db.query(Review).filter(
            Review.claim_id == claim_id
        ).order_by(
            Review.created_at.desc(),
            Review.review_id.desc()
        ).first()

        if not review:
            return None

        return review_to_dict(review)


def save_decision(review_id, reviewer_id, decision, reason):

    with SessionLocal() as db:

        review = db.get(Review, review_id)

        if not review:
            return False

        if review.status != "pending_human_review":
            return False

        review.status = "reviewed"
        review.reviewer_id = reviewer_id
        review.decision = decision
        review.reason = reason
        review.decided_at = datetime.now()

        db.commit()

        return True


def save_audit(
    review_id,
    claim_id,
    reviewer_id,
    decision,
    old_status,
    new_status,
    reason,
    original_recommendation,
    revised_recommendation
):

    with SessionLocal() as db:

        audit = ReviewAudit(
            review_id=review_id,
            claim_id=claim_id,
            reviewer_id=reviewer_id,
            decision=decision,
            old_status=old_status,
            new_status=new_status,
            reason=reason,
            original_recommendation=original_recommendation,
            revised_recommendation=revised_recommendation
        )

        db.add(audit)
        db.commit()


def get_audit(claim_id):

    with SessionLocal() as db:

        records = db.query(ReviewAudit).filter(
            ReviewAudit.claim_id == claim_id
        ).order_by(ReviewAudit.id).all()

        return [
            {
                "id": record.id,
                "review_id": record.review_id,
                "claim_id": record.claim_id,
                "reviewer_id": record.reviewer_id,
                "decision": record.decision,
                "old_status": record.old_status,
                "new_status": record.new_status,
                "reason": record.reason,
                "original_recommendation": record.original_recommendation,
                "revised_recommendation": record.revised_recommendation,
                "created_at": str(record.created_at)
            }
            for record in records
        ]
