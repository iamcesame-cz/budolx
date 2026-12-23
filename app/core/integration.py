from __future__ import annotations
from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy.orm import Session

from app.core.state_machine import TaskStateMachine, TaskStatus, TransitionType, StateMachineError
from app.core.approval_engine import ApprovalEngine, get_approval_engine, ApprovalTierEnum, ApprovalEngineError
from app.core.audit import AuditService, get_audit_service
from app.core.redaction import Redactor, DEFAULT_REDACTOR, redact_before_storage, redact_before_external
from app.models.task import Task, TaskStatus as DBTaskStatus
from app.models.approval import Approval, ApprovalDecision


class DeterministicCore:
    def __init__(self, db: Session):
        self.db = db
        self.state_machine = TaskStateMachine()
        self.approval_engine = get_approval_engine(db)
        self.audit = get_audit_service(db)
        self.redactor = DEFAULT_REDACTOR

    def create_task(self, task_type: str, input_data: Dict[str, Any], actor: str = "system") -> Task:
        input_data = redact_before_storage(input_data, "task_input")
        task = Task(type=task_type, status=DBTaskStatus.NEW, input=input_data, dependencies=[])
        self.db.add(task)
        self.db.flush()

        self.audit.log_task_created(actor, task.id, task_type)
        return task

    def start_task(self, task_id: int, actor: str) -> Task:
        task = self.db.get(Task, task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        try:
            new_status = self.state_machine.execute_transition(
                TaskStatus(task.status.value), TransitionType.START
            )
        except StateMachineError as e:
            raise ValueError(f"Cannot start task: {e.message}")

        old_status = task.status
        task.status = DBTaskStatus(new_status)
        self.db.flush()

        self.audit.log_task_status_changed(actor, task_id, old_status, new_status.value)
        return task

    def request_approval(
        self, task_id: int, tier: ApprovalTierEnum, action_summary: str, actor: str
    ) -> Task:
        task = self.db.get(Task, task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        # First transition to AWAITING_APPROVAL
        try:
            new_status = self.state_machine.execute_transition(
                TaskStatus(task.status.value), TransitionType.REQUEST_APPROVAL
            )
        except StateMachineError as e:
            raise ValueError(f"Cannot request approval: {e.message}")

        old_status = task.status
        task.status = DBTaskStatus(new_status)
        self.db.flush()

        # Create approval - engine auto-approves tiers 1-3
        result = self.approval_engine.create_approval(task_id, tier, action_summary)

        # If auto-approved, immediately transition to APPROVED
        if result.approved:
            try:
                approved_status = self.state_machine.execute_transition(
                    TaskStatus(task.status.value), TransitionType.APPROVE
                )
                old_status = task.status
                task.status = DBTaskStatus(approved_status)
                self.db.flush()
                self.audit.log_task_status_changed(actor, task.id, old_status, approved_status.value)
            except StateMachineError as e:
                raise ValueError(f"Cannot auto-approve task: {e.message}")
        else:
            self.audit.log_task_status_changed(actor, task_id, old_status, new_status.value)

        return task

    def process_approval_decision(
        self, approval_id: int, decision: ApprovalDecision, owner: str, reason: Optional[str] = None
    ) -> Task:
        result = self.approval_engine.decide_approval(approval_id, decision, owner, reason)
        approval = self.db.get(Approval, result.approval_id)
        task = self.db.get(Task, approval.task_id)

        if decision == ApprovalDecision.APPROVED:
            try:
                new_status = self.state_machine.execute_transition(
                    TaskStatus(task.status.value), TransitionType.APPROVE
                )
                old_status = task.status
                task.status = DBTaskStatus(new_status)
                self.db.flush()
                self.audit.log_task_status_changed(owner, task.id, old_status, new_status.value)
            except StateMachineError as e:
                raise ValueError(f"Cannot approve task: {e.message}")
        else:
            try:
                new_status = self.state_machine.execute_transition(
                    TaskStatus(task.status.value), TransitionType.REJECT
                )
                old_status = task.status
                task.status = DBTaskStatus(new_status)
                self.db.flush()
                self.audit.log_task_status_changed(owner, task.id, old_status, new_status.value)
            except StateMachineError as e:
                raise ValueError(f"Cannot reject task: {e.message}")

        return task

    def complete_task(self, task_id: int, output: Dict[str, Any], actor: str) -> Task:
        task = self.db.get(Task, task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        try:
            new_status = self.state_machine.execute_transition(
                TaskStatus(task.status.value), TransitionType.COMPLETE
            )
        except StateMachineError as e:
            raise ValueError(f"Cannot complete task: {e.message}")

        output = redact_before_storage(output, "task_output")
        old_status = task.status
        task.status = DBTaskStatus(new_status)
        task.output = output
        self.db.flush()

        self.audit.log_task_status_changed(actor, task_id, old_status, new_status.value)
        return task

    def fail_task(self, task_id: int, error: str, actor: str) -> Task:
        task = self.db.get(Task, task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        try:
            new_status = self.state_machine.execute_transition(
                TaskStatus(task.status.value), TransitionType.FAIL
            )
        except StateMachineError as e:
            raise ValueError(f"Cannot fail task: {e.message}")

        old_status = task.status
        task.status = DBTaskStatus(new_status)
        task.error_message = redact_before_storage(error, "task_error")
        self.db.flush()

        self.audit.log_task_status_changed(actor, task_id, old_status, new_status.value)
        return task

    def retry_task(self, task_id: int, actor: str) -> Task:
        task = self.db.get(Task, task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        try:
            new_status = self.state_machine.execute_transition(
                TaskStatus(task.status.value), TransitionType.RETRY, retry_count=task.retry_count
            )
        except StateMachineError as e:
            raise ValueError(f"Cannot retry task: {e.message}")

        old_status = task.status
        task.status = DBTaskStatus(new_status)
        task.retry_count += 1
        task.error_message = None
        self.db.flush()

        self.audit.log_task_status_changed(actor, task_id, old_status, new_status.value)
        return task

    def cancel_task(self, task_id: int, actor: str) -> Task:
        task = self.db.get(Task, task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        try:
            new_status = self.state_machine.execute_transition(
                TaskStatus(task.status.value), TransitionType.CANCEL
            )
        except StateMachineError as e:
            raise ValueError(f"Cannot cancel task: {e.message}")

        old_status = task.status
        task.status = DBTaskStatus(new_status)
        self.db.flush()

        self.audit.log_task_status_changed(actor, task_id, old_status, new_status.value)
        return task

    def check_expired_approvals(self) -> List[int]:
        expired = self.approval_engine.check_expired_approvals()
        task_ids = []
        for approval in expired:
            task = self.db.get(Task, approval.task_id)
            if task:
                task.status = DBTaskStatus(TaskStatus.BLOCKED)
                task_ids.append(task.id)
        return task_ids

    def log_agent_action(
        self, agent_role: str, task_id: int, action_type: str, metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        metadata = redact_before_storage(metadata or {}, "agent_action")
        self.audit.log_agent_action("system", agent_role, task_id, action_type, metadata)

    def redact_for_external(self, data: Any, provider: str = "openrouter") -> Any:
        return redact_before_external(data, provider)


def get_core(db: Session) -> DeterministicCore:
    return DeterministicCore(db)