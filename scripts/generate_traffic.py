"""Génère du trafic varié vers l'API pour alimenter le dashboard."""
import argparse
import random
import threading
import time

import httpx

BASE = "http://localhost:8000"


def build_actions(fail_rate):
    """Liste (poids, action) : plus le poids est grand, plus l'appel est fréquent."""
    return [
        (30, lambda c: c.get("/")),
        (20, lambda c: c.get("/addition", params={"a": 5, "b": 3})),
        (10, lambda c: c.get("/subtract", params={"a": 10, "b": 4})),
        (10, lambda c: c.post("/multiply", json={"a": 4, "b": 5})),
        (10, lambda c: c.post("/divide", json={"a": 10, "b": 2})),
        (5, lambda c: c.post("/divide", json={"a": 10, "b": 0})),            # 400
        (5, lambda c: c.put("/update/1", json={"name": "x", "value": 1})),
        (5, lambda c: c.put("/update/99", json={"name": "x", "value": 1})),  # 404
        (5, lambda c: c.get("/secure", headers={"api-key": "wrong"})),       # 401
        (3, lambda c: c.get("/addition", params={"a": "abc", "b": 1})),      # 422
        (20, lambda c: c.get("/demo/unstable",
                             params={"fail_rate": fail_rate, "max_delay": 0.5})),
    ]


def worker(stop_at, fail_rate, pause):
    actions = build_actions(fail_rate)
    weights = [w for w, _ in actions]
    with httpx.Client(base_url=BASE, timeout=10) as client:
        while time.time() < stop_at:
            _, action = random.choices(actions, weights=weights)[0]
            try:
                action(client)
            except httpx.HTTPError:
                pass
            time.sleep(random.uniform(0, pause))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=int, default=120, help="secondes")
    parser.add_argument("--workers", type=int, default=3, help="clients parallèles")
    parser.add_argument("--fail-rate", type=float, default=0.1)
    parser.add_argument("--pause", type=float, default=0.2, help="pause max entre requêtes")
    args = parser.parse_args()

    stop_at = time.time() + args.duration
    threads = [threading.Thread(target=worker, args=(stop_at, args.fail_rate, args.pause))
               for _ in range(args.workers)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("Terminé.")