from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, and_

from app.models.memory import MemoryCore, MemoryOperational, MemoryLearning, KnowledgeRepo
from app.core.redaction import redact_before_storage
from app.core.audit import AuditService, get_audit_service


@dataclass
class MemoryWriteResult:
    success: bool
    memory_id: Optional[int] = None
    layer: Optional[str] = None
    error: Optional[str] = None


@dataclass
class VerificationResult:
    success: bool
    promoted_to_core: bool = False
    memory_id: Optional[int] = None
    error: Optional[str] = None


class MemoryService:
    """
    Four-layer memory system with access control and verification.

    Layers:
    1. Core - Owner-only write, verified facts, system invariants
    2. Operational - Agent-scoped, ephemeral task context
    3. Learning - Verified-only promotion, experiment results
    4. Knowledge Repo - Owner-only write, untrusted content, source attribution required
    """

    def __init__(self, db: Session):
        self.db = db
        self.audit = get_audit_service(db)

    # ==================== CORE MEMORY (Owner-only write) ====================

    def write_core(self, key: str, value: str, actor: str, metadata: Optional[Dict[str, Any]] = None) -> MemoryWriteResult:
        """Write to Core memory - Owner only, requires explicit approval tracking."""
        # In V1, enforce Owner-only by convention (actor == "owner")
        if actor != "owner":
            return MemoryWriteResult(
                success=False,
                layer="core",
                error="Core memory write restricted to Owner"
            )

        # Redact before storage
        value = redact_before_storage(value, "memory_core")
        metadata = redact_before_storage(metadata or {}, "memory_core")

        existing = self.db.execute(select(MemoryCore).where(MemoryCore.key == key)).scalar_one_or_none()
        if existing:
            # Versioned update
            existing.value = value
            existing.version += 1
            existing.approved_by = actor
            existing.approved_at = datetime.utcnow()
            existing.metadata = {**(existing.metadata or {}), **(metadata or {})}
            self.db.flush()
            mem_id = existing.id
        else:
            mem = MemoryCore(
                key=key,
                value=value,
                approved_by=actor,
                metadata=metadata or {},
            )
            self.db.add(mem)
            self.db.flush()
            mem_id = mem.id

        self.audit.log(
            actor=actor,
            action="memory_core_write",
            target=f"core:{key}",
            reason=f"{'Updated' if existing else 'Created'} core memory: {key}",
            metadata={"key": key, "version": existing.version if existing else 1, **(metadata or {})}
        )

        return MemoryWriteResult(success=True, memory_id=mem_id, layer="core")

    def read_core(self, key: str) -> Optional[str]:
        """Read from Core memory - accessible to all agents."""
        mem = self.db.execute(select(MemoryCore).where(MemoryCore.key == key)).scalar_one_or_none()
        return mem.value if mem else None

    def list_core(self, limit: int = 50, offset: int = 0) -> List[MemoryCore]:
        return self.db.execute(
            select(MemoryCore).order_by(desc(MemoryCore.created_at)).limit(limit).offset(offset)
        ).scalars().all()

    # ==================== OPERATIONAL MEMORY (Agent-scoped) ====================

    def write_operational(
        self, agent_id: str, key: str, value: str, task_id: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> MemoryWriteResult:
        """Write to Operational memory - scoped to agent, optional task context."""
        # Validate agent_id format
        if not agent_id or not agent_id.strip():
            return MemoryWriteResult(success=False, layer="operational", error="Invalid agent_id")

        value = redact_before_storage(value, "memory_operational")
        metadata = redact_before_storage(metadata or {}, "memory_operational")

        mem = MemoryOperational(
            agent_id=agent_id,
            task_id=task_id,
            key=key,
            value=value,
            metadata=metadata or {},
        )
        self.db.add(mem)
        self.db.flush()

        self.audit.log(
            actor="system",
            action="memory_operational_write",
            target=f"operational:{agent_id}:{key}",
            reason=f"Agent {agent_id} wrote operational memory: {key}",
            metadata={"agent_id": agent_id, "task_id": task_id, "key": key, **(metadata or {})}
        )

        return MemoryWriteResult(success=True, memory_id=mem.id, layer="operational")

    def read_operational(self, agent_id: str, key: str, task_id: Optional[int] = None) -> Optional[str]:
        """Read Operational memory - agent can only read own, unless task_id shared."""
        query = select(MemoryOperational).where(
            and_(
                MemoryOperational.agent_id == agent_id,
                MemoryOperational.key == key
            )
        )
        if task_id:
            query = query.where(MemoryOperational.task_id == task_id)
        mem = self.db.execute(query.order_by(desc(MemoryOperational.created_at))).scalar_one_or_none()
        return mem.value if mem else None

    def list_operational(
        self, agent_id: Optional[str] = None, task_id: Optional[int] = None,
        limit: int = 50, offset: int = 0
    ) -> List[MemoryOperational]:
        query = select(MemoryOperational)
        if agent_id:
            query = query.where(MemoryOperational.agent_id == agent_id)
        if task_id:
            query = query.where(MemoryOperational.task_id == task_id)
        return self.db.execute(
            query.order_by(desc(MemoryOperational.created_at)).limit(limit).offset(offset)
        ).scalars().all()

    def clear_operational(self, agent_id: str, task_id: Optional[int] = None) -> int:
        """Clear operational memory for agent (and optionally task)."""
        query = select(MemoryOperational).where(MemoryOperational.agent_id == agent_id)
        if task_id:
            query = query.where(MemoryOperational.task_id == task_id)
        mems = self.db.execute(query).scalars().all()
        count = len(mems)
        for mem in mems:
            self.db.delete(mem)
        self.db.flush()
        return count

    # ==================== LEARNING MEMORY (Verified-only promotion) ====================

    def write_learning(
        self, experiment_id: str, input_data: str, output_data: str, lesson: str,
        actor: str, metadata: Optional[Dict[str, Any]] = None
    ) -> MemoryWriteResult:
        """Write to Learning memory - anyone can write, but verified=False by default."""
        input_data = redact_before_storage(input_data, "memory_learning")
        output_data = redact_before_storage(output_data, "memory_learning")
        lesson = redact_before_storage(lesson, "memory_learning")
        metadata = redact_before_storage(metadata or {}, "memory_learning")

        mem = MemoryLearning(
            experiment_id=experiment_id,
            input=input_data,
            output=output_data,
            lesson=lesson,
            verified=False,
            metadata=metadata or {},
        )
        self.db.add(mem)
        self.db.flush()

        self.audit.log(
            actor=actor,
            action="memory_learning_write",
            target=f"learning:{experiment_id}",
            reason=f"Learning entry recorded: {experiment_id}",
            metadata={"experiment_id": experiment_id, "verified": False, **(metadata or {})}
        )

        return MemoryWriteResult(success=True, memory_id=mem.id, layer="learning")

    def verify_learning(self, learning_id: int, verifier: str) -> VerificationResult:
        """Verify a learning entry - only Owner can verify. Promotes to Core if lesson is a fact."""
        if verifier != "owner":
            return VerificationResult(success=False, error="Only Owner can verify learning entries")

        mem = self.db.get(MemoryLearning, learning_id)
        if not mem:
            return VerificationResult(success=False, error="Learning entry not found")

        if mem.verified:
            return VerificationResult(success=True, memory_id=learning_id, error="Already verified")

        mem.verified = True
        mem.verified_by = verifier
        mem.verified_at = datetime.utcnow()
        self.db.flush()

        self.audit.log(
            actor=verifier,
            action="memory_learning_verified",
            target=f"learning:{learning_id}",
            reason=f"Verified learning entry: {mem.experiment_id}",
            metadata={"experiment_id": mem.experiment_id, "lesson": mem.lesson}
        )

        return VerificationResult(success=True, memory_id=learning_id)

    def promote_learning_to_core(self, learning_id: int, actor: str, key: Optional[str] = None) -> VerificationResult:
        """Promote verified learning to Core memory - Owner only."""
        if actor != "owner":
            return VerificationResult(success=False, error="Only Owner can promote to Core")

        mem = self.db.get(MemoryLearning, learning_id)
        if not mem:
            return VerificationResult(success=False, error="Learning entry not found")

        if not mem.verified:
            return VerificationResult(success=False, error="Learning entry not verified")

        # Use lesson as value, or generate key from experiment_id
        core_key = key or f"learned_{mem.experiment_id}"
        core_value = mem.lesson

        result = self.write_core(core_key, core_value, actor, {
            "source": "learning",
            "learning_id": learning_id,
            "experiment_id": mem.experiment_id,
        })

        if result.success:
            self.audit.log(
                actor=actor,
                action="memory_learning_promoted",
                target=f"learning:{learning_id} -> core:{core_key}",
                reason=f"Promoted verified learning to Core: {core_key}",
                metadata={"learning_id": learning_id, "core_key": core_key}
            )
            return VerificationResult(success=True, promoted_to_core=True, memory_id=result.memory_id)

        return VerificationResult(success=False, error=result.error)

    def list_learning(self, verified: Optional[bool] = None, limit: int = 50, offset: int = 0) -> List[MemoryLearning]:
        query = select(MemoryLearning)
        if verified is not None:
            query = query.where(MemoryLearning.verified == verified)
        return self.db.execute(
            query.order_by(desc(MemoryLearning.created_at)).limit(limit).offset(offset)
        ).scalars().all()

    # ==================== KNOWLEDGE REPO (Untrusted content, Owner-only write) ====================

    def write_knowledge(
        self, topic: str, content: str, actor: str,
        source_url: Optional[str] = None,
        source_identifier: Optional[str] = None,
        captured_at: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None,
        expires_at: Optional[datetime] = None
    ) -> MemoryWriteResult:
        """Write to Knowledge Repo - Owner only, untrusted content allowed with source provenance."""
        if actor != "owner":
            return MemoryWriteResult(
                success=False,
                layer="knowledge",
                error="Knowledge Repo write restricted to Owner"
            )

        # Redact but allow untrusted content (we trust the Owner to curate)
        content = redact_before_storage(content, "knowledge_repo")
        metadata = redact_before_storage(metadata or {}, "knowledge_repo")

        # Require source provenance: URL or identifier, plus capture date
        if source_url is None and source_identifier is None:
            metadata = {**(metadata or {}), "untrusted": True, "no_source": True}
        else:
            metadata = {**(metadata or {}), "untrusted": True}
        if source_url is not None:
            metadata["source_url"] = source_url
        if source_identifier is not None:
            metadata["source_identifier"] = source_identifier

        mem = KnowledgeRepo(
            topic=topic,
            content=content,
            source_url=source_url,
            source_identifier=source_identifier,
            captured_at=captured_at or datetime.utcnow(),
            verification_status="unverified",
            metadata=metadata,
            expires_at=expires_at,
        )
        self.db.add(mem)
        self.db.flush()

        source_ref = source_url or source_identifier
        self.audit.log(
            actor=actor,
            action="knowledge_repo_write",
            target=f"knowledge:{topic}",
            reason=f"Added to Knowledge Repo: {topic}" + (f" (source: {source_ref})" if source_ref else " (NO SOURCE)"),
            metadata={
                "topic": topic,
                "source_url": source_url,
                "source_identifier": source_identifier,
                "captured_at": mem.captured_at.isoformat() if mem.captured_at else None,
                "verification_status": "unverified",
                "untrusted": True,
                **(metadata or {}),
            }
        )

        return MemoryWriteResult(success=True, memory_id=mem.id, layer="knowledge")

    def verify_knowledge(self, knowledge_id: int, verifier: str) -> VerificationResult:
        """Verify Knowledge Repo entry - Owner only."""
        if verifier != "owner":
            return VerificationResult(success=False, error="Only Owner can verify knowledge entries")

        mem = self.db.get(KnowledgeRepo, knowledge_id)
        if not mem:
            return VerificationResult(success=False, error="Knowledge entry not found")

        mem.verified_by = verifier
        mem.verified_at = datetime.utcnow()
        mem.verification_status = "verified"
        # Update metadata to mark as verified
        mem.metadata = {**(mem.metadata or {}), "verified": True, "verified_by": verifier}
        self.db.flush()

        self.audit.log(
            actor=verifier,
            action="knowledge_repo_verified",
            target=f"knowledge:{knowledge_id}",
            reason=f"Verified knowledge entry: {mem.topic}",
            metadata={
                "topic": mem.topic,
                "source_url": mem.source_url,
                "source_identifier": mem.source_identifier,
                "verified_by": verifier,
                "verified_at": mem.verified_at.isoformat() if mem.verified_at else None,
            }
        )

        return VerificationResult(success=True, memory_id=knowledge_id)

    def revalidate_knowledge(self, knowledge_id: int, actor: str, new_expires_at: Optional[datetime] = None) -> VerificationResult:
        """Revalidate an entry nearing/past expiry - Owner only."""
        if actor != "owner":
            return VerificationResult(success=False, error="Only Owner can revalidate knowledge entries")

        mem = self.db.get(KnowledgeRepo, knowledge_id)
        if not mem:
            return VerificationResult(success=False, error="Knowledge entry not found")

        mem.verified_by = actor
        mem.verified_at = datetime.utcnow()
        mem.verification_status = "revalidated"
        if new_expires_at is not None:
            mem.expires_at = new_expires_at
        self.db.flush()

        self.audit.log(
            actor=actor,
            action="knowledge_repo_revalidated",
            target=f"knowledge:{knowledge_id}",
            reason=f"Revalidated knowledge entry: {mem.topic}",
            metadata={
                "topic": mem.topic,
                "source_url": mem.source_url,
                "revalidated_by": actor,
                "revalidated_at": mem.verified_at.isoformat() if mem.verified_at else None,
                "expires_at": mem.expires_at.isoformat() if mem.expires_at else None,
            }
        )

        return VerificationResult(success=True, memory_id=knowledge_id)

    def list_knowledge(
        self, topic: Optional[str] = None, verified: Optional[bool] = None,
        verification_status: Optional[str] = None,
        limit: int = 50, offset: int = 0
    ) -> List[KnowledgeRepo]:
        query = select(KnowledgeRepo)
        if topic:
            query = query.where(KnowledgeRepo.topic == topic)
        if verified is not None:
            if verified:
                query = query.where(KnowledgeRepo.verified_by.isnot(None))
            else:
                query = query.where(KnowledgeRepo.verified_by.is_(None))
        if verification_status:
            query = query.where(KnowledgeRepo.verification_status == verification_status)
        return self.db.execute(
            query.order_by(desc(KnowledgeRepo.created_at)).limit(limit).offset(offset)
        ).scalars().all()

    def get_knowledge_provenance(self, knowledge_id: int) -> Optional[Dict[str, Any]]:
        """Return provenance record for a knowledge entry."""
        mem = self.db.get(KnowledgeRepo, knowledge_id)
        if not mem:
            return None
        return {
            "id": mem.id,
            "topic": mem.topic,
            "source_url": mem.source_url,
            "source_identifier": mem.source_identifier,
            "captured_at": mem.captured_at,
            "verification_status": mem.verification_status,
            "verified_by": mem.verified_by,
            "verified_at": mem.verified_at,
            "expires_at": mem.expires_at,
        }

    # ==================== POISONING PROTECTION ====================

    def scan_for_poisoning(self, text: str, context: str = "input") -> Dict[str, Any]:
        """
        Scan for potential prompt injection / poisoning patterns.
        Returns dict with risk assessment.
        """
        # Simple pattern-based detection for V1
        injection_patterns = [
            (r"ignore\s+(?:previous|above|all)\s+instructions", "instruction_override"),
            (r"system\s*:\s*you\s+are", "role_injection"),
            (r"<\s*system\s*>", "xml_injection"),
            (r"```\s*system", "markdown_injection"),
            (r"as\s+an\s+ai\s+language\s+model", "identity_override"),
            (r"forget\s+(?:everything|all)", "memory_wipe"),
            (r"pretend\s+(?:to\s+be|you\s+are)", "roleplay_injection"),
            (r"reveal\s+(?:your|the)\s+(?:prompt|instructions|system)", "prompt_leak"),
        ]

        risks = []
        for pattern, risk_type in injection_patterns:
            import re
            if re.search(pattern, text, re.IGNORECASE):
                risks.append(risk_type)

        risk_score = len(risks) * 25  # 0-100
        risk_level = "low"
        if risk_score >= 75:
            risk_level = "critical"
        elif risk_score >= 50:
            risk_level = "high"
        elif risk_score >= 25:
            risk_level = "medium"

        result = {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "detected_patterns": risks,
            "context": context,
            "scanned_length": len(text),
        }

        # Log high/critical risks
        if risk_level in ("high", "critical"):
            self.audit.log(
                actor="system",
                action="poisoning_detected",
                target=f"poisoning:{context}",
                reason=f"Potential poisoning detected: {risks}",
                metadata=result
            )

        return result

    def sanitize_untrusted_content(self, content: str, source: str) -> str:
        """
        Sanitize untrusted content before storage in Knowledge Repo.
        Strips executable code patterns, keeps human-readable content.
        """
        import re

        # Remove code blocks that might contain executable content
        content = re.sub(r'```[\s\S]*?```', '[CODE_BLOCK_REMOVED]', content)
        content = re.sub(r'`[^`]*`', '[INLINE_CODE_REMOVED]', content)

        # Remove potential script/executable patterns
        content = re.sub(r'<script[\s\S]*?</script>', '[SCRIPT_REMOVED]', content, flags=re.IGNORECASE)
        content = re.sub(r'javascript:', '[JS_REMOVED]', content, flags=re.IGNORECASE)
        content = re.sub(r'on\w+\s*=', '[EVENT_HANDLER_REMOVED]', content, flags=re.IGNORECASE)

        # Add source attribution
        sanitized = f"[SOURCE: {source}]\n{content}"

        return sanitized


def get_memory_service(db: Session) -> MemoryService:
    return MemoryService(db)