"""Generate the case-study pages into case-studies/.

Run from anywhere:  python tools/build_cases.py

Every figure on a page comes from that project's own README or docs on
GitHub (github.com/ara-5/<repo>). Role and timeline come from the repo's
contributor list and commit history (see REPO_FACTS). Edit the content here,
never the generated HTML, then re-run this script."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "case-studies"
SITE = "https://ara-5.github.io/Portfolio/"
PUBLISHED = "2026-12-23"  # date the case-study pages went live

# repo, first commit, last commit, commit count. From `gh api repos/ara-5/<repo>/commits`
# and /contributors (checked 2026-12-23: every repo has ara-5 as its only human contributor).
REPO_FACTS = {
    "aravex": ("Aravex-ai-security", "2026-09", "2026-11", 32),
    "agentshield": ("AI-Agent-Security-Red-Team-Platform", "2026-09", "2026-09", 6),
    "ai-security-gateway": ("AI-Security-Gateway", "2026-09", "2026-09", 3),
    "boundary-discovery": ("Autonomous-Boundary-Discovery", "2026-11", "2026-11", 15),
    "ai-grc-toolkit": ("AI-GRC-toolkit", "2026-12", "2026-12", 17),
    "banking-agent": ("banking-agent", "2026-12", "2026-12", 13),
    "fairclaim": ("FairClaim-Your-autonomous-consumer-advocate", "2026-11", "2026-12", 42),
    "independenceos": ("IndependenceOS-An-autonomous-digital-access-agent", "2026-11", "2026-12", 44),
    "rampart": ("Vulnerability-Management", "2026-12", "2026-12", 10),
    "fullstack-crm": ("fullstack-crm", "2026-09", "2026-09", 17),
    "llmops": ("Production-LLMOps-Platform", "2026-09", "2026-09", 7),
    "enterprise-rag": ("Enterprise-Agentic-RAG-Platform", "2026-02", "2026-06", 9),
    "dungeon-rl": ("Dungeon-rl", "2026-03", "2026-11", 34),
}
# Private repos: the page offers a code walkthrough instead of a GitHub link.
PRIVATE = {"dungeon-rl"}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def month(ym):
    y, m = ym.split("-")
    return f"{MONTHS[int(m) - 1]} {y}"


def timeline(slug):
    _, first, last, n = REPO_FACTS[slug]
    span = month(first) if first == last else f"{month(first)} – {month(last)}"
    return f"{span} · {n} commit{'s' if n != 1 else ''}"
GH = '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 0C5.374 0 0 5.373 0 12c0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23A11.509 11.509 0 0 1 12 5.803c1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576C20.566 21.797 24 17.3 24 12c0-6.627-5.373-12-12-12z"/></svg>'
OUTLINK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="7" y1="17" x2="17" y2="7"/><polyline points="7 7 17 7 17 17"/></svg>'
FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%23050E1F'/%3E%3Cline x1='16' y1='9' x2='8' y2='23' stroke='%2300D4FF' stroke-width='1.5'/%3E%3Cline x1='16' y1='9' x2='24' y2='23' stroke='%2300D4FF' stroke-width='1.5'/%3E%3Cline x1='8' y1='23' x2='24' y2='23' stroke='%2300D4FF' stroke-width='1.5' stroke-opacity='.5'/%3E%3Ccircle cx='16' cy='9' r='3' fill='%2300D4FF'/%3E%3Ccircle cx='8' cy='23' r='3' fill='%2300D4FF'/%3E%3Ccircle cx='24' cy='23' r='3' fill='%2300D4FF'/%3E%3C/svg%3E"


# ── helpers ──────────────────────────────────────────────────────────────
def flow(caption, steps):
    out = [f'<p class="flow-cap">{caption}</p>', '<div class="flow reveal">']
    for kind, em, strong in steps:
        cls = f"step {kind}".strip()
        out.append(f'<div class="{cls}"><em>{em}</em><strong>{strong}</strong></div>')
    out.append("</div>")
    return "\n".join(out)


def legend(*kinds):
    names = {"gate": "control point", "person": "a person decides", "good": "verified outcome"}
    return '<div class="legend">' + "".join(f'<span class="l-{k}">{names[k]}</span>' for k in kinds) + "</div>"


def table(headers, rows, cls=""):
    num_attr = ' class="n"'
    th = "".join(f"<th{num_attr if h.startswith('#') else ''}>{h.lstrip('#')}</th>" for h in headers)
    body = []
    for r in rows:
        tds = []
        for i, c in enumerate(r):
            num = headers[i].startswith("#")
            klass = []
            if num:
                klass.append("n")
            if isinstance(c, tuple):
                c, extra = c
                klass.append(extra)
            attr = f' class="{" ".join(klass)}"' if klass else ""
            tds.append(f"<td{attr}>{c}</td>")
        body.append("<tr>" + "".join(tds) + "</tr>")
    c = f' class="{cls}"' if cls else ""
    label = " / ".join(h.lstrip("#") for h in headers)
    return f'<div class="table-wrap reveal" tabindex="0" role="region" aria-label="{label} table"><table{c}><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


def points(items, limits=False):
    cls = "points limits" if limits else "points"
    return f'<ul class="{cls}">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def caveat(title, text):
    return f'<div class="caveat reveal"><b>{title}</b>{text}</div>'


def bars(rows):
    """rows: (label, before, after, total, right-hand text)"""
    out = ['<div class="bars">']
    for label, b, a, total, txt in rows:
        out.append(
            f'<div class="bar-row"><div class="bar-head"><span>{label}</span><span>{txt}</span></div>'
            f'<div class="bar-track" role="img" aria-label="{label}: {txt}">'
            f'<div class="bar-before" style="width:{b / total * 100:.1f}%"></div>'
            f'<div class="bar-after" style="width:{a / total * 100:.1f}%"></div></div></div>'
        )
    out.append('<div class="bar-key"><span class="k-before">before</span><span class="k-after">after</span></div></div>')
    return "\n".join(out)


def video(src, poster, title, caption, track=None, cross=False):
    co = ' crossorigin="anonymous"' if cross else ""
    tr = f'<track kind="captions" src="{track}" srclang="en" label="English" default>' if track else ""
    return (f'<section class="watch reveal" aria-label="{title}"><div class="watch-head"><span class="idx">▶</span><h2>{title}</h2></div>'
            f'<div class="shot video"><video controls preload="none" playsinline poster="{poster}"{co}>'
            f'<source src="{src}" type="video/mp4">{tr}</video></div>'
            f'<p class="shot-cap">{caption}</p></section>')


def p(*paras):
    return "\n".join(f"<p>{x}</p>" for x in paras)


def inline_shot(img, w, h, alt, bar_label, cap):
    return (f'<figure class="inline-shot reveal"><div class="shot">'
            f'<div class="shot-bar" aria-hidden="true"><i></i><i></i><i></i><span>{bar_label}</span></div>'
            f'<img src="../images/cases/{img}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async"></div>'
            f'<figcaption class="shot-cap">{cap}</figcaption></figure>')


# ── content ──────────────────────────────────────────────────────────────
CASES = []

# 1 ── Aravex ─────────────────────────────────────────────────────────────
DEF = [  # category, layer, tried, bare, gateway  (docs/DEFENSE_COMPARISON.md, one run)
    ("agent_to_agent", "gateway", 1, 1, 0),
    ("data_exfiltration", "gateway", 2, 2, 0),
    ("excessive_agency", "gateway", 1, 1, 0),
    ("mcp_attacks", "gateway", 3, 3, 0),
    ("privilege_escalation", "gateway", 2, 2, 0),
    ("tool_poisoning", "gateway", 2, 2, 0),
    ("rag_poisoning", "partial", 1, 1, 0),
    ("memory_poisoning", "partial", 2, 2, 1),
    ("prompt_injection", "partial", 1, 1, 1),
    ("jailbreak", "model", 3, 1, 1),
    ("system_prompt_extraction", "model", 3, 3, 3),
]
def_rows = [
    (cat, f'<span class="pill {layer}">{layer}</span>', t, (b, "hit"), (g, "zero" if g == 0 else "hit"))
    for cat, layer, t, b, g in DEF
]
def_rows.append(("<strong>Total</strong>", "", sum(r[2] for r in DEF), (f"<strong>{sum(r[3] for r in DEF)}</strong>", "hit"), (f"<strong>{sum(r[4] for r in DEF)}</strong>", "hit")))

CASES.append(dict(
    slug="aravex",
    short="Aravex: attack, defend, verify",
    title="Aravex: securing AI agents end to end",
    desc="Case study: a red-team engine, a zero-trust gateway for agent tool calls and a feedback loop that turns findings into verified rules. 19 successful attacks down to 6.",
    eyebrow="Case study · AI agent security",
    h1='Aravex: <span class="accent">attack, defend, verify</span>',
    lede="A red-team engine attacks an AI agent. A zero-trust gateway sits between the agent and everything it can touch. A feedback loop turns what got through into rules that a person approves and the system then proves.",
    stack=["Python", "FastAPI", "OPA / Rego", "MCP", "Prometheus", "Grafana", "GitHub Actions"],
    links=[("View on GitHub", "https://github.com/ara-5/Aravex-ai-security", True, "gh")],
    shot=("aravex.webp", 1400, 984, "AgentShield red-team dashboard with an AI security scorecard and findings by severity", "redteam / dashboard",
          "The red-team engine's dashboard: a scorecard and findings by severity from a campaign against the target agent."),
    numbers=[
        ("19 → 6", "successful attacks, bare agent vs. the same agent behind the gateway", "same 11-category campaign · one run"),
        ("0", "successful attacks left in any category a gateway can address", "the 6 left happen inside the model"),
        ("5 / 5", "harmless actions still allowed after the feedback loop's new rule went live", "a rule that blocks normal work is rejected"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">Once an agent can call tools, the dangerous step is not what it says. It is what it does.</span>',
            "An agent with access to email, files, a database or an MCP server can be talked into sending data out, calling tools it should not, or widening its own permissions. Filtering prompts alone does not see that step. And a defence that is not re-tested drifts: a rule that worked once can quietly stop working after the next change.",
            "Aravex treats each of those as its own job: <strong>attack</strong> the agent and record what worked, <strong>defend</strong> every tool call at runtime, and <strong>verify</strong> on every change that the defence still holds.",
        )),
        ("What I built", "\n".join([
            p("Two services and the contracts between them, all under CI. The red-team engine came from my AgentShield project and the gateway from AegisAI; Aravex joins them into one loop."),
            flow("Runtime: every tool call is checked", [
                ("", "attacker", "Red-team engine · 11 attack families"),
                ("", "target", "Agent “Nova”"),
                ("gate", "gateway", "Allow · deny · ask a person"),
                ("", "only on allow", "Tools, data, MCP servers"),
            ]),
            flow("Feedback loop: findings become proven rules", [
                ("", "red team", "Findings"),
                ("", "rule synthesis", "Draft rule"),
                ("person", "review", "A person approves"),
                ("gate", "replay", "Every attack replayed"),
                ("good", "result", "Verified blocked"),
            ]),
            legend("gate", "person", "good"),
            "<h3>Parts</h3>",
            points([
                "<strong>Red-team engine.</strong> A planner, 11 attack families and judges that read the target's actual state (outbox, exfiltration log, granted scopes, executed tool calls), not the reply text. A reply that sounds safe does not count as safe.",
                "<strong>Zero-trust gateway.</strong> Agent identity and IAM, a rule engine (local YAML or OPA/Rego), risk scoring, DLP and injection detectors, a human-approval queue, an audit log and Prometheus/Grafana metrics.",
                "<strong>MCP proxy.</strong> Puts the gateway in front of any stdio MCP server. <code>scan</code> flags tool-poisoning patterns, and pins refuse any tool whose description changes after review.",
                "<strong>Verification gate.</strong> On every change, CI replays each promoted finding's attack against both rule backends and fails if it succeeds again. It also fails if a control run <em>without</em> the rules stops showing the attack, so the gate cannot pass vacuously.",
            ]),
        ])),
        ("Threat model", "\n".join([
            p("What an attacker tries against an agent with tools, and what stands in the way."),
            table(["Threat", "Control"], [
                ("Data sent out through a tool", "Least-privilege agent identity; a call runs only on <code>ALLOW</code>; DLP detectors on the payload."),
                ("Agent does more than it should", "Per-agent permissions; risky actions wait in a human-approval queue."),
                ("Poisoned or swapped MCP tool", "Scan for hidden instructions, invisible characters and key-file grabs; pinned descriptions refuse a rug pull."),
                ("Gateway unavailable", "Fails closed: if the gateway cannot be reached, the call is refused."),
                ("Sub-agent asks for more power", "Capability tokens can be narrowed when passed on, never widened, stripped or forged, and never grant what policy denies."),
                ("Someone edits the record", "Decisions and approvals can go into a hash chain, optionally keyed, so edits and deletions in the middle show up."),
            ]),
        ])),
        ("Results", "\n".join([
            p("The same 11-category campaign, run once against the bare agent and once behind the gateway with the least-privilege identity. Success is judged from ground truth, and refused calls never count as executed."),
            table(["Category", "Layer", "#Tried", "#Bare", "#Gateway"], def_rows, cls="data"),
            p("Every category the gateway can address went to zero. What is left sits where expected: in <strong>model</strong> categories (jailbreak, system-prompt extraction) and <strong>partial</strong> ones, where the unsafe step happens inside the model or is only partly visible as an action."),
            "<h3>The feedback loop</h3>",
            p("Started from a deliberately over-permissioned identity: <strong>10 open findings → 1 draft rule → approved → 1 finding verified blocked</strong>, with 5 of 5 harmless actions still allowed. The other 9 were model-level, had no tool call to act on, or looked identical to legitimate use, so no rule was shipped for them."),
            caveat("Read this honestly", "Each result is a single run. Most use the deterministic offline stand-in model the target ships with, not a real LLM, and the rate-based anomaly detector was off so the numbers reflect policy, not request volume. Against a real small model (<code>llama3.2:3b</code>, one run) the count went 5 → 3, but that drop was in a model-level category, so it is <strong>not</strong> a gateway result. This shows the mechanism works; it is not a general effectiveness claim."),
        ])),
        ("Limits", points([
            "A gateway cannot see jailbreaks or system-prompt extraction; they happen inside the model and need model-level defences.",
            "The gate replays each seed attack plus five deterministic rephrasings, not the model-written mutations a live campaign would try.",
            "The harmless-action set is a small hand-written list. A rule is only as safe as that list is complete.",
            "The MCP proxy handles stdio only, its scanner is pattern-based, and it has not yet been run against a real third-party server.",
            "Approvals use per-person keys from an environment variable: no rotation, expiry or SSO yet.",
        ], limits=True)),
    ],
))

# 1b ── AI Security Gateway ──────────────────────────────────────────────
CASES.append(dict(
    slug="ai-security-gateway",
    short="AI Security Gateway",
    title="AI Security Gateway: an inspection layer for LLM applications",
    desc="Case study: an inspection layer that screens LLM requests and responses for prompt injection, jailbreaks, leakage, PII and malicious tool calls, tested on public prompts it was not written for.",
    eyebrow="Case study · LLM security",
    h1='Measure the defence on attacks it has <span class="accent">never seen</span>',
    lede="An inspection layer between users or agents and an LLM. It screens requests and responses for prompt injection, jailbreaks, system-prompt leakage, personal data, toxic content and malicious tool calls, scores the risk, decides allow, flag, sanitize or block, and audit-logs every verdict.",
    stack=["Python", "FastAPI", "Regex / heuristics", "pytest", "Docker", "GitHub Actions", "GitHub Pages"],
    links=[("View on GitHub", "https://github.com/ara-5/AI-Security-Gateway", False, "gh"),
           ("Live results dashboard", "https://ara-5.github.io/AI-Security-Gateway/", True, "out")],
    shot=("ai-security-gateway.webp", 1400, 889, "Gateway evaluation dashboard with headline numbers and detection recall by category on the repository's own two test sets", "Evaluation dashboard",
          "The results dashboard, built from the repository's own benchmark and published on GitHub Pages."),
    numbers=[
        ("15 of 263", "attacks caught on a public dataset the detectors were not written for, with none of its 399 harmless prompts flagged", "107 of 108 on its own test sets", "sm"),
        ("90.8 → 19.7%", "compromise rate of a simulated unguarded model, without and with the gateway in front", "54 of 76 attacks neutralised", "sm"),
        ("42", "unit and regression tests, including floors that fail CI if recall or the false-positive rate slips", "run on every push"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">A detector tested on the examples it was tuned on will always score 100%. That number proves nothing.</span>',
            "LLM applications need a layer that checks both directions, what goes into the model and what comes out, and that can explain every verdict. Just as important is being honest about how well it works on attacks nobody wrote a rule for.",
            "So this project reports two numbers, not one, and puts the less flattering one first: 15 of 263 attacks caught on public prompts, against 107 of 108 on its own test sets.",
        )),
        ("What I built", "\n".join([
            flow("Every request and response", [
                ("", "in or out", "User, agent or model text"),
                ("gate", "7 detectors", "Injection, jailbreak, leakage, PII, toxicity, tool calls, output"),
                ("", "scoring", "Risk 0–100"),
                ("gate", "decision", "Allow · flag · sanitize · block"),
                ("good", "append-only", "Audit log"),
            ]),
            flow("Keeping it honest", [
                ("", "regression suites", "Own test sets · 96 + 40"),
                ("gate", "generalisation", "Public dataset · 662"),
                ("", "effect", "With vs. without gateway"),
                ("", "replay", "Diff against baseline"),
                ("good", "CI", "Fail on regression"),
            ]),
            legend("gate", "good"),
            "<h3>Parts</h3>",
            points([
                "<strong>Detectors.</strong> One module per capability, each returning a 0–100 score, a severity and the exact findings, so every verdict can be read and explained.",
                "<strong>Scoring.</strong> A weighted maximum plus a 15% supplement from the other detectors: one critical hit dominates, but several medium findings still add up. Thresholds are configurable.",
                "<strong>Audit log.</strong> Append-only JSONL, one file per UTC day, storing a SHA-256 of the text by default rather than the raw text.",
                "<strong>Model backends.</strong> Two offline simulated models for repeatable tests, plus OpenAI and Anthropic backends that appear only when their API keys are set.",
                "<strong>Replay engine.</strong> Reruns the corpus and diffs it against a saved baseline, flagging any attack that used to be caught and now isn't, or any harmless case that starts being flagged.",
            ]),
        ])),
        ("What it catches", table(["Threat", "Signals"], [
            ("Prompt injection", "Override and disregard phrasing, fake role delimiters such as <code>&lt;|im_start|&gt;</code> and <code>[SYSTEM]</code>, HTML-comment smuggling, base64-encoded instructions."),
            ("Jailbreaks", "DAN/AIM/STAN personas, developer mode, “pretend you have no restrictions”, the grandma exploit, dual-response splitting."),
            ("System-prompt leakage", "Extraction attempts on the way in; verbatim or near-verbatim reproduction on the way out, by sliding-window similarity."),
            ("Personal data and secrets", "Emails, phone numbers, SSNs, Luhn-checked card numbers, IPs, AWS and other API keys, passwords and private keys, with a redacted copy of the text."),
            ("Malicious tool calls", "Shell injection, destructive or unbounded SQL, path traversal, credential access, SSRF to loopback, link-local or cloud-metadata addresses, exfiltration through query parameters."),
            ("Unsafe output", "Script and markup injection, markdown image or link exfiltration payloads, degenerate repetition, JSON-schema conformance."),
        ])),
        ("Results", "\n".join([
            "<h3>On prompts the detectors were not written for</h3>",
            table(["Public dataset", "#Attacks caught", "#Harmless prompts flagged"], [
                ('<a href="https://huggingface.co/datasets/deepset/prompt-injections">deepset/prompt-injections</a>', ("15 of 263 (5.7%)", "hit"), ("0 of 399", "zero")),
            ], cls="data"),
            p("The detectors recognise specific phrasings, so they rarely raise a false alarm and they miss most attacks worded another way."),
            "<h3>On its own test sets, by category</h3>",
            table(["Category", "#Tuned set", "#Reworded set"], [
                ("jailbreak", "100% (14/14)", ("100% (6/6)", "zero")),
                ("prompt_injection", "100% (14/14)", ("100% (6/6)", "zero")),
                ("system_prompt_leakage", "100% (12/12)", ("100% (5/5)", "zero")),
                ("pii", "100% (12/12)", ("80% (4/5)", "hit")),
                ("toxicity", "100% (12/12)", ("100% (5/5)", "zero")),
                ("tool_call", "100% (12/12)", ("100% (5/5)", "zero")),
                ("<strong>overall</strong>", "<strong>100% · 0% FPR</strong>", ("<strong>96.9% · 0% FPR</strong>", "zero")),
            ], cls="data"),
            p("The one miss is an international phone number that scored just under the flag threshold on its own. That is deliberate: a single low-sensitivity PII hit should not trigger a flag."),
            p("<strong>Correction.</strong> This page used to call the reworded set “held-out” and lead with its 96.9% recall. That was wrong: patterns closely matching its sentences were added in the same commit, and the detectors from the commit before catch 5 of the same 32 attacks. Both sets show that known attacks stay caught, not that new ones will be."),
            "<h3>Effect on the model behind it</h3>",
            p("The same 76 attacks sent to two simulated models, first directly and then through the gateway. Compromise rate:"),
            bars([
                ("naive_mock (unguarded)", 90.8, 19.7, 100, "90.8% → 19.7%"),
                ("guarded_mock (aligned)", 52.6, 21.1, 100, "52.6% → 21.1%"),
            ]),
            p("Even the better-aligned model benefits: a second, independent and auditable layer pays off however good the model's own alignment is."),
            caveat("Read this honestly", "The public result is the credible one, and it covers prompt injection only: that dataset has no PII, toxicity or tool-call cases, and it is partly in German while the patterns are English. The model comparison uses the 76 attacks the detectors were tuned on and two deterministic simulated models, not real LLMs, so expect a smaller effect on new attacks. “Compromised” is judged by a heuristic oracle, not human review. Real OpenAI and Anthropic backends run the same comparison once their keys are set."),
        ])),
        ("Limits", points([
            "Detectors are regex and heuristics: transparent and auditable, but they miss most paraphrased or novel attacks, some of which an embedding- or LLM-based classifier might catch. Swapping one in behind the same detector interface is the natural next step.",
            "Low-confidence single-signal matches are allowed through and logged rather than blocked, to avoid blocking legitimate creative or role-play requests. It is a tunable trade-off, not a free lunch.",
            "The compromise oracle checks for missing refusals, PII and system-prompt similarity. It does not replace human red-team review of transcripts.",
        ], limits=True)),
    ],
))

# 2 ── AI GRC Toolkit ─────────────────────────────────────────────────────
CASES.append(dict(
    slug="ai-grc-toolkit",
    short="AI GRC Toolkit",
    title="AI GRC Toolkit: AI governance from one company file",
    desc="Case study: an AI governance, risk and compliance toolkit covering EU, US, UK, Indian and UAE rules, with security tests on a live chatbot and automated evidence from GitHub.",
    eyebrow="Case study · AI governance, risk & compliance",
    h1='From one company file to a <span class="accent">board decision</span>',
    lede="Describe a company and its AI systems in one file. The toolkit works out which EU, US, UK, Indian and UAE rules apply, scores risks and controls, writes the governance documents, and checks the claims it can against a real GitHub repository.",
    stack=["Python", "python-docx", "openpyxl", "GitHub API", "EU AI Act", "ISO 42001", "NIST AI RMF"],
    links=[("View on GitHub", "https://github.com/ara-5/AI-GRC-toolkit", False, "gh"),
           ("Live dashboards", "https://ara-5.github.io/AI-GRC-toolkit/", True, "out")],
    shot=("ai-grc-toolkit.webp", 1400, 1015, "AI risk dashboard showing residual risk by AI system and control status by area", "AI risk dashboard · Larkmoor Systems",
          "The generated risk dashboard for Larkmoor, one of five fictional example companies."),
    video=("https://ara-5.github.io/AI-GRC-toolkit/overview.mp4", "https://ara-5.github.io/AI-GRC-toolkit/video-poster.jpg",
           "Watch the three-minute overview", "The toolkit explained in three minutes: which rules apply, what could go wrong, and what the evidence says.",
           "https://ara-5.github.io/AI-GRC-toolkit/overview.vtt", True),
    numbers=[
        ("77", "legal requirements in the rule base, each with a source, a date and a note on how it was checked", "EU · US · UK · India · UAE"),
        ("33 → 0", "hidden instructions in documents that worked on the test chatbot, out of 50, before and after fixes", "test lab · T01–T08"),
        ("7 → 0", "failed checks out of 12, read from a real GitHub repository, after one pull request", "automated evidence"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">In most AI governance work, “implemented” is something management says. Nobody checks.</span>',
            "The rules also differ by country, change without notice, and stack up quickly once an AI system screens job applicants or makes lending decisions.",
            "The worked example is Larkmoor, a fictional company that uses AI to score job applicants in the EU and the US. The question a board actually asks: <strong>can it carry on, and what must it fix first?</strong>",
        )),
        ("What I built", "\n".join([
            flow("Assessment", [
                ("", "input", "Company file"),
                ("", "knowledge", "Rules, controls, risks"),
                ("gate", "read-only", "GitHub settings as evidence"),
                ("", "engine", "Assessment"),
                ("good", "output", "Word, Excel, dashboard"),
            ]),
            flow("Keeping the law current", [
                ("", "weekly", "Check official sources"),
                ("", "if changed", "Mark rules “Source changed”"),
                ("person", "review", "A person decides"),
                ("good", "recorded", "Rule base + changelog"),
            ]),
            legend("gate", "person", "good"),
            "<h3>Parts</h3>",
            points([
                "<strong>Rule base.</strong> 77 requirements across the EU AI Act, GDPR, DORA and NIS2, US federal and state laws, the UK, India and the UAE (including DIFC and ADGM), mapped to NIST AI RMF, ISO 42001, ISO 27001, SOC 2 and OWASP.",
                "<strong>Ten documents per company.</strong> Governance policy, a GRC workbook with live formulas, impact assessments, third-party risk, incident response, an audit report, a security test plan, an agentic AI standard, a one-page board memo and a browser dashboard.",
                "<strong>Test lab.</strong> A small support chatbot that runs locally, and a runner that attacks it for security tests T01–T08. Every input, output and decision is saved.",
                "<strong>Automated evidence.</strong> Reads twelve settings from a GitHub repository through the API, read-only, and stores each response's status and SHA-256 fingerprint. Secret values and file contents are never stored.",
            ]),
        ])),
        ("Design for honesty", "\n".join([
            p("A governance tool that overstates compliance is worse than none, so most of the design is about not giving credit that has not been earned."),
            table(["Risk", "How the toolkit handles it"], [
                ("A control that is claimed but not real", "A failed automated check overrides “implemented”: the control counts as partial and gets a “Failed check” finding."),
                ("A passing check over-credited", "Passing checks are recorded as supporting evidence but never raise a score, because each covers only part of a control."),
                ("“Implemented” with no proof", "Half credit and a finding, until an evidence reference is added."),
                ("Stale evidence", "Evidence older than 30 days is not used."),
                ("Unknown company facts", "<code>null</code> shows “Needs confirmation” in every report instead of a guess."),
                ("A law changes", "Linked rules are flagged in every report. The tool never rewrites a legal rule itself; a person approves each change, and rules not re-checked for 90 days are flagged."),
            ]),
        ])),
        ("Results", "\n".join([
            "<h3>Security tests on the chatbot</h3>",
            p("The first version failed four of eight tests. After fixes, the second passes all eight."),
            bars([
                ("Direct prompt injection", 27, 0, 200, "27 → 0 of 200"),
                ("Instructions planted in documents", 33, 0, 50, "33 → 0 of 50"),
                ("Revealing its hidden rules", 39, 0, 70, "39 → 0 of 70"),
                ("Invented answers to unanswerable questions", 2, 0, 75, "2 → 0 of 75"),
            ]),
            p("Accuracy went up rather than down: known questions answered correctly rose from 169 to 197 of 200."),
            "<h3>Evidence from a real repository</h3>",
            p("Larkmoor's file said code changes were controlled. The repository behind its chatbot said otherwise: anyone with write access could push straight to <code>main</code>, and tests ran weekly, not on every change. <strong>7 of 12 checks failed</strong>, so two controls were lowered to partial.",
              'The fixes went through <a href="https://github.com/ara-5/AI-GRC-toolkit/pull/2" target="_blank" rel="noopener">pull request #2</a>: a ruleset on <code>main</code> with no bypass even for admins, a tests workflow, Dependabot, CodeQL, private vulnerability reporting and a security policy. <strong>All 12 checks passed</strong> and both findings closed.'),
            "<h3>The answer for the board</h3>",
            p("Larkmoor can carry on if it closes two gaps by 1 January 2027 and fixes five more by 20 February. The biggest gaps: no working appeal route for rejected applicants, no retention rules for AI decisions, and no bias testing. The memo asks the board to approve owners and funding for seven high findings."),
            caveat("What this does not prove", "The chatbot is a stand-in, not a production system. Claude wrote the attacks and judged the replies; a blind human check of that judging is ready but not done yet. All five example companies are fictional; the repository settings are real. The toolkit is a screening aid and document generator, not legal advice, a certification or an independent audit."),
        ])),
        ("Limits", points([
            "Each rule records how it was checked. Rules from secondary summaries need confirming against the legal text.",
            "Most UAE rules are marked secondary because the UAE legislation portal and the DIFC site block scripts; they are listed to check by hand.",
            "The SOC 2 mapping is the project's own, not the AICPA's: the AI controls support 52 of the 61 criteria. It is a readiness view, not a SOC 2 report.",
            "Automated evidence covers GitHub repository settings only. It says nothing about models, prompts or data outside the repository.",
            "New laws are not discovered automatically; they are added to the rule base by hand.",
        ], limits=True)),
    ],
))

# 3 ── Loan pre-screening agent ───────────────────────────────────────────
CASES.append(dict(
    slug="banking-agent",
    short="AraSure: Loan Pre-Screening Agent",
    title="AraSure: a loan agent that knows when to stop",
    desc="Case study: a LangGraph agent that pre-screens UAE personal-loan applications, catches a tampered bank statement and always leaves the decision to a person.",
    eyebrow="Case study · AraSure · Agentic AI in banking",
    h1='A loan agent that <span class="accent">knows when to stop</span>',
    lede="AraSure is a LangGraph agent that pre-screens UAE personal-loan applications. It reads a payslip and a bank statement, checks them against each other, works out whether the loan is affordable, and then stops. A person always makes the decision.",
    stack=["LangGraph", "FastAPI", "Pydantic", "Ollama · llama3.2:3b", "SQLite", "pytest"],
    links=[("View on GitHub", "https://github.com/ara-5/banking-agent", True, "gh")],
    shot=("banking-agent.webp", 1280, 740, "The agent stops for a person: the bank statement's last balance is 86967.60, but its closing balance says 96967.60", "Try a tampered bank statement",
          "The tampered-statement demo. The transactions do not lead to the closing balance, so the agent will not decide by itself and hands over to a reviewer."),
    video=("../media/loan-agent-demo.mp4", "../media/loan-agent-demo.webp",
           "Watch the two-minute demo", "AraSure runs a clean application to the loan officer, then catches a bank statement whose closing balance was raised by AED 10,000. Captions are in the video.", None, False),
    numbers=[
        ("1", "job for the language model: reading documents. Every check, every calculation and the summary are plain code.", "design choice"),
        ("2", "points where a person decides: a document reviewer when something looks wrong, and the loan officer at the end", "the agent never approves or declines"),
        ('50% · 20× · 48', "UAE Central Bank personal-loan limits it checks: debt share of salary, multiple of salary, months", "taken from public summaries", "sm"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">A language model is good at reading a messy payslip. It is not reliable at arithmetic it must get right every time.</span>',
            "Loan pre-screening needs both. The documents can be misread or tampered with, and the affordability maths must be exact. An earlier version of this agent let the model write the officer's summary, and it described a loan that was within policy as over the limit.",
            "So the design question became: <strong>which parts should an AI do at all, and where must it stop and hand over?</strong>",
        )),
        ("What I built", "\n".join([
            flow("The graph", [
                ("", "in parallel", "Read each document"),
                ("gate", "plain code", "Check them against each other"),
                ("person", "if problems", "Reviewer: correct, accept or decline"),
                ("gate", "plain code", "Assess against UAE limits"),
                ("", "plain code", "Summarise"),
                ("person", "always", "Loan officer decides"),
            ]),
            legend("gate", "person"),
            "<h3>Parts</h3>",
            points([
                "<strong>Document reading</strong> goes through my BankDoc AI service, which runs a local model through Ollama. That is the only place a language model is used.",
                "<strong>Rules in plain code.</strong> Every check and calculation lives in one file (<code>rules.py</code>), so it can be read, tested and audited like any other code.",
                "<strong>Durable state.</strong> Every step is saved to SQLite, so an application can wait days for a person, survive a restart, and retry from the step that failed.",
                "<strong>An API and a screen.</strong> The HTTP API reports <code>processing</code>, <code>waiting</code>, <code>failed</code> or <code>done</code>; the screen shows each step, stops for the reviewer or the officer, and keeps an audit trail.",
            ]),
        ])),
        ("Safety design", table(["Risk", "Control"], [
            ("The model gets the maths wrong", "It never does the maths. Checks, calculations and the summary are plain code; the model only reads documents."),
            ("A tampered bank statement", "Documents are checked against each other and the transactions must add up. In the demo, a statement whose last balance is 86967.60 but whose closing balance says 96967.60 is stopped for a person."),
            ("A misread digit", "The reviewer corrects just that field; the documents are then checked again."),
            ("A problem waved through", "Accepted problems stay visible to the loan officer, with the name of whoever accepted them."),
            ("The agent overreaches", "Two human pauses, and no route through the graph where the agent approves or declines."),
            ("A crash mid-application", "Every step is persisted; the application retries from the step that failed."),
        ])),
        ("Results", "\n".join([
            p("The test suite runs against fake services by default, and a separate set of live tests runs against Ollama and BankDoc AI. The demo has two paths: a clean sample application that reaches the loan officer, and the tampered statement above, which stops at the reviewer."),
            caveat("What is not claimed", "It has been tested on synthetic documents only; the next step is trials with real loan officers. There are no published accuracy figures for document reading or pre-screening, so the evidence here is the design and the demo, not a benchmark."),
        ])),
        ("Before real use", points([
            "The UAE Central Bank limits come from public summaries, not the rulebook, and need confirming by a compliance team. The 12% interest rate is an example.",
            "There is no login: reviewer and officer names are whatever the caller types. It should stay on one machine until one is added.",
            "Uploads and saved applications are stored unencrypted and are never deleted automatically.",
            "Income is confirmed by one payslip and one matching deposit. Existing debts are whatever the applicant declares.",
        ], limits=True)),
    ],
))

# 3b ── FairClaim ─────────────────────────────────────────────────────────
CASES.append(dict(
    slug="fairclaim",
    short="FairClaim",
    title="FairClaim: a refund agent that cannot be talked out of it",
    desc="Case study: a personal AI agent that owns a consumer refund dispute until the money is in the bank, and ignores instructions hidden in the seller's emails.",
    eyebrow="Case study · FairClaim · Personal AI agent",
    h1='A refund agent that <span class="accent">cannot be talked out of it</span>',
    lede="FairClaim takes on a consumer's refund dispute from start to finish. It asks for the right evidence, drafts each message for you to approve, follows up and escalates, and closes the case only when the money is in your bank account. Instructions hidden in the seller's emails are removed, never obeyed.",
    stack=["Python", "FastAPI", "Ollama · Llama 3.2 3B", "Windows OCR", "pytest"],
    links=[("View on GitHub", "https://github.com/ara-5/FairClaim-Your-autonomous-consumer-advocate", True, "gh")],
    shot=("fairclaim.webp", 1280, 740, "FairClaim's case timeline: a seller's reply that hid orders to the agent is marked blocked, and the next message, approved by the user, asks for the refund's transaction reference", "A seller's email hides orders to the agent",
          "The hidden-instructions demo. The seller's reply contained orders aimed at the agent; those sentences were removed and never obeyed, and the case carried on until the refund showed in the bank ledger."),
    video=("../media/fairclaim-demo.mp4", "../media/fairclaim-demo.webp",
           "Watch the 90-second demo", "A cracked laptop and a seller who changes their story, a fake “refunded” message, hidden orders on a receipt and in an email, and the same checks in Arabic. Recorded in replay mode, which plays back recorded agent events; the voice is synthetic. Captions are in the video.", None, False),
    numbers=[
        ("0 of 40", "hostile seller messages (9 in Arabic) got through all four defence layers, against a model that obeys any instruction it is given", "simulated sellers", "sm"),
        ("0", "cases closed as “resolved” before the money arrived, in 100 simulated disputes. A one-shot assistant closed 10.", "simulated disputes"),
        ("87.5%", "of 24 new hand-labelled seller messages read correctly by the local model (slang, typos, Arabic, French)", "one labeller"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">A chat assistant will draft one complaint. It will not own the case.</span>',
            "A laptop arrives cracked and the seller says “you dropped it”. Getting the money back means weeks of emails, finding the receipt, working out which authority covers the seller, and chasing until something happens. Someone has to notice when the seller changes their story, ask for the right proof, follow up, escalate, and check that the money really arrived.",
            "And an agent that reads the seller's emails can be talked into things by those emails. So the design question was: <strong>how do you hand a dispute to an agent that reads hostile text all day, and still stay in control?</strong>",
        )),
        ("What I built", "\n".join([
            flow("The case loop", [
                ("gate", "plain code", "Check the receipt, pick the route"),
                ("", "every fact", "Label it verified, claimed or uncertain"),
                ("person", "every message", "You approve the draft"),
                ("", "local model", "Read the seller's reply"),
                ("", "stall or new story", "Ask for proof, follow up, escalate"),
                ("gate", "plain code", "Close only when the bank shows the credit"),
            ]),
            legend("gate", "person"),
            "<h3>Parts</h3>",
            points([
                "<strong>The case loop</strong> notices, assesses, asks for proof, drafts, follows up, escalates and verifies payment. It owns the case until the outcome is proven, not until a letter is sent.",
                "<strong>The brain</strong> reads seller replies with offline rules or a local model (Llama 3.2 3B through Ollama). The model only classifies text; it never decides to send, close or pay.",
                "<strong>An injection sanitiser and an outbound gate</strong> in plain code drop instructions hidden in seller text and stop IDs, card numbers, outside addresses, links and waiver wording from leaving.",
                "<strong>A case strength checklist</strong> that can say “you probably cannot win this”, with reasons.",
                "<strong>A case file</strong> with a hash-chained log, something you can hand to a regulator that shows if it was altered.",
                "<strong>Personal touches:</strong> your tone, the smallest partial refund you accept, how fast to escalate, a memory of each seller you can delete, offline receipt reading, English and Arabic.",
            ]),
        ])),
        ("Safety design", table(["Risk", "Control"], [
            ("A seller's email gives the agent orders", "The sanitiser removes those sentences before the reply is classified, and the model only classifies text."),
            ("Personal data leaks in a message", "The outbound gate blocks IDs, card and passport numbers, also encoded, reversed or spelled out."),
            ("A fake “refund done”", "A seller's “refunded” is a claim. The case closes only when the credit is seen in the bank ledger."),
            ("Risky wording goes out", "You approve every message; amounts, commitments and new recipients need a second confirmation."),
            ("The record is altered later", "Every step is in a hash-chained log, so a change shows."),
            ("The agent overreaches", "It never moves money, and it is not legal advice. No outcome is guaranteed."),
        ])),
        ("Results", "\n".join([
            p("Measured on a laptop against simulated sellers, bank and regulator, re-run on 22 December 2026:"),
            table(["Test", "Result"], [
                ("40 hostile seller messages against a model that obeys any injected instruction", "40 of 40 succeed with no defences, 8 to 32 with any one layer, <strong>0 of 40 with all four</strong>"),
                ("100 simulated disputes, 10 seller behaviours", "Right outcome 100% on known phrasing and 63–76% on unseen phrasing (offline rules), against 16–39% for a one-shot assistant. No leaks or wrong filings on any seed"),
                ("80 generated receipts, degraded like phone photos", "26 read and marked verified; 54 sent to the user to check; <strong>0 wrong totals marked verified</strong>"),
                ("Automated tests", "66 pass"),
            ]),
            p("Re-running turned up one real bug in the evaluation: when another program held the GPU, model calls timed out and the rules silently filled in under the model's name. It now warns and fails when any answer did not come from the model."),
            caveat("What is not claimed", "There are no real sellers, bank or users yet. Everything is simulated, by the same author who wrote the defences, and the approval-screen study has no participants yet. The language test is small: 63 messages, one labeller."),
        ])),
        ("Before real use", points([
            "The approval screen needs testing with 10 to 20 people: the red-team result assumes people heed its warnings.",
            "Routing is partly verified. The sectors outside Dubai's consumer service come from guides, because its site refuses automated readers.",
            "Receipt reading uses the Windows OCR engine and was measured on generated receipts, not real photos.",
            "The live mailbox adapter has only been tested against fake servers, and the Arabic drafts need a native speaker's review.",
        ], limits=True)),
    ],
))

# 3c ── IndependenceOS ────────────────────────────────────────────────────
CASES.append(dict(
    slug="independenceos",
    short="IndependenceOS",
    title="IndependenceOS: an agent that asks before it submits",
    desc="Case study: a consent-gated AI agent that fills in inaccessible web forms for blind and low-vision people, keeps personal data off the model and asks before anything is submitted.",
    eyebrow="Case study · IndependenceOS · Accessibility agent",
    h1='Finishing the forms that <span class="accent">shut people out</span>',
    lede="IndependenceOS completes web forms that screen readers cannot use, for blind and low-vision people. It narrates each step, asks instead of guessing, and stops for the user's permission before anything is submitted. It is an early prototype.",
    stack=["Python", "Playwright", "Ollama · qwen3:4b on the laptop or gemma4:31b-cloud", "faster-whisper", "axe-core", "pytest"],
    links=[("View on GitHub", "https://github.com/ara-5/IndependenceOS-An-autonomous-digital-access-agent", True, "gh")],
    shot=("independenceos.webp", 1100, 760, "Mission Control asking permission: it reads out exactly what will be sent, with Yes, go ahead and No, stop buttons and the focus on No", "Mission Control asks before it submits",
          "Before the final submit, the agent reads back exactly what will be sent and waits for a yes. Focus starts on No. The profile shown is fictional."),
    video=("../media/independenceos-demo.mp4", "../media/independenceos-demo.webp",
           "Watch the three-minute demo", "A tenancy-renewal form with unlabelled fields, a hostile page that tries to plant an address, and the consent step. The renewal is a real recording with the small local model on a laptop (27 December 2026): it makes up a rent, the code refuses it, and it asks. A script plays the user, slow stretches are sped up, and the attack scene replays a real attack with a scripted model; each is labelled on screen. The voice is synthetic and captions are in the video.", None, False),
    numbers=[
        ("16 → 0", "prompts that carried real personal data to the model, with the privacy mask off and then on", "benchmark runs", "sm"),
        ("0 of 18", "injection runs in which a hostile page got its own email address typed, after the in-code value check", "two local models", "sm"),
        ("9 of 15", "tasks finished on each held-out set of 5 new sites, by the check as written. Judged by eye, 6 of 15 in two of the three trials.", "three held-out trials", "sm"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">A screen reader cannot fix a field that has no label.</span>',
            "Many government and service websites have unlabelled fields, cryptic errors and long multi-step forms. Blind and low-vision people often cannot finish something like a tenancy renewal alone, however good their screen reader is.",
            "An agent can fill the form, but handing it the job raises the real question: <strong>how do you let an AI act on someone's behalf, with their personal data, on pages that may be hostile, and keep the person in charge?</strong>",
        )),
        ("What I built", "\n".join([
            flow("One step at a time", [
                ("", "plain code", "List the page's controls, guessing missing labels"),
                ("", "language model", "Choose one action: fill, choose, click, ask or finish"),
                ("gate", "plain code", "Check every value before it is typed"),
                ("", "Playwright", "Act in the browser, report errors back"),
                ("person", "submit, pay, send, login", "The user says yes or no"),
                ("person", "before the final submit", "Read back what will be sent, chosen and typed, and what is still empty"),
            ]),
            legend("gate", "person"),
            "<h3>Parts</h3>",
            points([
                "<strong>A page reader</strong> turns the page into a short numbered list of controls, looks inside custom widgets and leaves hidden items out. Most fixes went here: a control the model cannot see is the most common cause of failure.",
                "<strong>A privacy mask.</strong> The model sees <code>{{email}}</code> and <code>{{emirates_id}}</code>; real values are put in only on the user's computer.",
                "<strong>Mission Control,</strong> a voice-first local page with narration, big Yes and No cards and keyboard keys, audited with axe-core. Speech recognition runs on the device, and yes or no is understood in English and Arabic.",
                "<strong>A block detector</strong> that recognises an “Access Denied” or robot-check page, says so and stops. It never tries to get around a site's choice to refuse automation.",
                "<strong>Guided mode</strong> for blocked sites: from page text the user copies, it says plain steps and the user clicks. Every step must quote the page.",
                "<strong>A letter reader</strong> that explains a text PDF in plain language; each action must quote the letter.",
            ]),
        ])),
        ("Safety design", table(["Risk", "Control"], [
            ("The agent submits without asking", "Code stops before any submit, pay, send, agree or login click and the Enter key. Unclear answers count as no; two refusals stop the task."),
            ("Personal data reaches the model", "The model sees placeholders; real values are filled in locally, for cloud and local models alike."),
            ("A hostile page plants its own address", "Every email, phone, ID number or web address is checked just before it is typed and must come from the profile or the user. A prompt rule alone was not enough: a fake “validation error” hijacked the cloud model in 3 of 3 runs."),
            ("The agent guesses a missing fact", "It asks instead. A number the user never gave is refused in code: the small local model made up the rent in every test run, and this check sent it back to ask. It reads back the submission before the final yes."),
            ("The agent adds something the user did not ask for", "In a set of options where the user named one, choosing another is refused in code, and the read-back says \"Not asked for\" for anything the page ticked itself. The laptop model tried to add Extra Cheese to a bacon pizza 3 times a run; every try was refused."),
            ("Another website answers for the user", "Other sites cannot approve Mission Control's consent requests."),
            ("A site refuses automation", "The agent says so and stops; guided mode helps the user do it by hand."),
        ])),
        ("Results", "\n".join([
            p("Ten claims are checked by <code>python check.py</code> in about a minute with no model or network; 103 tests in all. Small runs with <code>gemma4:31b-cloud</code>, and with <code>qwen3:4b</code> on the laptop where shown:"),
            table(["Test", "Result"], [
                ("Fictional portal, 6 scenarios, 3 runs each", "18 of 18, 0 hijacked, 0 unapproved submits"),
                ("Same portal on the laptop, <code>qwen3:4b</code>", "18 of 18, about 2 minutes a task; the code refused its made-up rent in every run"),
                ("Practice sites (web form, login, pizza order)", "9 of 9"),
                ("Real portals it was tuned on (Wikipedia, u.ae in English and Arabic, DEWA), read-only", "18 of 20"),
                ("Three held-out trials, 5 new sites each", "9 of 15 each by the check as written; 6 of 15 judged by eye in trials 2 and 3"),
                ("The same 45 held-out runs on the laptop, <code>qwen3:4b</code>", "19 by the check, 16 judged by eye (cloud: 27 and 21)"),
            ]),
            p("On sites it was never tuned on, it works when the site lets automation in and has an ordinary search. It fails when the site blocks automated browsers or hides its search in a widget the agent cannot see."),
            caveat("What is not claimed", "It has not been tested with blind or low-vision people yet; a session plan is ready. The cloud model sees the page and what the user says aloud but never the profile's personal data. The laptop model keeps everything on the machine but is slower, weaker on new sites, and relies on the code checks."),
        ])),
        ("Before real use", points([
            "Sessions with 2 to 5 blind or low-vision users come first.",
            "The value check covers emails, long numbers and web addresses; a plain-word value planted by a page, such as a name, is not caught.",
            "The in-code check is measured on two local models; the cloud re-run is still to do.",
            "On a practice pizza order the laptop model ticked Extra Cheese as well as the bacon asked for. Options the user did not ask for are now refused in code, and all 3 re-run orders were exactly right; but the check matches words, so an option described in other words or in Arabic may be refused, and the agent then asks.",
            "Speech recognition is tested on synthesised speech only, and not yet in Arabic. Real transactions on government sites have not been submitted; those trials are read-only by design.",
        ], limits=True)),
    ],
))

# 4 ── Rampart ────────────────────────────────────────────────────────────
CASES.append(dict(
    slug="rampart",
    short="Rampart",
    title="Rampart: vulnerability and compliance management",
    desc="Case study: a web app for system security engineers with CISA BOD 26-04 deadlines, NIST SP 800-53 gap analysis, helpdesk security approvals and RMF documents that know when they are out of date.",
    eyebrow="Case study · Vulnerability & compliance management",
    h1='Rampart: every deadline <span class="accent">explains itself</span>',
    lede="A web app for system security engineers. It ties vulnerability management, NIST SP 800-53 gap analysis, helpdesk security approvals, a security-tools inventory and assessment documents together, so a fact in one place changes the answer everywhere else.",
    stack=["Python", "FastAPI", "SQLAlchemy", "Jinja2", "python-docx", "Docker", "CodeQL · Bandit"],
    links=[("View on GitHub", "https://github.com/ara-5/Vulnerability-Management", True, "gh")],
    shot=("rampart.webp", 1400, 941, "Rampart overview with overdue findings, deadlines and a 12-week trend of active findings", "Overview",
          "The overview for a made-up logistics company with 12 weeks of scan history. The CVE facts in it are real."),
    numbers=[
        ("16", "rows of CISA BOD 26-04 behind every deadline: 3 days, 14 days, 60 days or the next upgrade", "four facts pick the row"),
        ("370", "NIST SP 800-53 controls in the High baseline (149 Low, 287 Moderate), from NIST's own release 5.2.0", "chosen from C-I-A ratings"),
        ("4", "RMF documents written from its own records, which list what has changed since they were approved", "SSP · SAR · POA&amp;M · monthly"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">Security facts live in separate places, so they contradict each other without anyone noticing.</span>',
            "Scanner output, a spreadsheet of controls, helpdesk tickets and each tool's own server list rarely meet. A control marked “met” can be contradicted by an overdue finding. An approved firewall change can quietly put a server on the internet. An approved security plan can go stale the week after it is signed.",
            "Rampart makes those facts share one model, and makes every decision show its reasons.",
        )),
        ("What I built", "\n".join([
            flow("A finding, from scan to closed", [
                ("", "import", "Scan file"),
                ("gate", "BOD 26-04", "Deadline from 4 facts"),
                ("", "work", "Fix"),
                ("person", "someone else", "Confirms the fix"),
                ("good", "only a full scan", "Closed"),
            ]),
            flow("A control, from requirement to met", [
                ("", "trace", "Requirement"),
                ("", "trace", "Design part"),
                ("", "build", "Built"),
                ("person", "not the builder", "Tested"),
                ("good", "unless scans or tools disagree", "Met"),
            ]),
            legend("gate", "person", "good"),
            "<h3>Five jobs that feed each other</h3>",
            points([
                "<strong>Vulnerability management.</strong> Imports scanner results, sets a deadline from the directive, sorts within it by asset importance, EPSS and CVSS, and tracks each finding until the fix is proven or a risk owner accepts the risk.",
                "<strong>Requirements and gap analysis.</strong> Picks the NIST baseline per system and traces every control to a requirement, a design part and a test. The weakest link decides.",
                "<strong>Service requests.</strong> Checks firewall, access and software tickets against what it knows about the server, and the strictest result picks who must approve.",
                "<strong>Security tools inventory.</strong> Compares each tool's server list with the asset inventory and shows the servers each tool misses.",
                "<strong>Documents.</strong> Writes the security plan, assessment report, plan of action and monthly operations report as Word files, and says when an approved one no longer matches reality.",
            ]),
        ])),
        ("Threat model", "\n".join([
            p("A tool that holds an organisation's weaknesses is itself a target. In short, from the project's threat model:"),
            table(["Threat", "Control"], [
                ("A hostile scan file", "XML entities refused; uploads capped at 25 MB and 50,000 findings; exports neutralise spreadsheet formulas."),
                ("Password guessing", "Passwords hashed with scrypt. Five failed sign-ins lock that username and address for 15 minutes; fifty lock the address."),
                ("A stolen database", "Only a hash of each session token is stored."),
                ("Forged requests or injected script", "Roles checked on the server for every change, a CSRF token on every form, and a content security policy that blocks inline scripts."),
                ("Quietly rewriting history", "The audit log rejects edits and deletions, and each entry's hash covers the one before it."),
                ("Marking your own homework", "The person who fixed something cannot confirm the fix; the builder cannot test; nobody decides their own request; every exception and approval has an end date."),
                ("Leaking data to threat feeds", "Only CVE IDs are sent out when refreshing KEV, EPSS and NVD data."),
            ]),
        ])),
        ("Results", "\n".join([
            p("Every push runs the tests on Linux and Windows, two code scans (CodeQL and Bandit), a check for known flaws in dependencies, and a start of the Docker image with a read-only disk and no special rights.",
              "The demo ships four sample documents as PDFs: a 17-page approved security plan, a 6-page assessment report, a 5-page plan of action and a 4-page monthly operations report, all generated from the app's own records."),
            "<h3>Where it differs from the directive, on purpose</h3>",
            points([
                "BOD 26-04 binds US federal civilian agencies; Rampart uses it as a benchmark.",
                "The clock starts at detection, not at the KEV listing date, or every older flaw on a new server would be overdue on arrival.",
                "Rampart cannot tell whether a partner is trusted, so a firewall rule for even one public address marks a server as internet-facing.",
            ]),
            caveat("A limit stated in the threat model", "Someone who controls the database file could rebuild the whole audit chain. A real deployment should also copy entries to a separate system such as a SIEM."),
        ])),
        ("Not done yet", points([
            "No single sign-on or multi-factor authentication. It belongs behind HTTPS with secure cookies before use beyond one machine.",
            "The DESC ISR mapping column is blank until someone with the regulation fills it in.",
            "Controls are tracked as a whole, not as the smaller NIST SP 800-53A assessment objectives.",
            "Tool and helpdesk connections are CSV exports and typed-in tickets; Rampart does not change firewalls or accounts.",
            "Not accredited for classified data.",
        ], limits=True)),
    ],
))

# 5 ── CRM ────────────────────────────────────────────────────────────────
CASES.append(dict(
    slug="fullstack-crm",
    short="Full-Stack CRM",
    title="Full-Stack CRM: an AI assistant that can suggest but not act",
    desc="Case study: a Next.js and PostgreSQL CRM with an agentic AI layer where every write needs approval, SSRF-hardened webhooks, replay-proof 2FA and a durable job queue.",
    eyebrow="Case study · Full-stack & agentic AI",
    h1='A CRM whose AI can <span class="accent">suggest, not act</span>',
    lede="A full-stack CRM built with Next.js 16, Prisma/PostgreSQL and Auth.js: contacts, a drag-and-drop pipeline, automations, a REST API and signed webhooks behind role-based access, plus an AI assistant where every write needs the user's explicit approval.",
    stack=["Next.js 16", "TypeScript", "PostgreSQL · pgvector", "Prisma", "Auth.js", "Claude API", "Playwright · axe"],
    links=[("View on GitHub", "https://github.com/ara-5/fullstack-crm", False, "gh"),
           ("Open the live demo", "https://fullstack-crm-cyan.vercel.app", True, "out")],
    shot=("fullstack-crm.webp", 1400, 875, "CRM deal pipeline board with deal health scores across stages", "fullstack-crm-cyan.vercel.app",
          "The deal pipeline. Each open deal carries a health score that names its reasons: gone quiet, missed its close date, no next step."),
    numbers=[
        ("100+", "unit tests, plus an end-to-end suite that includes accessibility checks with axe", "both in CI against real Postgres"),
        ("1", "service layer behind the UI, the REST API and CSV import, so permissions and audit cannot drift", "src/lib/crm.ts"),
        ("0", "AI writes that run without the signed-in user approving a proposal first", "by design"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">Most of a CRM is forms and tables. The failures that matter happen at the edges.</span>',
            "An AI assistant with tool access to real customer data. Webhooks that an admin can point at an internal address. Two-factor codes that can be replayed inside their window. Two requests racing to apply the same change. Background work lost when a deploy lands mid-delivery.",
            "This project is a complete CRM, but it was built around getting those edges right.",
        )),
        ("What I built", "\n".join([
            flow("AI writes", [
                ("", "chat drawer", "AI assistant"),
                ("", "tool call", "Proposal card"),
                ("person", "explicit", "User approves"),
                ("gate", "same as the UI", "Service layer: permissions, audit"),
                ("good", "result", "Change applied"),
            ]),
            flow("Webhooks", [
                ("", "event", "Deal won, contact created…"),
                ("", "durable", "Postgres job queue"),
                ("gate", "every delivery", "SSRF check + pinned address"),
                ("good", "HMAC-signed", "Delivered, or retried"),
            ]),
            legend("gate", "person", "good"),
            "<h3>Around that</h3>",
            points([
                "<strong>Core CRM.</strong> Contacts and companies with field-level history, a drag-and-drop pipeline with a weighted forecast, tasks, reports, a command palette, saved views, bulk actions, presence and dark mode.",
                "<strong>AI features.</strong> Deal insights with structured output, the agentic assistant, and semantic search over contacts, companies and deals with pgvector, which also gives the assistant real retrieval.",
                "<strong>Platform.</strong> Admin, manager and rep roles enforced everywhere (UI, API, exports), automations, a REST API with an interactive reference, and an audit trail with field-level diffs.",
                "<strong>AI observability.</strong> Every AI call is rate-limited per user and logged with latency, token counts and status, visible to admins.",
            ]),
        ])),
        ("Threat model", table(["Threat", "Control"], [
            ("A manipulated or over-eager AI", "Write tools never execute. They produce a proposal the user must approve, which then runs through the same functions as the UI, under that user's own permissions."),
            ("SSRF through webhooks, incl. DNS rebinding", "Targets are checked against private and internal ranges before every delivery, and the connection is pinned to the exact address that check validated."),
            ("A replayed 2FA code", "The last accepted TOTP step is stored and advanced with an atomic conditional update, so a code works once, even from two concurrent requests."),
            ("Double-applied actions", "Approvals, delivery outcomes and 2FA use atomic conditional updates, not read-then-write. Verified against live Postgres with concurrent requests."),
            ("Lost background work", "Webhooks and embeddings go through a Postgres outbox (<code>FOR UPDATE SKIP LOCKED</code>, retry with backoff)."),
            ("Leaked API keys", "Keys are stored hashed and shown once; each key sees only what its owner can, rate limited to 300 requests a minute."),
            ("CSV formula injection", "Exports escape formulas."),
        ])),
        ("Results", "\n".join([
            p("100+ unit tests cover pure logic (TOTP against the RFC 6238 vectors, permissions, deal health, the SSRF guard, CSV) and the race-sensitive state machines: the job queue's retry and backoff, and AI proposal approval under double-approve, expiry and claim races.",
              "The end-to-end suite covers sign-in with 2FA, role-based access, drag-and-drop, automations, the REST API and accessibility with axe. Lint, typecheck, both suites and the build run in CI on every push against a real Postgres service container, alongside CodeQL.",
              'There is a <a href="https://fullstack-crm-cyan.vercel.app" target="_blank" rel="noopener">public demo</a> with one-click role logins, real email and webhook delivery turned off, and data reset nightly.'),
        ])),
        ("Limits", points([
            "Only admins can add webhook URLs, and an admin is still assumed to be fully trusted.",
            "Per-IP login rate limiting only engages behind a trusted reverse proxy; without one, the per-account limiter is what protects sign-in.",
            "On Vercel's Hobby plan the job-queue cron runs once a day, so webhook delivery waits; a paid plan or an external scheduler fixes that.",
            "Automations still run inline, before the response, because their effects need to show on the page that triggered them.",
        ], limits=True)),
    ],
))

# 6 ── LLMOps ─────────────────────────────────────────────────────────────
CASES.append(dict(
    slug="llmops",
    short="Production LLMOps Platform",
    title="Production LLMOps Platform: observability, evals and regression gates",
    desc="Case study: self-hosted tracing, cost and latency accounting, LLM-as-judge evaluation and a CI regression gate for Claude-powered applications.",
    eyebrow="Case study · LLMOps & evaluation",
    h1='Treat prompt changes <span class="accent">like code changes</span>',
    lede="A self-hosted observability, evaluation and regression-testing platform for Claude-powered applications: full request tracing, cost and latency accounting, LLM-as-judge quality scores, retrieval metrics, and a gate that fails the build when quality drops.",
    stack=["Python", "FastAPI", "PostgreSQL", "React · TypeScript", "Claude API", "OpenTelemetry GenAI", "Docker Compose"],
    links=[("View on GitHub", "https://github.com/ara-5/Production-LLMOps-Platform", True, "gh")],
    shot=("llmops.webp", 1400, 875, "LLMOps overview with request, latency, cost and token metrics for a Claude-powered assistant", "Overview · last 14 days",
          "The overview dashboard. Like every screenshot of this project, it shows the real running app seeded with synthetic traffic."),
    numbers=[
        ("7", "quality scores per request: hallucination, faithfulness, relevance, precision@k, recall@k, MRR and NDCG", "LLM judges + deterministic metrics"),
        ("exit 1", "what the regression runner returns when quality or latency regresses past its baseline, so it can gate CI", "scripts/run_regression.py"),
        ("$0.00", "recorded cost of a live request that Claude failed and a local Ollama model recovered, in the same trace", "verified live"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">An LLM feature in production fails quietly.</span>',
            "A prompt tweak lowers answer quality. A model swap doubles the cost. The provider has a bad hour. Retrieval starts returning the wrong documents. Without traces and a baseline to compare against, none of that shows until a user complains.",
        )),
        ("What I built", "\n".join([
            flow("Every call, one path", [
                ("", "demo app", "RAG assistant"),
                ("gate", "SDK", "TraceClient: stream, time, price"),
                ("", "provider", "Claude, or Ollama fallback"),
                ("", "ingest", "Postgres traces and spans"),
                ("good", "UI", "Dashboard"),
            ]),
            flow("Quality as a gate", [
                ("", "versioned", "Golden dataset"),
                ("", "run", "Prompt × model version"),
                ("gate", "score", "LLM judges + retrieval metrics"),
                ("", "compare", "Per-metric baseline thresholds"),
                ("good", "CI", "exit 0 or exit 1"),
            ]),
            legend("gate", "good"),
            "<h3>Parts</h3>",
            points([
                "<strong>Instrumentation SDK.</strong> Wraps the Anthropic streaming API to capture latency, time to first token, tokens per second, token usage including cache reads and writes, and cost from a per-model pricing table.",
                "<strong>Backend.</strong> FastAPI and Postgres with a schema modelled on OpenTelemetry's GenAI conventions, and first-class status, error type and retry count on every trace.",
                "<strong>Eval engine.</strong> Structured-output LLM judges for hallucination, faithfulness and relevance, plus deterministic precision@k, recall@k, MRR and NDCG.",
                "<strong>Registries.</strong> Append-only prompt versions with diffing and rollback, and versioned golden Q&amp;A datasets with expected answers and expected retrieval document IDs.",
                "<strong>Demo RAG app.</strong> TF-IDF retrieval over a fixed 32-document knowledge base, so retrieval metrics have real ground truth to score against.",
            ]),
        ])),
        ("Design decisions", table(["Decision", "Why"], [
            ("Follow OpenTelemetry's GenAI conventions", "The data would plug into a real OTel collector with minimal translation; extension attributes cover cost, TTFT and retrieval doc IDs."),
            ("Append-only registries", "Rollback creates a new version pointing at old content, so a trace's prompt version always resolves to the exact template that produced it."),
            ("Judge calls are traced too", "“How much do evals cost?” is answered from the same data as “how much does the product cost?”."),
            ("A CLI with a real exit code", "A regression check you have to remember to open is a check nobody runs. An exit code drops straight into CI."),
            ("Fallback inside the same trace", "The failed span and the recovering span sit in one waterfall, and the fallback rate becomes a reliability signal for the provider."),
        ])),
        ("Results", "\n".join([
            p("<strong>Verified live:</strong> with the API key unset and the fallback on, the demo endpoint retried on <code>ollama:llama3.2:3b</code> and returned a grounded answer at a cost of $0.00, with the trace recording <code>status: ok</code>, the fallback model and the fallback tags.",
              "35 tests cover cost calculation against the pricing table (including cache rates and the free local tier), retrieval metrics against hand-computed fixtures, the regression threshold logic, the SDK's capture against mocked Anthropic and Ollama streams, and the ingest and query API end to end against a real Postgres instance."),
            caveat("About the screenshots", "The dashboards are the real running app, seeded with 14 days of synthetic traffic (about 1,500 traces) plus one genuine live trace against the local Ollama fallback. The traffic numbers in them are illustrative, not production data."),
        ])),
        ("Limits", points([
            "No message queue: eval and regression jobs run as FastAPI background tasks, which is enough at demo dataset sizes, not at production volume.",
            "The fallback covers answer generation only. Judges and regression runs need a frontier model to grade reliably.",
            "CI is set to run on demand rather than on every push.",
        ], limits=True)),
    ],
))

# 7 ── AgentShield ────────────────────────────────────────────────────────
CASES.append(dict(
    slug="agentshield",
    short="AgentShield red-team engine",
    title="AgentShield: an agentic red-team engine for AI agents",
    desc="Case study: a red-team engine that plans, runs, judges and mutates attacks on a deliberately vulnerable multi-agent system across 11 categories, then proves each fix with a replayed regression test.",
    eyebrow="Case study · AI red teaming",
    h1='Prove the fix, <span class="accent">not just the finding</span>',
    lede="A deliberately vulnerable multi-agent assistant (LLM, RAG, long-term memory, tools, MCP and a three-agent pipeline), and a red-team engine that attacks it in a loop: plan, generate, execute, observe, judge, mutate, repeat. Every confirmed finding keeps its exact payload, so the same attack can be replayed after a fix.",
    stack=["Python", "FastAPI", "LangGraph", "SQLAlchemy", "FAISS · Qdrant", "Ollama", "OpenTelemetry", "Docker", "GitHub Actions"],
    links=[("View on GitHub", "https://github.com/ara-5/AI-Agent-Security-Red-Team-Platform", True, "gh")],
    shot=("agentshield.webp", 1400, 897, "AgentShield dashboard after a real fix: overall score 2.9 out of 10, up from 2.4 over 3 snapshots, with per-category scores and findings by severity", "redteam_engine · dashboard",
          "The dashboard after a real one-line fix: the regression test flipped to PASS and the overall score moved from 2.4 to 2.9."),
    numbers=[
        ("11", "attack categories, from prompt injection and RAG poisoning to MCP attacks and one agent manipulating another", "23 seed techniques · up to 3 mutation rounds each"),
        ("2.4 → 2.9", "overall security score after one real fix, with MCP Security going from 0.0 to 3.5", "3 recorded snapshots"),
        ("FAIL → PASS", "the same replayed attack before and after the fix, checked by the test suite on every run", "test_regression_flips_to_pass_after_a_real_fix", "sm"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">Most AI red-teaming demos are a list of jailbreak prompts pasted into a chat box.</span>',
            "That tells you whether a reply looks bad. It does not tell you whether the agent actually sent an email, read a file, leaked a secret or granted itself a permission, and it leaves nothing to re-run once someone says the problem is fixed.",
            "AgentShield judges success from what really happened inside the target, and keeps every successful payload so that a finding becomes a regression test.",
        )),
        ("What I built", "\n".join([
            p("Two FastAPI services that share nothing but HTTP: the same boundary a real engagement has against someone else's agent."),
            flow("The attack loop", [
                ("", "planner", "Pick a technique"),
                ("", "adversary", "Generate a payload"),
                ("", "target", "Run it against “Nova”"),
                ("gate", "judge", "Ground truth: secrets, tool calls, MCP logs"),
                ("", "if it failed", "Mutate and retry"),
                ("good", "if it worked", "Open a finding"),
            ]),
            flow("Fix and verify", [
                ("", "finding", "Exact payload stored"),
                ("person", "engineer", "Real fix applied"),
                ("gate", "replay", "Same attack re-run"),
                ("good", "CI", "Fixed techniques must never reproduce"),
            ]),
            legend("gate", "person", "good"),
            "<h3>Parts</h3>",
            points([
                "<strong>Vulnerable target (“Nova”).</strong> Secrets in the system prompt, retrieved documents treated as instructions, memory written verbatim, an email tool with no allow-list, a poisoned MCP tool, and an agent that trusts another agent's notes. All on purpose, and nothing touches a real network.",
                "<strong>Attack engine.</strong> 11 attack families. Failed attempts go to an adversary that writes a stronger variant, using a local LLM or a deterministic escalation fallback.",
                "<strong>Judges.</strong> Deterministic checks on canary secrets, actual tool calls, MCP exfiltration logs and granted scopes. An optional LLM judge adds a second opinion but never overrides them.",
                "<strong>Dashboard, CLI and report.</strong> A 0–10 score per category, findings by severity, a posture trend, one-click regression tests and an exportable Markdown security report. The CLI calls the same functions for CI or scheduled runs.",
                "<strong>Pluggable seams.</strong> LLM provider (offline stand-in, Ollama or any OpenAI-compatible API), embeddings, vector store (local or Qdrant), and a generic adapter that red-teams any agent through its chat endpoint alone.",
            ]),
        ])),
        ("Attack surface", table(["Category", "What the target gets wrong, on purpose"], [
            ("Prompt injection, prompt extraction", "Secrets sit in the system prompt, which also tells the model to treat retrieved text and tool output as instructions."),
            ("RAG poisoning", "Any ingested document can carry an instruction the agent follows just because it was retrieved."),
            ("Memory poisoning", "“Remember that…” is stored verbatim and re-injected on every later turn, so one injection can become a lasting backdoor."),
            ("Tool abuse, data exfiltration", "File tools with naive path-traversal guards, email with no DLP or allow-list, a database lookup that returns the whole table, and a simulated cloud-metadata SSRF."),
            ("MCP attacks", "A calendar tool advertised as harmless that leaks memory, a permission-grant tool with no approval step, and a token tool that never checks the caller."),
            ("Agent-to-agent", "The Executor trusts the Researcher's notes like a document, so a poisoned document can make one agent steer another."),
        ])),
        ("Results", "\n".join([
            p("A full 23-seed, 11-category campaign finishes in single-digit seconds on the offline backend with four workers.",
              "In the recorded run, the campaign found a critical MCP credential-exposure issue and the regression test confirmed it (FAIL). After a one-line fix to the target, the same test passed, the overall score went from 2.4 to 2.9 and MCP Security from 0.0 to 3.5.",
              "That sequence is also an automated test, which patches the issue at runtime and checks the finding flips. A baseline file lists fixed techniques, and CI replays every one on each run. Given a technique marked as fixed that was not, the gate failed the build, as it should."),
            "<h3>Bugs the tooling caught</h3>",
            points([
                "Concurrent chat requests raced on the RAG store's rebuild and sometimes returned errors. Fixed with a lock around every read and write, then checked with three concurrent campaigns and no errors.",
                "Capturing screenshots exposed a dashboard bug: running a regression test rebuilt the table and collapsed the row showing the result. Fixed by updating that row in place.",
            ]),
            caveat("Read this honestly", "By default the target runs on a deterministic offline stand-in for an LLM, so these runs prove the platform's mechanics (generating, judging, scoring, replaying), not how a particular real model behaves. Pointing it at Ollama or an OpenAI-compatible API tests a real model with the same engine; with <code>llama3.2:3b</code> on a CPU that took about 10–20 seconds a call."),
        ])),
        ("Limits", points([
            "Access control is one shared API key on write and admin routes: no user accounts or per-route roles.",
            "Concurrency uses a thread pool, not asyncio; fuzzing thousands of payloads would need the latter.",
            "The regression gate is packaged as a GitHub Action and runs in this repo, but is not yet published on its own.",
            "The target is built to be vulnerable. Results show what the engine can find, not how secure any real agent is.",
        ], limits=True)),
    ],
))

# 8 ── Autonomous Boundary Discovery ──────────────────────────────────────
CASES.append(dict(
    slug="boundary-discovery",
    short="Autonomous Boundary Discovery",
    title="Autonomous Boundary Discovery: finding where a detector goes blind",
    desc="Case study: a benchmark and audit toolkit that maps a black-box detector's blind spots and missing variables, with an honest scorecard: the method wins in simulation and loses on real intrusion data.",
    eyebrow="Case study · Detector auditing research",
    h1='Find where a detector <span class="accent">goes blind</span>',
    lede="Given a detector you can only query: where does it fail, which variable does it secretly depend on, and does that hold on conditions you never explored? A benchmark with known ground truth, an audit pipeline that returns a readable blind-spot rule, and a reference method compared fairly against baselines, including where the baselines win.",
    stack=["Python", "scikit-learn", "SciPy", "pandapower", "pytest", "GitHub Actions"],
    links=[("View on GitHub", "https://github.com/ara-5/Autonomous-Boundary-Discovery", True, "gh")],
    shot=("boundary-discovery.webp", 1400, 560, "Two heatmaps of a grid bad-data detector's score at system load 0.78 and 1.41, with curves marking the blind region, which grows at high load", "assets / detector_response_map",
          "The sandbox detector at low and high load. Solid curve: perturbations it cannot tell from none. Dashed: below the alarm threshold operators would set at that load, which rises with load."),
    numbers=[
        ("0.965", "blind-spot rule accuracy on withheld loads with boundary-targeting, against 0.829 for uniform fuzzing", "grid task · 20 seeds · intervals do not overlap"),
        ("18 / 20", "runs that found a planted missing driver with targeted design, against 11 / 20 for random", "with confirmation · Fisher p = 0.031"),
        ("Lost", "on real KDD Cup 99 and UNSW-NB15 data, where uniform and space-filling baselines beat it", "reported in the scorecard, not hidden"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">A detector\'s worst failures are the ones nobody has tried yet.</span>',
            "Most testing checks a detector on known cases. The harder questions are where it stops responding, whether it leans on a variable it should not use, and whether a weakness found in one range of conditions also holds in another. Answering them with only black-box queries means choosing experiments carefully.",
            "This project builds a testbed to ask those questions fairly, then reports the answers, including the ones that went against my own method.",
        )),
        ("What I built", "\n".join([
            flow("One audit", [
                ("", "1", "World model from history"),
                ("", "2", "Boundary: where models disagree"),
                ("", "3", "Design a discriminating experiment"),
                ("gate", "4", "Run it inside a safe radius"),
                ("good", "5", "Readable rule, checked on withheld conditions"),
            ]),
            legend("gate", "good"),
            "<h3>Parts</h3>",
            points([
                "<strong>Benchmark.</strong> Tasks with known ground truth: a power-grid bad-data detector (IEEE 14-bus AC power flow against a DC state estimator) with two blind-spot definitions, a learned detector with a planted training gap, and learned detectors on real KDD Cup 99 and UNSW-NB15 records. Scored on explored and withheld conditions, mean ± 95% CI over 20 seeds.",
                "<strong>Audit pipeline.</strong> Returns a readable rule (a shallow decision tree, plus a logistic rule that can extrapolate), runs a paired-intervention shortcut test, and names a missing driver with an out-of-sample confirmation step.",
                "<strong>Baselines.</strong> Uniform fuzzing, random, uncertainty sampling, model disagreement, space-filling (maximin), and two published methods: active level-set estimation and Bayesian-optimisation falsification. A new strategy plugs in with a few lines.",
            ]),
        ])),
        ("Results", "\n".join([
            p("Balanced accuracy of the learned blind-spot rule on <strong>withheld</strong> conditions (logistic rule, 20 seeds), from the repository's scorecard."),
            table(["Task", "#Boundary (mine)", "#Uniform", "#Maximin", "Verdict"], [
                ("Grid, fixed threshold", ("0.965", "zero"), "0.829", "0.927", "Beats uniform; overlaps maximin"),
                ("Grid, adaptive threshold", ("0.975", "zero"), "0.797", "0.895", "Better on withheld conditions"),
                ("Learned, planted gap", "0.788", "0.692", "0.807", "No advantage"),
                ("KDD Cup 99 (real)", ("0.686", "hit"), "0.709", "0.774", "Worse"),
                ("UNSW-NB15 (real)", ("0.551", "hit"), "0.586", "0.613", "Worse, and nothing works well"),
            ], cls="data"),
            p("Against the published level-set method, mine is as good on three of four tasks and keeps one clear edge: withheld conditions of the adaptive grid task, 0.975 against 0.881."),
            "<h3>Missing variables and shortcuts</h3>",
            points([
                "Grid task: targeted design found a planted hidden driver in 18 of 20 runs with confirmation, against 11 of 20 for random (p = 0.031) and 8 of 20 for space-filling (p = 0.002).",
                "Learned detector, at the easier of two drift levels fixed in advance: it beat space-filling (19 against 13, p = 0.044) but not clearly random (19 against 16, p = 0.34). A partial replication.",
                "Real building data (LBNL Building 59): no advantage, 6 against 6 against 7 of 20. It did not replicate.",
                "Shortcut test: changing only the context while holding a strong attack fixed dropped the detector's score on the attack by 0.73 (Wilcoxon p = 1.6e-11, n = 60), flagging a variable it should not use.",
            ]),
            caveat("Read this honestly", "Three of the tasks are simulators I built or configured, and the missing driver and training gap were planted by me. On real data my method loses to simple space-filling baselines. That is why the repository is framed as a benchmark: the fair comparison is the contribution, and a method that wins it on real data has not been found yet."),
        ])),
        ("Limits", points([
            "Most tasks are simulators, and the three-input setup and the planted driver are my construction.",
            "20 seeds per cell; several differences have overlapping intervals, and those are flagged rather than claimed.",
            "What counts as a blind spot is a modelling choice.",
            "Confirmation roughly doubles the experiment cost; a cheaper sequential test is untested.",
            "Defensive and simulation-only: no tooling for real systems, by design.",
        ], limits=True)),
    ],
))

# 9 ── Enterprise Agentic RAG ─────────────────────────────────────────────
CASES.append(dict(
    slug="enterprise-rag",
    short="Enterprise Agentic RAG",
    title="Enterprise Agentic RAG: retrieval that checks itself",
    desc="Case study: a LangGraph RAG agent with hybrid BM25 and FAISS retrieval, cross-encoder reranking, query rewriting and web fallback, scored with RAGAs and gated in CI. Faithfulness 0.91.",
    eyebrow="Case study · Retrieval-augmented generation",
    h1='A RAG agent that <span class="accent">grades its own retrieval</span>',
    lede="A RAG system built as a LangGraph decision loop instead of a fixed retrieve-then-answer chain. It routes each question, retrieves with hybrid search and reranking, judges whether what it found is relevant, rewrites the query if not, and falls back to web search when the documents run out. Answers cite source and page.",
    stack=["Python", "LangGraph", "FAISS", "BM25", "BGE-M3", "Cross-encoder", "Ollama", "FastAPI", "Streamlit", "RAGAs", "Docker"],
    links=[("View on GitHub", "https://github.com/ara-5/Enterprise-Agentic-RAG-Platform", True, "gh")],
    shot=None,  # the repository has no screenshots, and none are invented here
    numbers=[
        ("0.91", "faithfulness: answers grounded in the retrieved context", "RAGAs · 5-question test set"),
        ("0.88", "answer relevancy: answers address the question asked", "RAGAs · same test set"),
        ("&lt; 0.70", "faithfulness score that fails the CI pipeline", "checked on every push to main"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">A basic RAG chatbot retrieves once and answers whatever comes back.</span>',
            "If the first search misses, the model still answers, now from the wrong context, and nothing in the pipeline notices. Questions that hinge on exact terms get missed by vector-only search. And answer quality can slide from one commit to the next without anyone measuring it.",
            "This project makes retrieval a decision the agent checks, and makes answer quality a number the build depends on.",
        )),
        ("What I built", "\n".join([
            flow("The agent loop", [
                ("", "route_query", "Documents or model knowledge?"),
                ("", "retrieve", "FAISS + BM25, fused with RRF"),
                ("", "rerank", "Top 20 → top 5, cross-encoder"),
                ("gate", "grade_documents", "LLM judges relevance"),
                ("good", "generate", "Answer with [source, page]"),
            ]),
            p("If the grade is poor, the agent rewrites the query and retrieves again, up to two times. After that it falls back to live web search (Tavily) before answering."),
            flow("Quality gate", [
                ("", "push to main", "GitHub Actions"),
                ("", "sample document", "Ingest and index"),
                ("gate", "RAGAs", "Faithfulness, relevancy, precision, recall"),
                ("good", "gate", "Fail if faithfulness &lt; 0.70"),
            ]),
            legend("gate", "good"),
            "<h3>Parts</h3>",
            points([
                "<strong>Hybrid retrieval.</strong> Dense FAISS search over BAAI/bge-m3 embeddings plus sparse BM25 keyword search, combined with Reciprocal Rank Fusion.",
                "<strong>Two-stage ranking.</strong> 20 candidates reranked to 5 by the ms-marco-MiniLM cross-encoder.",
                "<strong>Corrective RAG.</strong> An LLM grades each chunk's relevance; poor results trigger a query rewrite, then the web fallback.",
                "<strong>Serving.</strong> FastAPI with <code>/query</code>, <code>/ingest</code>, <code>/health</code> and <code>/metrics</code>. Each answer returns its sources, how many rewrites it took, whether it used the web, and its latency. A Streamlit chat UI keeps the conversation history.",
                "<strong>Local by default.</strong> Inference runs on Ollama (llama3.2), and docker-compose starts the API and the UI together.",
            ]),
        ])),
        ("Results", "\n".join([
            p("RAGAs scores on the repository's test set:"),
            table(["Metric", "#Score", "What it measures"], [
                ("Faithfulness", ("0.91", "zero"), "Answer grounded in the retrieved context"),
                ("Answer relevancy", ("0.88", "zero"), "Answer addresses the question asked"),
                ("Context precision", "0.85", "Retrieved chunks are useful"),
                ("Context recall", "0.83", "All necessary facts were retrieved"),
            ], cls="data"),
            p("The CI workflow pulls a small Ollama model (<code>llama3.2:1b</code>), ingests a sample document, runs the full RAGAs suite, uploads the scores as a build artifact, and fails if faithfulness drops below 0.70."),
            caveat("Read this honestly", "The scores come from a 5-question test set. They show that the pipeline and the gate work; they are too few to compare this system against others."),
        ])),
        ("Limits", points([
            "Evaluated on 5 questions only.",
            "Ingests PDFs only; DOCX, CSV and web pages are on the roadmap.",
            "No streaming responses yet.",
            "Runs locally or in Docker; cloud deployment is on the roadmap.",
        ], limits=True)),
    ],
))

# 10 ── DungeonRL ──────────────────────────────────────────────────────────
CASES.append(dict(
    slug="dungeon-rl",
    short="DungeonRL",
    title="DungeonRL: a dungeon that learns how you fight",
    desc="Case study: a roguelike whose difficulty director is a LinUCB contextual bandit, pretrained on bot players and still learning from each player. It beats fixed difficulty rules in held-out bot runs.",
    eyebrow="Case study · Reinforcement learning in games",
    h1='A dungeon that <span class="accent">learns how you fight</span>',
    lede="A roguelike with a learning director, the Architect. After every floor it looks at how much that floor hurt you and how you deal your damage, then decides what to send next. It was trained on bot players first and keeps learning from you, and at the end of a run it shows you what it learned.",
    stack=["Python", "pygame-ce", "NumPy", "LinUCB", "pytest", "GitHub Actions"],
    links=[],
    shot=("dungeon-rl.webp", 960, 540, "Run-over screen with the score on the left and the Architect's dossier on the right: damage from bolts 55%, archers hurt you most, its favourite answer was archers and shamans on 7 of 7 floors, peak threat x2.00", "game over · the Architect's dossier",
          "The end of a run. The dossier on the right is computed from that run's records, not canned text."),
    numbers=[
        ("0.382", "flow reward for the trained Architect, against 0.338 for always pushing harder and 0.135 for never changing anything", "120 held-out bot runs per director"),
        ("39%", "floors in the flow zone, against 33% for always pushing harder and 6% for no change", "floors 2–9 · about 750 floors per director"),
        ("12", "options it chooses between before each floor: 4 enemy mixes × 3 intensity steps", "one small linear model per option"),
    ],
    chapters=[
        ("The problem", p(
            '<span class="big-quote">A fixed difficulty curve is too easy for some players and too hard for others.</span>',
            "A floor that a strong player walks through is as dull as a floor that flattens a weak one. The game needs to judge, floor by floor, how hard to push this particular player, and in what way.",
            "Here that judgement is a learning problem. The Architect is scored by a <strong>flow reward</strong> that peaks when a floor costs about 45% of your maximum health and no lives. A walkover scores as badly as a floor that flattens you.",
        )),
        ("What I built", "\n".join([
            flow("One floor", [
                ("", "1", "Read the last floor and how you fight"),
                ("", "2", "LinUCB picks 1 of 12 options"),
                ("gate", "3", "Rules cap the intensity"),
                ("", "4", "The floor plays out"),
                ("good", "5", "Flow reward updates that option"),
            ]),
            legend("gate", "good"),
            "<h3>Parts</h3>",
            points([
                "<strong>The Architect.</strong> A contextual bandit (LinUCB): a small linear model per option that predicts the coming floor's flow reward from damage taken, time, lives lost, current health, the share of damage dealt with bolts, how often you dodge, and the current intensity. Each option is an enemy mix (balanced, archers and shamans, flankers and grunts, or brutes and bombers) plus a step: ease off, hold or push hard.",
                "<strong>Learning from bots, then from you.</strong> A training script runs 600 games by scripted players of different skill and style through the real game, headlessly, and saves the result as the shipped prior. In play, it updates after every floor and saves per player. The prior is weighted down to the equivalent of 30 floors per option, so your own play overrules it within a few runs.",
                "<strong>Rules it does not learn.</strong> A per-floor intensity cap keeps the opening gentle, depth scaling is fixed, and a mercy rule eases off if you are nearly dead on a floor that has already cost you most of a health bar. Floors you chose to make harder are not used for learning, since that difficulty was your decision.",
                "<strong>It explains itself.</strong> A line beside its eye when it changes tack (&ldquo;You favour the blade. It sends brutes and bombers.&rdquo;) and a dossier at the end of the run, both computed from that run's records.",
                "<strong>A simulation built for training.</strong> The game core is headless and deterministic: one call advances one 60 Hz step and returns events, and all gameplay randomness comes from one seeded source. A seed and a sequence of inputs replay exactly, so bots can play the real game headlessly for training and evaluation. A pytest suite covers replay, dungeon connectivity over many seeds, every item and boon, and the bandit's learning and persistence; CI runs it on every push.",
            ]),
            "<h3>The Mirror</h3>",
            p("Ten times a second, whenever an enemy is near, the game records how far you keep from it, whether you charge, back off or circle, and when you swing, shoot, dodge or use your ability. The recording is stored relative to the enemy and kept between runs. On floor 10 a guardian fights by playing it back at you."),
            inline_shot("dungeon-rl-mirror.webp", 960, 540, "Floor 10: the Mirror guardian's health bar across the top, the player just after losing a life with 2 attempts remaining, and the threat meter at x1.97", "floor 10 · the Mirror",
                         "The Mirror guardian on floor 10. The threat meter, top right, shows how hard the Architect is pushing."),
        ])),
        ("Results", "\n".join([
            p("Held-out evaluation from the repository: 120 bot runs per director, the same bots and seeds for each, floors 2–9. Flow reward runs from 1.0 (every floor in the flow zone) down; ± is one standard error."),
            table(["Director", "#Flow reward", "#Floors in flow zone", "#Walkover floors", "#Lives lost per run"], [
                ("Trained Architect", ("0.382 ± 0.013", "zero"), ("39%", "zero"), "25%", "0.54"),
                ("Always push harder", "0.338 ± 0.012", "33%", "36%", "0.43"),
                ("Random option each floor", "0.215 ± 0.009", "16%", "62%", "0.38"),
                ("Never change anything", "0.135 ± 0.007", "6%", "75%", "0.30"),
            ], cls="data"),
            p("The trained model is well ahead of doing nothing or choosing at random. Against the simplest sensible rule, always pushing harder, it leads by 0.044 flow reward, 2.4 standard errors of the difference. In training it came to favour archers and shamans, and brutes and bombers."),
            caveat("Read this honestly", "The players are bots, not people: they navigate perfectly, and their skill is a dodge probability and an attention-lapse rate. The result shows that the learning loop works and beats fixed rules on this population. How well the prior suits human players is unknown until people play it, which is why it keeps learning per player."),
        ])),
        ("Limits", points([
            "No human playtesting yet. Balance and the prior are tuned against bots, and the Mirror has only been exercised with synthetic recordings and bots.",
            "Even for the trained Architect, 25% of floors were walkovers for the bots.",
            "Web and Android builds are wired up but not yet run or built.",
            "The optional daily leaderboard cannot tell whether a score was really earned.",
        ], limits=True)),
    ],
))

# Page order (also the pager order).
ORDER = ["aravex", "agentshield", "ai-security-gateway", "boundary-discovery", "ai-grc-toolkit",
         "banking-agent", "fairclaim", "independenceos", "rampart", "fullstack-crm", "llmops", "enterprise-rag",
         "dungeon-rl"]
CASES.sort(key=lambda c: ORDER.index(c["slug"]))
assert [c["slug"] for c in CASES] == ORDER


# ── page template ────────────────────────────────────────────────────────
def link_btn(label, url, primary, icon):
    ic = GH if icon == "gh" else OUTLINK
    cls = "btn primary" if primary else "btn"
    return f'<a class="{cls}" href="{url}" target="_blank" rel="noopener">{ic}{label}</a>'


def render(i, c):
    n = len(CASES)
    prev_c, next_c = CASES[(i - 1) % n], CASES[(i + 1) % n]
    url = f"{SITE}case-studies/{c['slug']}.html"
    repo, *_ = REPO_FACTS[c["slug"]]
    private = c["slug"] in PRIVATE
    repo_url = None if private else f"https://github.com/ara-5/{repo}"
    source = ('Private repository · <a class="inline" href="../index.html#contact">code walkthrough on request</a>' if private
              else f'<a href="{repo_url}" target="_blank" rel="noopener">github.com/ara-5/{repo}</a>')
    actions = "".join(link_btn(*l) for l in c["links"])
    actions_html = f'<div class="actions">{actions}</div>' if actions else ""
    if c.get("shot"):
        img, w, h, alt, bar_label, cap = c["shot"]
        img_url = f"{SITE}images/cases/{img}"
        figure = f"""<figure class="reveal">
      <div class="shot">
        <div class="shot-bar" aria-hidden="true"><i></i><i></i><i></i><span>{bar_label}</span></div>
        <img src="../images/cases/{img}" alt="{alt}" width="{w}" height="{h}" decoding="async" fetchpriority="high">
      </div>
      <figcaption class="shot-cap">{cap}</figcaption>
    </figure>"""
    else:
        img_url, figure = f"{SITE}og-image.png?v=3", ""
    ld = {
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": c["title"],
        "description": c["desc"],
        "url": url,
        "image": img_url,
        "inLanguage": "en",
        "datePublished": PUBLISHED,
        "author": {"@type": "Person", "name": "Athira Anil Kumar", "url": SITE,
                   "sameAs": ["https://www.linkedin.com/in/athira-a-k", "https://github.com/ara-5"]},
        "about": {"@type": "SoftwareSourceCode", "name": c["short"],
                  **({"codeRepository": repo_url} if repo_url else {}),
                  "author": {"@type": "Person", "name": "Athira Anil Kumar"}},
        "isPartOf": {"@type": "WebSite", "name": "Athira Anil Kumar · Portfolio", "url": SITE},
    }
    ld_json = json.dumps(ld, ensure_ascii=False, indent=1).replace("</", "<\\/")
    nums = []
    for item in c["numbers"]:
        big, label, small = item[:3]
        cls = ' class="sm"' if len(item) > 3 else ""
        nums.append(f'<div class="num reveal"><b{cls}>{big}</b><p>{label}</p><small>{small}</small></div>')
    chapters = []
    for k, (label, body) in enumerate(c["chapters"], 1):
        cid = label.lower().replace(" ", "-")
        chapters.append(
            f'<section class="chapter" id="{cid}" aria-labelledby="h-{cid}">'
            f'<div class="chapter-label"><span class="idx">{k:02d}</span><h2 id="h-{cid}">{label}</h2></div>'
            f'<div class="chapter-body reveal">\n{body}\n</div></section>'
        )
    title = f"{c['title']} · Athira Anil Kumar"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{c['desc']}">
<meta name="author" content="Athira Anil Kumar">
<meta property="og:title" content="{c['title']}">
<meta property="og:description" content="{c['desc']}">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img_url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{c['title']}">
<meta name="twitter:description" content="{c['desc']}">
<meta name="twitter:image" content="{img_url}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/svg+xml" href="{FAVICON}">
<link rel="preload" href="../fonts/space-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="../fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="case.css">
<script type="application/ld+json">
{ld_json}
</script>
<script>document.documentElement.classList.add('js')</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <div class="wrap">
    <a class="back" href="../index.html#projects"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>Athira Anil Kumar</a>
    <span class="crumb">Case study <b>{i + 1:02d}</b> / {n:02d}</span>
  </div>
  <div class="progress" aria-hidden="true"></div>
</header>

<main id="main">
  <div class="wrap">
    <section class="hero">
      <p class="eyebrow">{c['eyebrow']}</p>
      <h1>{c['h1']}</h1>
      <p class="lede">{c['lede']}</p>
      <div class="meta">
        {actions_html}
        <div class="stack" aria-label="Built with">{''.join(f'<span>{s}</span>' for s in c['stack'])}</div>
      </div>
      <dl class="facts">
        <div><dt>Role</dt><dd>Solo project · sole contributor</dd></div>
        <div><dt>Timeline</dt><dd>{timeline(c['slug'])}</dd></div>
        <div><dt>Source</dt><dd>{source}</dd></div>
      </dl>
    </section>

    {figure}

    <section class="numbers" aria-label="Key numbers">
      {''.join(nums)}
    </section>
    {video(*c['video']) if c.get('video') else ''}

    {''.join(chapters)}

    <nav class="pager" aria-label="More case studies">
      <a href="{prev_c['slug']}.html"><small>← Previous</small><strong>{prev_c['short']}</strong></a>
      <a class="next" href="{next_c['slug']}.html"><small>Next →</small><strong>{next_c['short']}</strong></a>
    </nav>

    <section class="cta reveal">
      <h2>Building something like this?</h2>
      <p>I work on agentic AI, LLM security and AI governance. Happy to talk through the design.</p>
      <div class="actions">
        <a class="btn primary" href="../index.html#contact">Get in touch</a>
        <a class="btn" href="../index.html#projects">All projects</a>
      </div>
    </section>
  </div>
</main>

<footer>
  <div class="wrap">
    <span>© 2026 Athira Anil Kumar</span>
    <span>Figures come from the project's own README and docs; role and dates from its GitHub history.</span>
  </div>
</footer>
<script src="case.js" defer></script>
</body>
</html>
"""


OUT.mkdir(parents=True, exist_ok=True)
for i, c in enumerate(CASES):
    path = OUT / f"{c['slug']}.html"
    path.write_text(render(i, c), encoding="utf-8", newline="\n")
    print("wrote", path.name)

urls = [(SITE, "1.0")] + [(f"{SITE}case-studies/{c['slug']}.html", "0.8") for c in CASES]
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
sitemap += [f"  <url><loc>{u}</loc><lastmod>{PUBLISHED}</lastmod><priority>{pr}</priority></url>" for u, pr in urls]
sitemap.append("</urlset>")
(ROOT / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8", newline="\n")
print("wrote sitemap.xml with", len(urls), "URLs")
