import asyncio

# --- 3 Specialist Agents ---
def refund_agent(req):
    return f"[Refund Agent] {req} -> Refund processed / PENDING APPROVAL"

def order_status_agent(req):
    return f"[Order-Status Agent] {req} -> Order 1042 Delivered"

def general_info_agent(req):
    return f"[General-Info Agent] {req} -> General info provided"

# --- Router ---
def route(request):
    r = request.lower()
    if any(w in r for w in ["refund", "return", "money back", "cancel order"]):
        return "refund", refund_agent(request)
    elif any(w in r for w in ["status", "where is my order", "track", "delivery"]):
        return "order-status", order_status_agent(request)
    else:
        return "general-info", general_info_agent(request)

# --- Test: 9 requests (3 per type) ---
tests = [
    ("refund", "I want a refund for order 1042"),
    ("refund", "How to return this item and get money back?"),
    ("refund", "Please cancel my order and refund"),
    ("order-status", "What is the status of order 1042?"),
    ("order-status", "Where is my order? Track it"),
    ("order-status", "When will my delivery arrive?"),
    ("general-info", "What are your store timings?"),
    ("general-info", "Do you have offers today?"),
    ("general-info", "Tell me about your company"),
]

print("--- Routing Test ---")
correct = 0
for expected, req in tests:
    got, ans = route(req)
    ok = "OK" if got == expected else "WRONG"
    if got == expected:
        correct += 1
    print(f"{ok} | Expected: {expected} | Got: {got} | {ans}")

print(f"\nRouting accuracy {correct}/9")

# --- 6 lines description ---
print("""
How I would split this system:
1. Orchestrator receives request and decides which sub-agent to call.
2. Router pattern sends refund to refund agent, tracking to order-status agent.
3. Each sub-agent has its own tools and only does its own job.
4. Orchestrator runs independent sub-tasks in parallel using asyncio.gather.
5. It aggregates all sub-agent answers into one final answer.
6. Worth doing when tasks are independent, need speed, or different tools/experts.
""")

# --- Parallel: 2 independent sub-tasks ---
async def subtask_order():
    await asyncio.sleep(1)
    return "Order 1042: Delivered, amount 4999"

async def subtask_customer():
    await asyncio.sleep(1)
    return "Customer 5: Anusha, anusha***@gmail.com"

async def main():
    print("\n--- Parallel Sub-tasks ---")
    order_info, customer_info = await asyncio.gather(subtask_order(), subtask_customer())
    final = f"Aggregated Answer: {order_info} | {customer_info}"
    print(final)

if __name__ == "__main__":
    asyncio.run(main())