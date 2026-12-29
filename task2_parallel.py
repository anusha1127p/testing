import asyncio, random, time

# --- Async Tools (prathi tool ki 1 sec delay) ---
async def get_order(order_id):
    await asyncio.sleep(1)
    return {"order_id": order_id, "customer_id": 5, "amount": 4999, "status": "Delivered"}

async def get_customer(customer_id):
    await asyncio.sleep(1)
    return {"customer_id": customer_id, "name": "Anusha", "email": "anusha***@gmail.com"}

async def check_policy(order_id):
    await asyncio.sleep(1)
    return {"eligible": True, "reason": "Within 30 days"}

# --- Retry logic: max 2 retries ---
async def call_with_retry(name, coro_func, *args, max_retries=2):
    for attempt in range(max_retries + 1):
        try:
            # 50% chance fail cheyadaniki - test kosam
            if random.random() < 0.5 and attempt == 0:
                raise TimeoutError("timeout")
            result = await coro_func(*args)
            if attempt > 0:
                print(f"Tool failed: timeout -> retry {attempt} succeeded")
            return result
        except Exception as e:
            if attempt < max_retries:
                print(f"Tool failed: {e} -> retry {attempt+1}...")
                continue
            else:
                # Error ni observation ga return chey, crash avvakudadu
                print(f"Tool failed: {e} -> giving up after {max_retries} retries")
                return {"error": str(e)}

# --- Sequential ---
async def sequential():
    start = time.time()
    o = await get_order(1042)
    c = await get_customer(5)
    p = await check_policy(1042)
    return time.time() - start, (o, c, p)

# --- Parallel with asyncio.gather ---
async def parallel():
    start = time.time()
    results = await asyncio.gather(
        call_with_retry("get_order", get_order, 1042),
        call_with_retry("get_customer", get_customer, 5),
        call_with_retry("check_policy", check_policy, 1042),
    )
    return time.time() - start, results

async def main():
    for run in range(1, 4):
        print(f"\n--- Run {run} ---")
        seq_time, _ = await sequential()
        par_time, results = await parallel()
        print(f"Sequential {seq_time:.1f} s | Parallel {par_time:.1f} s")
        print(f"Results: {results}")
        print("Agent did not crash ✅")

if __name__ == "__main__":
    asyncio.run(main())