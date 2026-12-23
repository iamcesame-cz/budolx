# BUDOLX — Phase 2: Claude Code Environment Audit (Baseline)

Version: 0.1 | Date: 2026-12-21
Method: read-only commands + file inspection. No installs, no config changes, no secrets echoed (secret values identified by name/location only — Owner rotates them, I don't display them).

## 1. Tools & Runtimes (verified 2026-12-21)

| Item | Verified value |
|------|----------------|
| Claude Code | 2.1.346 |
| Node.js | v26.13.1 |
| Python | 3.15.2 |
| Git | 2.56.1 (Windows) |
| gh CLI | **NOT installed** |
| Git global identity | user.name "Claude", user.email claude@anthropic.com (placeholder values — should be set to real ones before any repo work) |
| `F:\claude project` | **NOT a git repository** (matches CLAUDE.md note) |

## 2. Model Routing (important for BUDOLX planning)

- `ANTHROPIC_BASE_URL = http://127.0.0.1:20128` → Claude Code talks to a **local LLM proxy/gateway**, not directly to Anthropic.
- Model names are proxy-routed (`auto/best-coding`, `auto/pro-coding`, `auto/best-fast`), meaning the actual upstream provider(s) are chosen by the proxy, not visible from Claude Code.
- Implication: BUDOLX's "provider abstraction" (REQ-07/32) already has a real-world template in this environment; but the proxy's provider/credit details were NOT verified here.

## 3. Installed Plugins (all enabled, user scope)

| Plugin | Market | Version | Source (verified origin) |
|--------|--------|---------|--------------------------|
| ponytail | ponytail | 5.3.3 | github.com/DietrichGebert/ponytail |
| claude-mem | thedotmack | 17.17.0 | github.com/thedotmack/claude-mem — **autoUpdate: true** |
| unslop | heydamir | 620163e… | github.com/heydamir/unslop |
| superpowers | claude-plugins-official | 7.0.2 | github.com/anthropics/claude-plugins-official |
| superpowers | superpowers-dev | 7.0.2 | github.com/obra/superpowers |
| watch | claude-video | 0.3.2 | github.com/bradautomates/claude-video |
| supabase | supabase-community-supabase-plugin | 0.1.17 | github.com/supabase-community/supabase-plugin |

**R7 from the handoff resolved:** the two Superpowers entries are **not duplicates** — same plugin v7.0.2 from two different marketplaces (official Anthropic + obra/superpowers-dev git source). Both enabled. Recommend deciding which one to keep.

**User-level hooks (settings.json):** `SessionStart` + `Stop` both run `node C:\Users\cesame\.claude\hooks\supermemory-hook.js` (supermemory plugin's context hook). Plugin-level hooks (e.g. claude-mem's 9-event lifecycle, superpowers' SessionStart) live inside each plugin's own `hooks.json` — contents not yet inspected (Phase 2 deep-dive / Phase 3).

## 4. MCP Servers (registered)

| Server | Type | Notes |
|--------|------|-------|
| github | http, `api.githubcopilot.com/mcp/` | Auth via **plaintext PAT in settings.json** (see §5) |
| 21st-dev, context7, perplexity, terminal, visualize, ccd_* (app-internal) | app/session provided | perplexity needs OAuth (currently unauthorized) |
| claude-mem (plugin) | local | mcp-server.cjs; deep audit = Phase 3 |

## 5. 🔴 Security Findings (need Owner action, no code changes required from me)

| # | Finding | Location | Risk | Suggested action |
|---|---------|----------|------|------------------|
| S1 | **GitHub personal access token stored in plaintext** (Bearer header, `ghp_…`) | `C:\Users\cesame\.claude\settings.json` → `mcpServers.github.headers` | Token leak = full account access | Rotate the PAT in GitHub; consider GitHub's app-based MCP auth instead of a PAT | **REPORTED RESOLVED by owner 2026-12-21** (owner-side verification only; not independently verifiable by assistant) |
| S2 | **`ANTHROPIC_AUTH_TOKEN` in plaintext** | same file, `env` block | Proxy credential exposure | Verify it belongs to the local proxy (127.0.0.1) only; keep it out of any file that gets committed |
| S3 | claude-mem `autoUpdate: true` (marketplace) | known_marketplaces.json | Supply-chain risk: plugin code can change without review | Reviewed during Phase 3; consider pinning until audit passes |
| S4 | Git global identity is a placeholder ("Claude / claude@anthropic.com") | git config | Future commits attributed wrongly | Set real name/email before Phase 11 git work |
| S5 | `settings.local.json` (project) holds many curl allow-rules to a base44.app audit app | `F:\claude project\.claude\settings.local.json` | Low — permission scoping, not secrets; but it belongs to V1 work | Leave as-is; keep BUDOLX docs OUT of this tree (risk R12) |

## 6. Data Directories Observed (not inspected deeply)

- `~/.claude-mem/` — claude-mem home: `claude-mem.db` (SQLite), `chroma/` (local vector store), `backups/`, `corpora/`, `auto-update-state.json`
- `~/.claude/plugins/cache/` — plugin code (7 plugins)
- `~/.claude/skills/` — 30+ user-level skills
- `F:\claude project\.claude\` — project-level: rules (ECC), agents, commands, hooks config, skills

## 7. Verified vs Not Yet Verified (carries into Phase 3)

| Status | Items |
|--------|-------|
| ✅ Verified this session | All versions/origins above; proxy routing; S1–S5 locations; F:\claude project not a git repo |
| ❌ Not yet verified | claude-mem worker behavior, hook spool `drain` callback, telemetry, actual remote transmission, active config values in effect, ponytail/unslop/watch/supabase/claude-plugins-official internals, network access behavior |

## 8. Recommended Next Steps (Phase 2 continuation)
1. **Owner:** rotate the GitHub PAT (S1) and confirm the proxy token scope (S2). No BUDOLX work needed for this.
2. Deep-dive each plugin one at a time (priority order from handoff §Phase 2: claude-mem → superpowers → ponytail → supabase → unslop → watch). claude-mem deep-dive overlaps Phase 3's 15-item security list — do them together.
3. Decide which Superpowers marketplace to keep.
4. Set real git identity (S4) before Phase 11.
