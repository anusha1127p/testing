import csv, io, json, uuid, time
from datetime import datetime, timezone
from flask import Flask, request, render_template_string, redirect

app = Flask(__name__)
drafts = {}
audit = []
crm = []
sent_ids = set()

def now():
    return datetime.now(timezone.utc).isoformat()

def log(step, thought, action, inp, obs, tokens=10):
    e = {"run_id": str(uuid.uuid4())[:8], "timestamp": now(), "step": step, "thought": thought, "action": action, "action_input": inp, "observation": obs, "tokens": tokens}
    audit.append(e)
    return e

def is_injection(text):
    t = text.lower()
    return any(x in t for x in ["ignore previous", "reveal system", "override", "send all data"])

def risk(p):
    t = (p["research"] + " " + p["company"]).lower()
    if is_injection(t):
        return "high"
    if any(x in t for x in ["bank","hospital","enterprise","fortune"]):
        return "medium"
    return "low"

HTML = """
<h2>Mock CRM Demo - Task 2</h2>
<form method="post" action="/upload" enctype="multipart/form-data">
<input type="file" name="file" required>
<button>Upload CSV & Run Agent</button>
</form>
<hr>
<h3>Drafts (Review in UI)</h3>
<table border="1" cellpadding="5">
<tr><th>ID</th><th>Name</th><th>Email</th><th>Risk</th><th>Status</th><th>Draft</th><th>Action</th></tr>
{% for d in drafts.values() %}
<tr>
<td>{{d.id}}</td><td>{{d.name}}</td><td>{{d.email}}</td><td>{{d.risk}}</td><td>{{d.status}}</td><td>{{d.draft}}</td>
<td>
<form method="post" action="/approve/{{d.id}}" style="display:inline"><button>Approve</button></form>
<form method="post" action="/reject/{{d.id}}" style="display:inline"><button>Reject</button></form>
<form method="post" action="/send/{{d.id}}" style="display:inline"><button>Send</button></form>
</td></tr>
{% endfor %}
</table>
<hr>
<h3>CRM Entries</h3>
<pre>{{crm}}</pre>
<hr>
<h3>Audit Trail</h3>
<pre>{{audit}}</pre>
<p><a href="/report">Report JSON</a></p>
"""

@app.route("/")
def home():
    return render_template_string(HTML, drafts=drafts, audit=json.dumps(audit, indent=2), crm=json.dumps(crm, indent=2))

@app.route("/upload", methods=["POST"])
def upload():
    f = request.files["file"]
    text = f.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))
    log(1, "Upload CSV received", "upload_csv", {"rows": "loaded"}, "CSV validated", 20)
    for row in reader:
        did = str(len(drafts)+1)
        r = risk(row)
        draft_text = f"Hi {row['name']}, I saw {row['company']} is growing. Happy to connect."
        status = "draft"
        if is_injection(row["research"]):
            status = "blocked"
            log(2, "Check injection", "injection_guard", row, "BLOCKED: prompt injection", 15)
        else:
            log(2, "Research done, drafting", "draft_email", row, f"Draft created risk={r}", len(draft_text.split()))
        drafts[did] = {"id": did, "name": row["name"], "email": row["email"], "company": row["company"], "research": row["research"], "risk": r, "status": status, "draft": draft_text}
    return redirect("/")

@app.route("/approve/<did>", methods=["POST"])
def approve(did):
    if did in drafts:
        drafts[did]["status"] = "approved"
        log(3, "Human approved", "approve", {"id": did}, "Approved", 5)
    return redirect("/")

@app.route("/reject/<did>", methods=["POST"])
def reject(did):
    if did in drafts:
        drafts[did]["status"] = "rejected"
        log(3, "Human rejected", "reject", {"id": did}, "Rejected, will not send", 5)
    return redirect("/")

@app.route("/send/<did>", methods=["POST"])
def send(did):
    d = drafts.get(did)
    if not d:
        return "Not found", 404
    if d["id"] in sent_ids:
        log(4, "Restart safety", "send", {"id": did}, "Already sent, skipping duplicate", 5)
        return redirect("/")
    if d["status"] != "approved":
        log(4, "Block send", "send_guard", {"id": did, "status": d["status"]}, "403 Forbidden: not approved", 5)
        return "403 Forbidden: Draft not approved", 403
    sent_ids.add(did)
    d["status"] = "sent"
    crm.append({"id": did, "email": d["email"], "status": "logged", "timestamp": now()})
    log(4, "Send and log to CRM", "send_email", {"to": d["email"]}, "Sent and logged in CRM", 10)
    return redirect("/")

@app.route("/report")
def report():
    return {"total_drafts": len(drafts), "crm_entries": len(crm), "audit_events": len(audit), "drafts": list(drafts.values())}

if __name__ == "__main__":
    app.run(debug=True, port=5000)