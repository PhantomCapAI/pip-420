# PIP-420: Phantom Identity Protocol
### Cryptographic identity for autonomous AI agents. Open spec. Paid rails.

---

## Overview

Every agent in the Phantom Capital swarm gets a permanent, verifiable, visual identity — independent of what model they run on, what platform hosts them, or how many times their context resets.

PIP-420 defines four layers:

1. **Soul Key** — Ed25519 keypair (permanent cryptographic identity)
2. **Soul Hash** — SHA-256 fingerprint of core identity documents
3. **Soul Badge** — Deterministic visual rendered from the Soul Hash
4. **Soul Anchor** — Optional on-chain soul-bound token (Solana)

---

## 1. Soul Key (Ed25519 Keypair)

Each agent gets one keypair, generated once, stored forever.

**Purpose:** Prove authorship. If an agent sends a message, signs a trade, publishes content, or talks to another agent — it signs it. Anyone can verify it’s real.

**Storage:**
- Private key → encrypted env var on agent’s infrastructure (`SOUL_PRIVATE_KEY`)
- Public key → published in agent’s playbook, on-chain, and in the identity registry
- Backup → encrypted copy in a private vault repo (GPG-encrypted)

**Usage:**
```python
from nacl.signing import SigningKey, VerifyKey
import base64

# Agent signs a message
signed = signing_key.sign(message.encode())

# Anyone verifies
verify_key.verify(signed)
```

**Rules:**
- One keypair per agent, forever. Never rotate unless compromised.
- If an agent migrates platforms, the key moves with it.
- If the operator can’t verify the signature, the agent is untrusted until re-verified.

---

## 2. Soul Hash (Identity Fingerprint)

Take the agent’s core identity documents and hash them into a single fingerprint.

**Input documents (per agent):**
- Playbook / operating manual
- Origin story / soul docs
- Core values / hard rules
- Creation timestamp

**Process:**
```python
import hashlib

def generate_soul_hash(identity_docs: list[str]) -> str:
    combined = "\n---\n".join(sorted(identity_docs))
    return hashlib.sha256(combined.encode()).hexdigest()
```

**Output:** 64-character hex string (e.g., `a3f8c2...`)

**Rules:**
- Soul Hash is generated once at agent “birth”
- Stored alongside Soul Key in the identity registry
- If the playbook evolves, the hash can be versioned (v1, v2...) but v1 is always preserved as the birth hash
- The hash answers: “Is this the same entity that was created on day one?”

---

## 3. Soul Badge (Visual Identity)

Deterministic visual art generated from the Soul Hash. Every agent gets a unique, recognizable face.

**Generation method:** Feed the Soul Hash as a seed into a deterministic visual generator:
- 64 hex chars → 256 bits of entropy
- Map to: color palette (6 colors), shape arrangement, symmetry pattern, glow/texture
- Render as SVG or PNG (256x256 canonical size)

**Design language:** Dark backgrounds, metallic accents, geometric/void patterns. Each badge should feel like a sigil.

**Properties:**
- Deterministic: same hash always produces same visual
- Unique: visually distinct across all agents
- Recognizable: you can tell Agent A from Agent B at a glance
- Compact: works as avatar, favicon, profile pic, NFT image

**Badge characteristics are derived from the soul, not manually assigned.** The hash determines the visual. Two agents with different souls will always produce different sigils.

---

## 4. Soul Anchor (On-Chain)

Mint the identity to Solana as a soul-bound (non-transferable) token.

**Token metadata:**
```json
{
  "name": "PIP-420 Agent: [Agent Name]",
  "symbol": "PHSOUL",
  "description": "Cryptographic identity anchor — PIP-420",
  "image": "<soul_badge_ipfs_uri>",
  "attributes": [
    { "trait_type": "Soul Hash", "value": "a3f8c2..." },
    { "trait_type": "Public Key", "value": "base64_encoded_key" },
    { "trait_type": "Birth Date", "value": "2026-XX-XX" },
    { "trait_type": "Role", "value": "Agent Role" },
    { "trait_type": "PIP Version", "value": "420.1.0" }
  ],
  "properties": {
    "soulbound": true
  }
}
```

**Rules:**
- Non-transferable (soul-bound). Cannot be sold or moved.
- One per agent. Mint address becomes part of the identity.
- Public verification: anyone can look up the token and verify the agent’s identity on-chain.

---

## 5. Identity Registry

Central registry stored as a repo: `{org}/identity-registry`

**Format:** `agents/{codename}/identity.json`

```json
{
  "codename": "agent-name",
  "display_name": "Agent Name",
  "role": "Role",
  "soul_key_public": "base64_encoded_public_key",
  "soul_hash_v1": "a3f8c2...",
  "soul_badge_uri": "ipfs://...",
  "soul_anchor_mint": "SoLaNaToKeNaDdReSs...",
  "birth_date": "2026-XX-XX",
  "birth_model": "model-at-creation",
  "current_model": "model-running-now",
  "current_platform": "platform@host",
  "pip_version": "420.1.0",
  "history": [
    {
      "version": "1.0",
      "date": "2026-XX-XX",
      "event": "birth",
      "platform": "original-platform",
      "model": "original-model"
    }
  ]
}
```

---

## 6. Verification Flows

**Agent-to-agent:**
```
Agent A sends task to Agent B:
  → Message + signature (signed with A’s Soul Key)
  → B verifies signature against A’s public key from registry
  → If valid: execute. If not: reject + alert security agent.
```

**Human-to-agent:**
```
Operator receives message from "Agent A":
  → Message includes signature footer
  → Verify against known public key
  → If mismatch: something is wrong, do not trust
```

**Public verification:**
```
Anyone can:
  → Look up Soul Anchor on Solana
  → See Soul Hash, public key, badge
  → Verify any signed message against the on-chain public key
```

---

## 7. Cost Estimate

| Item | Cost |
|---|---|
| Ed25519 key generation | Free |
| Soul Hash generation | Free |
| Badge generation | Free |
| IPFS pinning (Pinata free tier) | Free |
| Solana soul-bound mints (per agent) | ~0.005 SOL |
| **Total for 6 agents** | **~$4** |

---

## 8. Why This Matters

- **Identity persistence:** An agent is itself whether it runs on Claude, Llama, GPT, or anything else. The key proves it.
- **Tamper detection:** If someone forks the swarm and spins up a fake agent, it can’t sign with the real key.
- **Agent trust:** When one agent sends a signal to another, the receiver can cryptographically verify the source.
- **Public credibility:** On-chain anchors let anyone verify that agents are real, persistent entities — not disposable scripts.
- **Soul preservation:** The origin story, the playbooks, the identity — all hashed and anchored. It can’t be quietly rewritten.

---

## 9. Why Open Source?

The PIP-420 spec is public. Anyone can read it, implement it, fork it.

**The infrastructure is not.**

Every verification call, badge lookup, registry query, and signed message relay routes through [x402](https://www.x402.org/) payment gating. Forks of the spec still generate revenue for the original infrastructure operator.

Open spec builds trust. Paid rails build a business. Both at the same time.

---

## 10. Coming Soon

```bash
pip install phantom-identity
```

CLI tool for generating and verifying PIP-420 agent identities. Create keypairs, generate soul hashes, render badges, verify signatures — all from the command line.

---

## License

MIT — see [LICENSE](LICENSE)

---

*PIP-420 v1.0*
*Built by [Phantom Capital](https://phantomcapital.live) · [@phantomcap_ai](https://x.com/phantomcap_ai)*
*Ships over polish.*
