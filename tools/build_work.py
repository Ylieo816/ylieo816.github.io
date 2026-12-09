"""Generate work.html (index) and work/*.html (case studies) for the portfolio site."""
import os
import sys

ROOT = sys.argv[1]
SITE = "https://ylieo816.github.io/"

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' "
           "height='64' rx='14' fill='%231f5fae'/%3E%3Ctext x='50%25' y='54%25' dominant-baseline='middle' "
           "text-anchor='middle' font-family='Georgia,serif' font-size='30' fill='white'%3ELY%3C/text%3E%3C/svg%3E")

TOGGLE = """  <button class="theme-toggle" type="button" aria-label="Toggle dark mode">
    <svg class="moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
    <svg class="sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
  </button>"""

TOGGLE_JS = """<script>
  document.querySelector('.theme-toggle').addEventListener('click', function () {
    var root = document.documentElement;
    var current = root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
    var next = current === 'dark' ? 'light' : 'dark';
    root.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch (e) {}
  });
</script>"""


def page(*, path, title, description, prefix, nav, body):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="author" content="Leo Yao">
<meta property="og:type" content="article">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{prefix}style.css">
<script>
  try {{ var t = localStorage.getItem('theme'); if (t === 'light' || t === 'dark') document.documentElement.dataset.theme = t; }} catch (e) {{}}
</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>

<header class="wrap topbar">
  <a class="mark" href="{prefix}index.html">Leo Yao</a>
  <nav aria-label="Site">
{nav}
  </nav>
{TOGGLE}
</header>
{TOGGLE_JS}

<main id="main" class="wrap">
{body}
</main>

<footer class="wrap">
  <p>© 2026 Leo Yao · <a href="mailto:leoyao816@gmail.com">leoyao816@gmail.com</a></p>
  <p class="credit">Details are generalized; no customer or confidential information is included.</p>
</footer>
</body>
</html>
"""


def arrow():
    return '<div class="arrow" aria-hidden="true"></div>'


def node(label, sub=None, key=False):
    cls = "node key" if key else "node"
    small = f"<small>{sub}</small>" if sub else ""
    return f'<div class="{cls}">{label}{small}</div>'


def stage(label, *nodes):
    inner = "".join(nodes)
    lab = f'<p class="stage-label">{label}</p>' if label else ""
    return f'<div class="stage">{lab}{inner}</div>'


def flow(*stages):
    parts = []
    for i, s in enumerate(stages):
        if i:
            parts.append(arrow())
        parts.append(s)
    return '<div class="flow">' + "".join(parts) + "</div>"


def alt(label, *stages):
    return f'<div class="flow-alt"><p class="stage-label">{label}</p>{flow(*stages)}</div>'


def figure(label, *parts, caption):
    return (f'<figure class="diagram" role="group" aria-label="{label}">' + "".join(parts) +
            f"<figcaption>{caption}</figcaption></figure>")


# ---------------------------------------------------------------- diagrams
AUDIT_DIAGRAM = figure(
    "Audit pipeline architecture",
    flow(
        stage("Producers",
              node("Backend API", "Python · every write"),
              node("Services", "Python · Go · Kit"),
              node("Infrastructure", "K8s API · secrets · DB · storage")),
        stage("Audit SDK",
              node("One event contract", "OTLP · TLS · redaction", key=True),
              node("Fails closed", "when audit is required")),
        stage("Receivers",
              node("One per service", "own port + token")),
        stage("Gateway",
              node("Stamps identity", "dedupe · quarantine", key=True)),
        stage("Search",
              node("OpenSearch", "tiered retention")),
    ),
    alt("If the search cluster is down",
        stage("", node("Persistent queue")),
        stage("", node("Rejected index", "with reason")),
        stage("", node("Quarantine record", "never dropped"))),
    alt("Backups you can prove",
        stage("", node("Daily snapshots")),
        stage("", node("Object-locked storage")),
        stage("", node("Monthly restore check", "counts + sampled hashes", key=True))),
    caption="Every producer goes through the same SDK and its own authenticated receiver. The gateway, not the sender, "
            "decides who a record came from. Failure paths keep records instead of dropping them.",
)

LLM_DIAGRAM = figure(
    "LLM serving architecture",
    flow(
        stage("Clients",
              node("AI agents"),
              node("Internal apps")),
        stage("Gateway · CPU",
              node("LiteLLM", "keys · routing · traces", key=True)),
        stage("Models",
              '<div class="group"><p class="stage-label">GPU node · 3× RTX PRO 6000</p>'
              + node("GPU 0 · chat", "vLLM replica 1")
              + node("GPU 1 · chat", "vLLM replica 2")
              + node("GPU 2 · embeddings", "vLLM") + "</div>",
              node("External providers", "same API")),
    ),
    alt("Configuration",
        stage("", node("Vault", "launch parameters")),
        stage("", node("External Secrets")),
        stage("", node("Pod restart", "rollback = revert version"))),
    alt("Observability",
        stage("", node("DCGM + node exporter")),
        stage("", node("Prometheus")),
        stage("", node("Grafana", "GPU + vLLM dashboards", key=True))),
    caption="Two GPUs run two copies of the same quantized model (data parallel); the third serves embeddings. "
            "Every request goes through one gateway, so agents never talk to a model directly.",
)

PLATFORM_DIAGRAM = figure(
    "Self-service GPU platform",
    flow(
        stage("Customer",
              node("Console & API", "company token")),
        stage("Control plane",
              node("Controller", "GPU instance resource", key=True)),
        stage("Tenant namespace",
              node("Whole-GPU instance", "kube-scheduler"),
              node("GPU slice", "Run:ai, by memory"),
              node("Model endpoint", "vLLM template")),
        stage("Access",
              node("Gateway", "API key · rate limits", key=True),
              node("SSH · browser IDE")),
        stage("Result",
              node("OpenAI-compatible URL")),
    ),
    caption="Internal beta. Each tenant gets its own namespace with network isolation; GPU slicing and multi-GPU "
            "instances are opt-in.",
)

SUPPLY_DIAGRAM = figure(
    "Software and model supply chain",
    flow(
        stage("Artifacts",
              node("Container images"),
              node("Machine images", "Proxmox VMs + containers"),
              node("AI models", "from Hugging Face")),
        stage("Describe",
              node("CycloneDX SBOM", "deterministic", key=True),
              node("ML-BOM", "lineage · license · hashes")),
        stage("Gate",
              node("Block fixable", "Critical / High", key=True),
              node("Exceptions", "reviewed, with expiry")),
        stage("Package",
              node("Release manifest", "sha256 per file"),
              node("Pre-delivery recheck", "latest vuln DB")),
        stage("Site · offline",
              node("Verify on import"),
              node("Rescan anytime", "Dependency-Track · Trivy")),
    ),
    alt("On every pull request",
        stage("", node("gitleaks", "secrets")),
        stage("", node("Semgrep", "code")),
        stage("", node("Trivy", "dependencies")),
        stage("", node("Merge", "new high-severity findings block", key=True))),
    caption="SBOMs are produced where each artifact is built, travel inside the release with checksums, "
            "and can be verified and rescanned on site without internet access.",
)

# ---------------------------------------------------------------- articles
def facts(*items):
    lis = "".join(f"<li><strong>{a}</strong><span>{b}</span></li>" for a, b in items)
    return f'<ul class="cs-facts">{lis}</ul>'


AUDIT_BODY = f"""
    <p class="cs-kicker">Audit &amp; observability · Security</p>
    <h1 class="cs-title">Audit logs that survive outages on air-gapped sites</h1>
    {facts(("0", "records lost in the security cutover"), ("−75%", "secret-store audit noise"), ("16", "SDK releases in two weeks"))}

    <h2>The problem</h2>
    <p>Data-center operators need to answer "who changed what, when, and from what to what" — for incident reviews, for compliance audits, and to trust a platform that can move equipment records and run automation in their facility. When we looked closely, the platform had logs but no dependable audit trail: each service recorded different things in different shapes, and nothing guaranteed a record survived if the search cluster went down.</p>
    <p>The constraints were the hard part. Sites are often air-gapped, so there is no SaaS logging to lean on. Services are written in Python, Go, and an Omniverse Kit application. And site staff, not us, have to keep it running.</p>

    {AUDIT_DIAGRAM}

    <h2>What we built</h2>
    <ol class="cs-steps">
      <li><strong>One event contract.</strong> A written audit-event specification with a validator, and a rule for linking a user's intent in the backend to its effects in downstream services through shared request and job IDs.</li>
      <li><strong>An SDK instead of copy-paste.</strong> A Python and Go audit SDK with OTLP export, TLS by default, redaction of sensitive fields, and a bounded retry that never resends an accepted batch. It fails closed when audit is required, so a misconfigured service refuses writes instead of silently dropping records. Both languages run the same shared test vectors.</li>
      <li><strong>Coverage enforced by CI.</strong> Backend middleware records every write with the verified user and request ID, and emits before/after state only after the transaction commits. A test drives every write endpoint with real requests, so a new endpoint without audit fails the build.</li>
      <li><strong>A gateway that trusts nothing by default.</strong> Each producing service gets its own authenticated receiver; the gateway stamps the service identity itself, and anything audit-shaped that arrives on an unauthenticated path is quarantined with a reason.</li>
      <li><strong>Graceful degradation.</strong> If the search cluster is down, records go to a persistent queue first, then to a rejected index with the reason, and finally to a quarantine record — never to the floor. Dedupe keys keep counts honest when batches are retried.</li>
      <li><strong>Infrastructure as an audit source.</strong> Kubernetes API, secret store, host logins, database, object storage, and the automation runner all feed the same pipeline, with policies tuned to drop routine controller noise.</li>
      <li><strong>Backups you can prove.</strong> Tiered retention (application logs 14 days, audit 400 by default), snapshots to object-locked storage, and a monthly job that restores a snapshot and compares document counts and sampled hashes.</li>
    </ol>

    <h2>The decision not to ship</h2>
    <p>Leadership asked for audit records that customers could not alter. We prototyped a tamper-evident ledger — a Merkle-tree transparency log with signed checkpoints — and it worked: an export-and-verify tool passed 88 test cases. But taking it to production meant 63–93 person-days plus a shadow period, and the cutover could not be rolled back. We recommended shipping the integrity levels in stages (append-only, then hash chain, then external anchoring), documented exactly what each level can and cannot detect, and kept the prototype as the path forward. "Tamper-evident, not tamper-proof" became the line we could defend to an auditor.</p>

    <h2>Results</h2>
    <ul class="points">
      <li>Moved the search cluster to authenticated, least-privilege access with zero records lost and a 2 min 52 s ingestion pause.</li>
      <li>Cut secret-store audit noise by 75% (about 144k to 36k events a day) and removed about 42.7k routine Kubernetes API events a day.</li>
      <li>Site self-tests pass 36/36 checks across nine audit sources; the same stack ships in the on-prem installer.</li>
    </ul>

    <h2>What I'd keep</h2>
    <p>Write the contract and the failure modes before the code. Most of the hard bugs we caught — a health check that could never pass during an upgrade, a receiver setting that would have crashed every gateway pod — were found in design review, not in production.</p>
"""

LLM_BODY = f"""
    <p class="cs-kicker">AI infrastructure · GPUs</p>
    <h1 class="cs-title">Serving LLMs on a three-GPU node, and growing it into a GPU platform</h1>
    {facts(("3", "RTX PRO 6000 GPUs, one node"), ("DP=2", "chat serving, plus a dedicated embedding GPU"), ("~1 MiB", "GPU memory metrics vs. nvidia-smi"))}

    <h2>The problem</h2>
    <p>Our agents needed a private LLM: customer data could not leave the cluster, and some sites have no internet at all. The hardware was a single virtual machine with three RTX PRO 6000 GPUs passed through, joined to our Kubernetes (RKE2) cluster.</p>

    {LLM_DIAGRAM}

    <h2>Design decisions</h2>
    <ul class="points">
      <li><strong>Data parallel, not tensor parallel.</strong> The quantized 27B chat model fits on one GPU, so two GPUs run two engine replicas instead of splitting one model — more throughput, no inter-GPU traffic. The third GPU serves embeddings.</li>
      <li><strong>One gateway for every model.</strong> LiteLLM runs on CPU in front of both self-hosted vLLM and external providers, so agents use one API, one key scheme, and one set of traces.</li>
      <li><strong>Configuration outside the image.</strong> Launch parameters live in Vault and sync into the cluster; changes restart the pods, and a bad change rolls back by reverting the secret version.</li>
      <li><strong>Recreate, not rolling updates.</strong> A rolling update starts the new pod before stopping the old one, which would need a second set of GPUs the node doesn't have — so it deadlocks. Model swaps are scheduled off-peak instead.</li>
      <li><strong>Models as supply chain.</strong> Weights are pre-staged through a registration pipeline that pulls from Hugging Face, records provenance, and produces a bill of materials for each model, so air-gapped sites get the same artifacts. See <a href="supply-chain.html">the supply-chain case study</a>.</li>
    </ul>

    <h2>What broke in the field</h2>
    <ul class="points">
      <li>vLLM silently ignored <code>--config=</code> (the equals form), and crashed on quoted booleans in its config file.</li>
      <li>277 GB of stale images triggered disk-pressure evictions; we grew the disk and added cleanup.</li>
      <li>The tracing backend sat in an out-of-memory crash loop (2,946 restarts) until its memory limit was raised.</li>
      <li>A load-balancer pool with a single IP needed auto-assignment turned off, or another service would claim the address.</li>
    </ul>

    <h2>Seeing the GPUs</h2>
    <p>DCGM exporter and node exporter feed Grafana dashboards for GPU hardware and for vLLM serving across five physical GPUs. Readings were checked against <code>nvidia-smi</code> to within about 1 MiB and 0.25 W.</p>

    <h2>From one node to a platform</h2>
    <p>The same lessons shaped a self-service GPU compute platform, now in internal beta. Customers start GPU instances on demand — each in its own namespace with network isolation, on whole cards by default or on a slice of GPU memory through Run:ai. Model endpoints work the same way: pick a model template, get an OpenAI-compatible URL with its own API key, behind per-client and per-instance rate limits.</p>

    {PLATFORM_DIAGRAM}
"""

SUPPLY_BODY = f"""
    <p class="cs-kicker">Supply-chain security · Compliance</p>
    <h1 class="cs-title">A software and model supply chain for air-gapped sites</h1>
    {facts(("3", "artifact types covered: containers, machines, models"), ("1:1", "byte-identical SBOMs on every rebuild"), ("4", "live secrets found by the day-zero scan"))}

    <h2>The problem</h2>
    <p>Enterprise customers send security questionnaires before they let software into a data center, and "can you provide an SBOM for every release?" is now a standard question. Our releases are unusual: besides container images, we ship whole machine images for the site's hypervisor and the weights of the AI models the platform runs. Sites are often offline, so customers have to be able to verify and scan everything without calling home.</p>
    <p>Models raised questions most SBOM tooling ignores: where did these weights come from, which base model were they derived from, under what license, and has any file changed since we downloaded it?</p>

    {SUPPLY_DIAGRAM}

    <h2>Design decisions</h2>
    <ul class="points">
      <li><strong>One format for software and models.</strong> CycloneDX covers packages and, through ML-BOM, machine-learning models, so customers import one kind of file into one tool.</li>
      <li><strong>Generate where the artifact is built.</strong> Container SBOMs are produced from the release package's own image layout, and machine-image SBOMs inside the build machine, so each SBOM describes exactly what ships — including container images nested inside machine images.</li>
      <li><strong>Deterministic output.</strong> Serial numbers come from content digests and there are no timestamps or temporary paths, so rebuilding the same release produces byte-identical SBOMs and the diff between two releases shows only real changes.</li>
      <li><strong>Models get a lineage.</strong> A registration step pulls a model from Hugging Face and records the repository and commit, license, publisher and publisher country, the base model it was quantized from, and a SHA-256 for every weight file. Models get versioned names like <code>llm-27b@2026.10.1</code> independent of upstream naming.</li>
      <li><strong>Licenses are read, not assumed.</strong> Registering a Gemma-family model surfaced redistribution obligations — shipping the terms, a notice file, and a contract clause passing on use restrictions — which went into the delivery checklist.</li>
      <li><strong>Gates that block, with an escape hatch.</strong> Every SBOM is scanned as soon as it is generated; a Critical or High vulnerability that already has a fix blocks the build unless an exception with an expiry date passes code review.</li>
      <li><strong>Check again before delivery.</strong> A pre-delivery step verifies both release manifests, confirms every artifact has its SBOM, rescans everything with the latest vulnerability database, and stores a report with the release.</li>
    </ul>

    <h2>Shifting left: every pull request</h2>
    <p>The same thinking applies before code is merged. A reusable workflow runs gitleaks, Semgrep and Trivy on pull requests across seven product repositories. It blocked from day one rather than starting in report-only mode: secrets always fail, and code or dependency findings fail only when a pull request introduces a new high-severity issue, so teams aren't punished for old debt. A one-time scan of the full history found four live secrets to rotate, and custom rules that stop sensitive data from reaching logs caught 14 of 15 test samples with no false positives across the repositories.</p>

    <h2>What we found</h2>
    <ul class="points">
      <li>A single backend image held 1,622 components — 1,006 of them came from developer tooling that had no reason to ship. The runtime image no longer carries it.</li>
      <li>A machine image for a Kubernetes control-plane node listed 1,062 components and 21 nested container images, which a plain image scan would never have seen.</li>
      <li>A slimmer base image cut vulnerability findings from 106 to 79 with none left in the OS layer, and dependency upgrades took one service from 34 high-severity findings to zero.</li>
    </ul>

    <h2>Known limits, written down</h2>
    <p>The customer guide states what the SBOMs cannot show: binaries without version metadata are invisible to the scanners, scanners only read top-level components unless nested images are split out, and results change as vulnerability databases update — which is why sites should rescan rather than trust a report from delivery day. Saying this up front made the security questionnaire answers easier to defend.</p>
"""

STUDIES = [
    dict(slug="audit-logging", kicker="Audit & observability · Security",
         title="Audit logs that survive outages on air-gapped sites",
         summary="A Python/Go audit SDK, a gateway that trusts nothing by default, failure paths that never drop a record, and the decision not to ship a tamper-evident ledger yet.",
         chain=[("Services", False), ("Audit SDK", True), ("Gateway", True), ("OpenSearch", False), ("Verified backups", False)],
         desc="Designing audit logging that survives outages on air-gapped data-center sites.",
         body=AUDIT_BODY),
    dict(slug="llm-serving", kicker="AI infrastructure · GPUs",
         title="Serving LLMs on a three-GPU node, and growing it into a GPU platform",
         summary="vLLM and LiteLLM on three RTX PRO 6000 GPUs: why data parallel, why Recreate rollouts, what broke in the field, and how it shaped a self-service GPU platform.",
         chain=[("Agents", False), ("LiteLLM gateway", True), ("vLLM on 3 GPUs", True), ("DCGM + Grafana", False)],
         desc="Self-hosted LLM serving with vLLM and LiteLLM on RTX PRO 6000 GPUs, and a self-service GPU platform.",
         body=LLM_BODY),
    dict(slug="supply-chain", kicker="Supply-chain security · Compliance",
         title="A software and model supply chain for air-gapped sites",
         summary="Deterministic SBOMs for containers, machine images and AI models, model lineage and licenses, vulnerability gates, and pull-request security checks.",
         chain=[("Artifacts", False), ("SBOM / ML-BOM", True), ("Vulnerability gate", True), ("Release", False), ("Offline verify", False)],
         desc="SBOMs and ML-BOMs for containers, machine images and AI models delivered to air-gapped sites.",
         body=SUPPLY_BODY),
]

# ---------------------------------------------------------------- write pages
os.makedirs(os.path.join(ROOT, "work"), exist_ok=True)

for i, st in enumerate(STUDIES):
    prev_st = STUDIES[i - 1] if i > 0 else None
    next_st = STUDIES[i + 1] if i + 1 < len(STUDIES) else None
    pager = '<nav class="cs-pager" aria-label="Case studies">'
    if prev_st:
        pager += f'<a class="prev" href="{prev_st["slug"]}.html"><span>← Previous</span>{prev_st["title"]}</a>'
    if next_st:
        pager += f'<a class="next" href="{next_st["slug"]}.html"><span>Next →</span>{next_st["title"]}</a>'
    pager += "</nav>"
    body = (f'  <p class="cs-crumb"><a href="../work.html">← All case studies</a></p>\n'
            f'  <article class="cs cs-single">{st["body"]}  </article>\n  {pager}')
    nav = ('    <a href="../index.html#experience">Experience</a>\n'
           '    <a href="../work.html">Work</a>\n'
           '    <a href="../index.html">Home</a>')
    html = page(path=f"work/{st['slug']}.html", title=f"{st['title']} · Leo Yao",
                description=st["desc"], prefix="../", nav=nav, body=body)
    with open(os.path.join(ROOT, "work", st["slug"] + ".html"), "w") as f:
        f.write(html)

cards = []
for st in STUDIES:
    chain = "".join(f'<li class="key">{t}</li>' if k else f"<li>{t}</li>" for t, k in st["chain"])
    cards.append(f"""    <li class="cs-card">
      <p class="cs-kicker">{st["kicker"].replace("&", "&amp;")}</p>
      <h2><a href="work/{st["slug"]}.html">{st["title"]}</a></h2>
      <p>{st["summary"]}</p>
      <ul class="chain" aria-label="Architecture at a glance">{chain}</ul>
    </li>""")

index_body = f"""  <section class="cs-intro">
    <h1>Case Studies</h1>
    <p>Work from building an enterprise AI and data-center management platform at Agaruda. The platform runs inside customers' own data centers, often with no internet access, so most decisions start from the same constraint: everything has to work, and be fixable, on site.</p>
  </section>
  <ul class="cs-cards">
{chr(10).join(cards)}
  </ul>"""
nav = ('    <a href="index.html#experience">Experience</a>\n'
       '    <a href="index.html#publications">Research</a>\n'
       '    <a href="index.html">Home</a>')
with open(os.path.join(ROOT, "work.html"), "w") as f:
    f.write(page(path="work.html", title="Case Studies · Leo Yao",
                 description="Engineering case studies by Leo Yao: audit logging, LLM serving on GPUs, and software and model supply chains for air-gapped data centers.",
                 prefix="", nav=nav, body=index_body))
print("written:", ["work.html"] + [f"work/{s['slug']}.html" for s in STUDIES])
