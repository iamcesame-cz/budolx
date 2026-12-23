import pytest
from app.core.state_machine import (
    TaskStateMachine,
    TaskStatus,
    TransitionType,
    StateMachineError,
)


class TestTaskStateMachine:
    def setup_method(self):
        self.sm = TaskStateMachine(max_retries=3)

    # Valid transitions
    def test_new_to_in_progress(self):
        new_status = self.sm.execute_transition(TaskStatus.NEW, TransitionType.START)
        assert new_status == TaskStatus.IN_PROGRESS

    def test_in_progress_to_awaiting_approval(self):
        new_status = self.sm.execute_transition(TaskStatus.IN_PROGRESS, TransitionType.REQUEST_APPROVAL)
        assert new_status == TaskStatus.AWAITING_APPROVAL

    def test_awaiting_approval_to_approved(self):
        new_status = self.sm.execute_transition(TaskStatus.AWAITING_APPROVAL, TransitionType.APPROVE)
        assert new_status == TaskStatus.APPROVED

    def test_awaiting_approval_to_blocked(self):
        new_status = self.sm.execute_transition(TaskStatus.AWAITING_APPROVAL, TransitionType.REJECT)
        assert new_status == TaskStatus.BLOCKED

    def test_approved_to_in_progress(self):
        new_status = self.sm.execute_transition(TaskStatus.APPROVED, TransitionType.START)
        assert new_status == TaskStatus.IN_PROGRESS

    def test_in_progress_to_completed(self):
        new_status = self.sm.execute_transition(TaskStatus.IN_PROGRESS, TransitionType.COMPLETE)
        assert new_status == TaskStatus.COMPLETED

    def test_in_progress_to_failed(self):
        new_status = self.sm.execute_transition(TaskStatus.IN_PROGRESS, TransitionType.FAIL)
        assert new_status == TaskStatus.FAILED

    def test_in_progress_to_blocked(self):
        new_status = self.sm.execute_transition(TaskStatus.IN_PROGRESS, TransitionType.BLOCK)
        assert new_status == TaskStatus.BLOCKED

    def test_cancel_from_new(self):
        new_status = self.sm.execute_transition(TaskStatus.NEW, TransitionType.CANCEL)
        assert new_status == TaskStatus.CANCELLED

    def test_cancel_from_in_progress(self):
        new_status = self.sm.execute_transition(TaskStatus.IN_PROGRESS, TransitionType.CANCEL)
        assert new_status == TaskStatus.CANCELLED

    def test_cancel_from_awaiting_approval(self):
        new_status = self.sm.execute_transition(TaskStatus.AWAITING_APPROVAL, TransitionType.CANCEL)
        assert new_status == TaskStatus.CANCELLED

    def test_retry_from_failed(self):
        new_status = self.sm.execute_transition(TaskStatus.FAILED, TransitionType.RETRY)
        assert new_status == TaskStatus.NEW

    def test_retry_from_blocked(self):
        new_status = self.sm.execute_transition(TaskStatus.BLOCKED, TransitionType.RECOVER)
        assert new_status == TaskStatus.NEW

    def test_retry_from_completed(self):
        new_status = self.sm.execute_transition(TaskStatus.COMPLETED, TransitionType.RETRY)
        assert new_status == TaskStatus.NEW

    # Invalid transitions
    def test_invalid_new_to_completed(self):
        with pytest.raises(StateMachineError):
            self.sm.execute_transition(TaskStatus.NEW, TransitionType.COMPLETE)

    def test_invalid_awaiting_to_completed(self):
        with pytest.raises(StateMachineError):
            self.sm.execute_transition(TaskStatus.AWAITING_APPROVAL, TransitionType.COMPLETE)

    def test_invalid_completed_to_in_progress(self):
        with pytest.raises(StateMachineError):
            self.sm.execute_transition(TaskStatus.COMPLETED, TransitionType.START)

    # Approval requirement
    def test_approve_requires_approval_flag(self):
        assert self.sm.requires_approval(TaskStatus.AWAITING_APPROVAL, TransitionType.APPROVE) is True

    def test_reject_requires_approval_flag(self):
        assert self.sm.requires_approval(TaskStatus.AWAITING_APPROVAL, TransitionType.REJECT) is True

    def test_start_no_approval(self):
        assert self.sm.requires_approval(TaskStatus.NEW, TransitionType.START) is False

    def test_complete_no_approval(self):
        assert self.sm.requires_approval(TaskStatus.IN_PROGRESS, TransitionType.COMPLETE) is False

    # Max retries
    def test_max_retries_enforced(self):
        sm = TaskStateMachine(max_retries=2)
        # First retry ok
        sm.execute_transition(TaskStatus.FAILED, TransitionType.RETRY, retry_count=0)
        # Second retry ok
        sm.execute_transition(TaskStatus.FAILED, TransitionType.RETRY, retry_count=1)
        # Third retry should fail
        with pytest.raises(StateMachineError) as exc:
            sm.execute_transition(TaskStatus.FAILED, TransitionType.RETRY, retry_count=2)
        assert "Max retries" in str(exc.value)

    # Valid transitions query
    def test_get_valid_transitions(self):
        transitions = self.sm.get_valid_transitions(TaskStatus.NEW)
        assert TransitionType.START in transitions
        assert TransitionType.CANCEL in transitions
        assert TransitionType.COMPLETE not in transitions

    # Terminal states
    def test_is_terminal(self):
        assert self.sm.is_terminal(TaskStatus.COMPLETED) is True
        assert self.sm.is_terminal(TaskStatus.CANCELLED) is True
        assert self.sm.is_terminal(TaskStatus.IN_PROGRESS) is False
        assert self.sm.is_terminal(TaskStatus.FAILED) is False