from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import Optional, List, Dict, Set
from datetime import datetime


class TaskStatus(str, Enum):
    NEW = "NEW"
    IN_PROGRESS = "IN_PROGRESS"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    APPROVED = "APPROVED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"


class TransitionType(str, Enum):
    START = "start"
    REQUEST_APPROVAL = "request_approval"
    APPROVE = "approve"
    REJECT = "reject"
    COMPLETE = "complete"
    FAIL = "fail"
    BLOCK = "block"
    CANCEL = "cancel"
    RETRY = "retry"
    RECOVER = "recover"


@dataclass(frozen=True)
class TransitionRule:
    from_status: TaskStatus
    to_status: TaskStatus
    transition: TransitionType
    requires_approval: bool = False
    allowed_roles: Optional[List[str]] = None


VALID_TRANSITIONS: List[TransitionRule] = [
    TransitionRule(TaskStatus.NEW, TaskStatus.IN_PROGRESS, TransitionType.START),
    TransitionRule(TaskStatus.IN_PROGRESS, TaskStatus.AWAITING_APPROVAL, TransitionType.REQUEST_APPROVAL),
    TransitionRule(TaskStatus.AWAITING_APPROVAL, TaskStatus.APPROVED, TransitionType.APPROVE, requires_approval=True),
    TransitionRule(TaskStatus.AWAITING_APPROVAL, TaskStatus.BLOCKED, TransitionType.REJECT, requires_approval=True),
    TransitionRule(TaskStatus.APPROVED, TaskStatus.IN_PROGRESS, TransitionType.START),
    TransitionRule(TaskStatus.IN_PROGRESS, TaskStatus.COMPLETED, TransitionType.COMPLETE),
    TransitionRule(TaskStatus.IN_PROGRESS, TaskStatus.FAILED, TransitionType.FAIL),
    TransitionRule(TaskStatus.IN_PROGRESS, TaskStatus.BLOCKED, TransitionType.BLOCK),
    TransitionRule(TaskStatus.NEW, TaskStatus.CANCELLED, TransitionType.CANCEL),
    TransitionRule(TaskStatus.IN_PROGRESS, TaskStatus.CANCELLED, TransitionType.CANCEL),
    TransitionRule(TaskStatus.AWAITING_APPROVAL, TaskStatus.CANCELLED, TransitionType.CANCEL),
    TransitionRule(TaskStatus.FAILED, TaskStatus.NEW, TransitionType.RETRY),
    TransitionRule(TaskStatus.BLOCKED, TaskStatus.NEW, TransitionType.RECOVER),
    TransitionRule(TaskStatus.COMPLETED, TaskStatus.NEW, TransitionType.RETRY),  # re-run
]


class StateMachineError(Exception):
    def __init__(self, message: str, current_status: TaskStatus, attempted_transition: TransitionType):
        self.message = message
        self.current_status = current_status
        self.attempted_transition = attempted_transition
        super().__init__(message)


class TaskStateMachine:
    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
        self._transition_map: Dict[TaskStatus, Dict[TransitionType, TransitionRule]] = {}
        for rule in VALID_TRANSITIONS:
            self._transition_map.setdefault(rule.from_status, {})[rule.transition] = rule

    def can_transition(self, current: TaskStatus, transition: TransitionType) -> bool:
        return transition in self._transition_map.get(current, {})

    def get_next_status(self, current: TaskStatus, transition: TransitionType) -> Optional[TaskStatus]:
        rule = self._transition_map.get(current, {}).get(transition)
        return rule.to_status if rule else None

    def requires_approval(self, current: TaskStatus, transition: TransitionType) -> bool:
        rule = self._transition_map.get(current, {}).get(transition)
        return rule.requires_approval if rule else False

    def execute_transition(
        self,
        current: TaskStatus,
        transition: TransitionType,
        retry_count: int = 0,
    ) -> TaskStatus:
        if not self.can_transition(current, transition):
            raise StateMachineError(
                f"Invalid transition: {current.value} --({transition.value})--> ?",
                current,
                transition,
            )

        rule = self._transition_map[current][transition]

        if transition == TransitionType.RETRY:
            if retry_count >= self.max_retries:
                raise StateMachineError(
                    f"Max retries ({self.max_retries}) exceeded",
                    current,
                    transition,
                )

        return rule.to_status

    def get_valid_transitions(self, current: TaskStatus) -> List[TransitionType]:
        return list(self._transition_map.get(current, {}).keys())

    def is_terminal(self, status: TaskStatus) -> bool:
        return status in (TaskStatus.COMPLETED, TaskStatus.CANCELLED)


STATE_MACHINE = TaskStateMachine()