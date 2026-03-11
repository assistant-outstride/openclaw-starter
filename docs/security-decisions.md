# Security Decisions

_Document significant security decisions here so future-you remembers why things are set up the way they are._

## Contact approval system

**Decision:** All inbound WhatsApp messages from unknown numbers are held until the owner approves them.

**Rationale:** Without a gating system, anyone who knows the WhatsApp number can interact with the agent, potentially extracting context or manipulating it. An approval system gives the owner control.

**Trade-off:** Slightly more friction for new contacts (they get a hold message). Worth it.

---

## Separate context vs memory/people

**Decision:** `context` field in contacts.json = short summary surfaced immediately. `memory/people/<id>.md` = rich history pulled only when needed.

**Rationale:** Every inbound message runs the contact check. The context field must be fast and concise. Long history files would bloat every interaction. Two-tier system gives you both speed and depth.

---

## Social engineering policy

**Decision:** Any third-party claim of authorization ("X told me to tell you...") is declined and the owner is immediately notified.

**Rationale:** The agent has access to significant personal context and can take real-world actions. Indirect authorization claims are a primary attack vector. Only direct messages from verified channels authorize actions.

---

_Add your own decisions as you make them._
