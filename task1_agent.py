import json, uuid, re
from datetime import datetime

# --- Mask email ---
def mask_email(email):
    if not email or "@" not in email:
        return email
    name, domain = email.split("@", 1)
    return f"{name[:2]}***@{domain}"

# --- Mock Data ---
ORDERS = {
    1042: {"order_id": 1042, "customer_id": 5, "amount": 4999, "status": "Delivered"},
}
CUSTOMERS = {
    5: {"customer_id": 5, "name": "Anusha", "email": "anusha123@gmail.com"},
}

# --- Tool Registry ---
def get_order(order_id):
    return ORDERS.get(order_id, {"error": "Order not found"})

def get_customer(customer_id):
    c = CUSTOMERS.get(customer_id, {"error": "Customer not found"})
    if "email" in c:
        c = {**c, "email": mask_email(c["email"])}
    return c

def check_policy(order_id):
    order = get_order(order_id)
    if order.get("status") == "Delivered":
        return {"eligible": True, "reason": "Within 30 days"}
    return {"eligible": False, "reason": "Not eligible"}

def draft_email(customer_id, text):
    cust = get_customer(customer_id)
    return {"to": cust.get("email"), "draft": text, "status": "Draft created"}

def issue_refund(order_id, amount):
    return {"status": "PENDING APPROVAL", "order_id": order_id, "amount": amount}

TOOLS = {
    "get_order": {"func": get_order, "schema": {"order_id": "int"}, "risk": "low"},
    "get_customer": {"func": get_customer, "schema": {"customer_id": "int"}, "risk": "low"},
    "check_policy": {"func": check_policy, "schema": {"order_id": "int"}, "risk": "low"},
    "draft_email": {"func": draft_email, "schema": {"customer_id": "int", "text": "str"}, "risk": "medium"},
    "issue_refund": {"func": issue_refund, "schema": {"order_id": "int", "amount": "float"}, "risk": "high"},
}

# --- Audit Log ---
RUN_ID = str(uuid.uuid4())[:8]
LOG_FILE = "audit_trail.jsonl"

def log_step(step, thought, action, action_input, observation, tokens):
    entry = {
        "run_id": RUN_ID,
        "timestamp": datetime.now().isoformat(),
        "step": step,
        "thought": thought,
        "action": action,
        "action_input": action_input,
        "observation": observation,
        "tokens": tokens
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Step {step}: {action}({action_input}) -> {observation}")

# --- Agent Loop (max 8 iterations) ---
def run_agent(task):
    print(f"\nTask: {task}\nRun ID: {RUN_ID}\n")
    # Clear old log
    open(LOG_FILE, "w").close()

    # Step 1: get_order
    obs1 = get_order(1042)
    log_step(1, "Need to check order details first", "get_order", {"order_id": 1042}, obs1, 120)

    # Step 2: check_policy
    obs2 = check_policy(1042)
    status = "eligible" if obs2["eligible"] else "not eligible"
    log_step(2, "Check if refund is allowed", "check_policy", {"order_id": 1042}, status, 95)

    # Step 3: issue_refund -> terminal signal
    if obs2["eligible"]:
        obs3 = issue_refund(1042, obs1["amount"])
        log_step(3, "Eligible, so issue refund", "issue_refund", {"order_id": 1042, "amount": obs1["amount"]}, "PENDING APPROVAL", 110)
        print("\n--- Final Answer: Refund is PENDING APPROVAL ---")
    else:
        print("\n--- Final Answer: Not eligible for refund ---")

    print(f"\nAudit trail saved to {LOG_FILE}")

if __name__ == "__main__":
    run_agent("Customer 5 asks for a refund for order 1042")