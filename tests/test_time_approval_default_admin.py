"""Ensure the approval fallback discovers administrators by mapped role data."""

from datetime import datetime, timedelta

from app import db
from app.models import TimeEntry
from app.models.time_entry_approval import ApprovalStatus, TimeEntryApproval
from app.services.time_approval_service import TimeApprovalService


def test_request_without_policy_routes_to_active_admin(app, user, admin_user, project):
    entry = TimeEntry(
        user_id=user.id,
        project_id=project.id,
        start_time=datetime.utcnow() - timedelta(hours=2),
        end_time=datetime.utcnow() - timedelta(hours=1),
        source="manual",
        billable=True,
    )
    db.session.add(entry)
    db.session.commit()

    service = TimeApprovalService()
    assert admin_user.id in service._get_approvers_for_entry(entry)

    result = service.request_approval(entry.id, user.id)
    assert result["success"] is True
    approval = TimeEntryApproval.query.filter_by(time_entry_id=entry.id).one()
    assert approval.status == ApprovalStatus.PENDING
    pending = service.get_pending_approvals(admin_user.id)
    assert any(item.id == approval.id for item in pending)
