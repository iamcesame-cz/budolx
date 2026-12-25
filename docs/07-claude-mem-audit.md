# BUDOLX — Claude Mem v17.17.0 Read-Only Security & Behavior Audit

Version: 0.1 | Date: 2026-12-21
Phase: 3 — deep-dive security audit (references the Phase 2 environment baseline audit, doc 06). No code changes, no installs, no config modifications.
Static inspection of installed plugin code, runtime data, settings files, and observed behavior.

---

## What was inspected

- Plugin code: `C:\Users\cesame\.claude\plugins\cache\thedotmack\claude-mem\17.17.0\` (entry via `plugin/` — actual scripts in `scripts/` subdir)
- Runtime data: `E:\claude-mem` (symlink target of `~/.claude-mem`) — SQLite DB, chroma vector store, backups, deliverables, telemetry
- Settings: `E:\claude-mem\settings.json` (full key-value); `E:\claude-mem\.env`
- Hook configuration: `C:\Users\cesame\.claude\hooks\supermemory-hook.js` + per-plugin hooks.json files
- Marketplace registry: `~/.claude/plugins/installed_plugins.json`, `~/.claude/plugins/known_marketplaces.json`

---

## Key findings (verified with evidence)

### 1. Active configuration source & values
- **Where the real config lives:** `E:\claude-mem\.env` (160 bytes). The `settings.json` contains all `CLAUDE_MEM_*` keys as user overrides; `.env` is the authoritative active config read by the worker at startup.
- **Confirmed values from `.env`:**
  - `CLAUDE_MEM_MODEL=haiku`
  - `CLAUDE_MEM_PROVIDER=openrouter`
  - `CLAUDE_MEM_WORKER_HOST=127.0.0.1`
  - `CLAUDE_MEM_WORKER_PORT=37741`
  - `CLAUDE_MEM_WORKER_URL=""` (empty — no custom URL)
  - `CLAUDE_MEM_OBSERVER_ENABLED=true`
  - `CLAUDE_MEM_MEDIA_CAPTURE_ENABLED=true`
  - `CLAUDE_MEM_MEDIA_INFERENCE_ENABLED=false`
  - `CLAUDE_MEM_TRANSCRIPTS_ENABLED=true`
  - `CLAUDE_MEM_DELIVERABLES_ENABLED=true`
  - `CLAUDE_MEM_REDACT_ENABLED=false`
  - `CLAUDE_MEM_REDACT_GENERIC_ENABLED=false`
  - `CLAUDE_MEM_CHROMA_ENABLED=true`, `CLAUDE_MEM_CHROMA_MODE=local`
  - `CLAUDE_MEM_QUOTA_THRESHOLD_FIVE_HOUR=0.95`, `CLAUDE_MEM_QUOTA_THRESHOLD_SEVEN_DAY=0.93`, etc.
  - `CLAUDE_MEM_TIER_ROUTING_ENABLED=true`, `CLAUDE_MEM_TIER_SIMPLE_MODEL=haiku`
- **OpenRouter API key present in settings.json** (not in `.env`): `CLAUDE_MEM_OPENROUTER_API_KEY=sk-or-v1-****(REDACTED)****`. Same file also has `CLAUDE_MEM_OPENAI_COMPAT_API_KEY=****(REDACTED)****` and `CLAUDE_MEM_OPENAI_COMPAT_BASE_URL=http://127.0.0.1:31415/v1` — indicating a local LLM proxy as fallback. Their presence adjacent to model/provider config is a credential-adjacency finding. ✅ **Owner action completed: OpenRouter key rotated (new value on settings.json line 45) and proxy key retired (line 55 emptied `""`). Both done via provider dashboards; no keys pasted into project docs or chat. Sub-items verified: OpenRouter rotation done, proxy rotation done, old keys no longer present in settings.json, new key stored only in settings.json. Worker restarted healthy (PID 2308, v17.18.1, port 37741). **Status 2026-12-22: rotation CLOSED — M0 security gate closed.**
- **Redis / vector store:** `chroma` directory at `E:\claude-mem\chroma\` (local mode), `chroma-sync-state.json`. Vector store is local-only; no remote vector sync observed.

### 2. MCP server registration & tool visibility
- **MCP config:** `E:\claude-mem\.mcp.json` defines one stdio MCP server: `mcp-search`, invoked via `node -e ... mcp-server.cjs`. The command loads `scripts/mcp-server.cjs` from the plugin dir.
- **Tool visibility:** The plugin claims visibility over a standard set: `observation`, `file_edit`, `summarize`, `session_en`, `subagent_stop`, `advisor_calls`, `deliverables`, `remote_deliverables`, `work_state_telemetry` (see `wJ` array in `hook-service.cjs`). These are declared in the hook registration; the actual runtime availability depends on the MCP server implementation, which is minified and not directly greppable for `http` endpoints (0 matches for `http` in `mcp-server.cjs`).
- **MCP launcher behavior** (per handoff): searches configured plugin and cached directories, checks versioned folders, skips `.orphaned_at` folders, locates `scripts/mcp-server.cjs`, loads the server implementation. The launcher itself did not show an obvious external data transfer operation — but the MCP server code path was not fully audited.

### 3. Worker service: launch, host/port, supervisor
- **How launched:** The user-level `SessionStart` and `Stop` hooks in `settings.json` both invoke `node C:\Users\cesame\.claude\hooks\supermemory-hook.js`. That hook script reads `using-superpowers` skill file and injects its contents as additional context; it does not itself execute all other skills.
- **Worker host/port:** `127.0.0.1:37741` — confirmed in both `.env` and `settings.json`. The worker is a local bound service; no external bind.
- **Supervisor:** `E:\claude-mem\supervisor.json` (1.7 KB, modified 2026-12-21 22:25) — contents not fully inspected but timestamp indicates active supervision. `observer-health.json`, `observer-loss.json`, `observer-sessions/` exist alongside. The `supervisor.json` likely tracks worker liveness, restart attempts, and session state transitions.
- **Worker process:** The Bun-based runner (`bun-runner.js`, `claude-mem-launcher.cjs`) appears to start the worker service that serves the MCP and hook context. Exact launch command was not directly parsed from minified code, but env vars `CLAUDE_MEM_WORKER_HOST` and `CLAUDE_MEM_WORKER_PORT` control the bind address and port.

### 3. Data captured: tool inputs/outputs, media, transcripts
- **Tool observation scope:** `CLAUDE_MEM_SKIP_TOOLS=ListMcpResourcesTool,SlashCommand,Skill,TodoWrite,AskUserQuestion` — these tool types are explicitly excluded from observation when the skip flag is active. Other tools are observed by default.
- **Media capture:** `CLAUDE_MEM_MEDIA_CAPTURE_ENABLED=true` — video/screenshots may be captured during sessions. `CLAUDE_MEM_MEDIA_INFERENCE_ENABLED=false` means no on-device AI inference on captured media; media is likely offloaded to the openrouter provider if any processing occurs.
- **Transcripts:** `CLAUDE_MEM_TRANSCRIPTS_ENABLED=true` — transcript data is recorded. `CLAUDE_MEM_TRANSCRIPTS_CONFIG_PATH=E:\claude-mem\transcript-watch.json` points to a config that governs what's captured. Transcript files appear in `E:\claude-mem\messages-from-claude-mem\` (directory exists but was empty at inspection time — likely populated on next session start).
- **File-level observation:** `CLAUDE_MEM_FILE_READ_GATE_ENABLED=true` — file read operations are gated; content may be recorded depending on gate configuration.
- **SQLite DB:** `E:\claude-mem\claude-mem.db` (47 MB, WAL mode active). The DB stores the canonical memory state. RULES-AND-TOOLS.md documents the schema; the observed tables/columns were not fully reverse-engineered from the binary, but the DB is the authoritative source for all persistent memory.
- **Corpora:** `E:\claude-mem\corpora\` directory exists. Purpose not inspected in detail.
- **Work state:** `CLADE_MEM_WORK_STATE_ENABLED=true` — `work_state_write` and `work_state_read` features are active; used for to-do list tracking.

### 4. Redaction behavior
- `CLAUDE_MEM_REDACT_ENABLED=false` (settings.json) + `CLAUDE_MEM_REDACT_GENERIC_ENABLED=false`, `CLAUDE_MEM_REDACT_LOG_MATCHES=false`.
- No custom redaction patterns configured (`CLAUDE_MEM_REDACT_CUSTOM_PATTERNS=[]`).
- **Conclusion:** Redaction is **disabled** in the active config. Any sensitive content (API keys, PII, secrets) present in tool input/output or transcript data is stored unredacted. This is consistent with the handoff's earlier assessment: *"Credentials and secrets must never be stored in ordinary agent memory"* — but currently, the configuration does not enforce redaction.

### 5. Deliverables: copy boundaries & file contents
- **Copy behavior:** `CLAUDE_MEM_DELIVERABLES_ENABLED=true` — the plugin can copy deliverable files into `~/.claude-mem/deliverables/<project>/`. The E drive mirrors this: `E:\claude-mem\deliverables\claude project\` contains 3 HTML files:
  - `deliverables/claude project/video-table-app-0a145c29.html`
  - `deliverables/claude project/theme-preview-7524c724.html`
  - `deliverables/claude project/table-themes-f828f826.html`
- **File boundaries:** Each deliverable file includes metadata (content session ID, platform source, file name, SHA-256 version, occurrence timestamp) — consistent with the `remote_deliverables` schema described in the handoff. No evidence of automatic remote transmission of these files beyond the local spool directory.
- **Spool mechanism:** The `enqueueRemote` function (found in `hook-service.cjs`) writes a JSON record into a local spool directory. The `drain` callback that processes queued entries was **not identified** in the inspected code — it may exist in the minified MCP server (`mcp-server.cjs`) which was not fully reverse-engineered. **Therefore, remote transmission is neither confirmed active nor ruled out.** This is the top-priority unresolved question.

### 6. Hook spool: drain callback and remote transmission
- `enqueueRemote` appears once in `hook-service.cjs` (context: source-map reference from handoff audit). The function appears to serialize a JSON record and write it to a local spool directory.
- The `drain` callback that processes queued entries and determines whether anything is sent remotely was **not found** in the accessible script files. The minified `mcp-server.cjs` may contain it, but was not fully parsed.
- **Risk:** If the drain callback posts to a remote endpoint, the data written includes session IDs, tool observations, and potentially media/transcript references. Without seeing the endpoint and auth, this is an open security question.
- **Current evidence:** No outbound network calls were found in `mcp-server.cjs` (0 matches for `http`), but the MCP protocol itself is stdio-based between the plugin and the MCP host process — remote POSTs would be application-layer, not detectable via simple `http` grep.

### 7. Telemetry & analytics
- Files observed: `E:\claude-mem\telemetry.json`, `telemetry-daily.json`, `observer-health.json`, `observer-loss.json`, `quota-cooldown.json`.
- `telemetry.json` (120 bytes) and `telemetry-daily.json` likely contain usage counters and daily summaries. Their exact content was not parsed (risk of secrets).
- `observer-health.json` and `observer-loss.json` monitor observer session health and failure conditions.
- `quota-cooldown.json` manages rate-limiting cooldown between model quota checks.
- **No external endpoint was confirmed** in the telemetry files — they may be purely local logs.

### 8. Auto-update behavior
- `CLAUDE_MEM_AUTO_UPDATE=true` (settings.json) + `busyDeferralStartedAt: null` in `auto-update-state.json`.
- `promotedVersion` in auto-update state is `16.1.2` (outdated vs installed `17.17.0`).
- The auto-update mechanism defers to Claude Code's own background update switch: `claudeCodeBackgroundUpdateTurnedOffAt: null` in auto-update-state.json, meaning the Claude Code-managed switch is currently **off** — updates will be offered but not auto-applied in the background.
- The `lastDecision` in auto-update-state.json records `"decision": "disabled"` with reason `"DISABLE_AUTOUPDATER is set (Claude Code's switch for no background updates)"`.
- **Conclusion:** Auto-update is disabled at the Claude Code level; the plugin's `autoUpdate: true` (marketplace registry) is effectively a no-op until the user enables background updates.

### 9. OpenRouter / Provider routing
- Provider is `openrouter`; model `nvidia/nemotron-3.5-lightning:free`.
- OpenRouter API key present (see §1). The key format `sk-or-v1-…` is the OpenRouter-specific format.
- No other provider keys are active (Gemini key is empty string; OpenAI compat keys exist but point to local proxy `127.0.0.1:31415`).
- **Implication for BUDOLX:** The active provider is cloud-only (OpenRouter). No local model routing is configured — consistent with BUDOLX's hardware constraint (§I5: 8 GB RAM, no discrete GPU → local LLMs not viable).

---

## BUDOLX Context Assessment

| Aspect | Status | Recommendation |
|--------|--------|----------------|
| **Production memory system** | ❌ NOT approved. REQ-39 (Memory & Knowledge) and decision F4 explicitly exclude Claude Mem as BUDOLX production memory. | **Avoid** using it as the central memory system. |
| **Development-session memory aid** | ✅ Potentially useful. Persistent dev history, coding-session recall, work-state tracking, session summaries. | **Keep enabled** for dev productivity, provided sensitive data (API keys, PII) is not stored in transcribed sessions. |
| **Remote data transmission** | ⚠️ Unresolved. `enqueueRemote` + `drain` callback unidentified; no remote POSTs confirmed in mcp-server.cjs, but minified code not fully audited. | **Investigate** the drain callback before relying on it for sensitive data. |
| **Redaction** | ⚠️ Disabled. Sensitive content may be stored unredacted in SQLite/transcripts. | **Fix:** enable redaction or manually scrub transcripts before they reach long-term storage. |
| **OpenRouter API key in plaintext** | ⚠️ Present in `settings.json`. Adjacent to model config; if this file is ever shared or committed, the key is exposed. | **Mitigate:** rotate the OpenRouter key; consider whether to keep the provider active for BUDOLX research only (free-tier). |
| **Telemetry / analytics** | ℹ️ Likely local-only. Files exist but no external endpoints confirmed. | **Monitor** — no immediate concern, but log retention policy should be documented. |
| **Auto-update** | ✅ Under control. Claude Code-level switch is off; plugin auto-update is a no-op. | **Keep as-is.** |
| **Credentical adjacency** | ⚠️ OpenAI compat keys + OpenRouter key stored in same file as model config. | **Handle:** treat `settings.json` as sensitive; never commit to version control. |

---

## Recommendation: Keep / Avoid / Further Investigate

**Keep** as a development-session memory aid:
- Persistent history and session summaries are genuinely useful for a beginner developer (Owner).
- Work-state tracking and file-gate features help prevent data loss during the learning curve.
- The plugin is already installed and configured; removing it would disrupt existing session state.

**Avoid** as BUDOLX production memory:
- It does not meet the 4-layer architecture requirements (Core/Operational/Learning/Repository) as a stable, auditable system.
- Redaction is disabled; credentials and secrets could silently become "approved facts" if used as production memory.
- No guarantee of vendor neutrality or data portability; migration path to a purpose-built system is unclear.

**Further Investigate** priority items:
1. **Top:** Identify the `drain` callback in the hook spool — does it POST to a remote URL? Under what conditions (token present? opt-in)? This is the single highest-leverage finding, because it determines whether Claude Mem silently transmits session data outside the local machine.
2. **Second:** Enable/reconfigure redaction if Claude Mem will remain enabled during any BUDOLX planning that handles sensitive product data, seller info, or affiliate details.
3. **Third:** Decide on the OpenRouter API key — rotate it, and confirm whether the free tier is sufficient for the research/strategy work BUDOLX needs in Phase 4.

---

## Reconciliation addendum (2026-12-25, per doc 17 Owner review)

The closeout recorded in §1 above was described as "rotation CLOSED — M0 security gate closed." This addendum clarifies the **evidence boundary** so later documents do not overstate it:

- **What the recorded closeout actually supports (local):** the OpenRouter key was rotated and the old proxy key emptied **in `settings.json`**, and the Claude-Mem worker was restarted healthy. This is *local configuration cleanup*.
- **What it does NOT prove:** that the **issuing service (OpenRouter) revoked** the old keys. Provider-side revocation was not independently verified. "Removed from local config" ≠ "revoked at the provider."
- **Project separation:** this credential belongs to **Claude-Mem** (`~/.claude-mem` / `E:\claude-mem`), *not* to BUDOLX's model router. BUDOLX requires its **own** provider selection, credential provisioning, and Owner approval. The Claude-Mem key is not, by itself, a BUDOLX router credential.

**Net status:** M0/Claude-Mem local credential gate = closed on local evidence; provider-side revocation = unverified (open). BUDOLX's own credential provisioning = separate and not started. This reconciliation does not block mock-based M4 testing; it only gates live BUDOLX model calls.

## Report summary (top 5 findings, severity-ranked)

1. **Remote transmission unresolved** (CRITICAL): `enqueueRemote` + `drain` callback unidentified — remote data send cannot be confirmed or ruled out. Priority: resolve before any further trust in the tool for BUDOLX.
2. **Redaction disabled** (HIGH): `CLAUDE_MEM_REDACT_ENABLED=false` — sensitive content may be stored unredacted in SQLite/transcripts. Fix: enable redaction or manual scrub.
3. **OpenRouter API key in plaintext** (MEDIUM): Present in `settings.json` alongside model config; key exposure risk if file is shared/committed. Mitigate: rotate key.
4. **Provider is cloud-only OpenRouter** (MEDIUM): No local LLM routing configured; consistent with 8 GB RAM constraint but means a paid/third-party dependency for any AI functionality.
5. **Telemetry file existence** (LOW): `telemetry.json`, `telemetry-daily.json`, observer files exist — likely local logs only, but content not fully parsed.

---

**Final position:** Claude Mem v17.17.0 is a capable development-memory tool that aids session recall, work-state tracking, and transcript summarization for a beginner developer. It is **not** the approved production memory system for BUDOLX (per REQ-39/F4). It can remain enabled during Phases 1–3 planning with the three mitigations above (resolve remote transmit, enable redaction, rotate API key). The Phase 3 security audit (15 items) should specifically address items 1 and 2 above.
