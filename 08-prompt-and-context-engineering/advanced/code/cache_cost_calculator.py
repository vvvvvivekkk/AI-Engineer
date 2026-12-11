"""
cache_cost_calculator.py - estimate how much prompt caching saves for YOUR prompt layout.

Run:  python code/cache_cost_calculator.py --static 3000 --dynamic 200 --requests 500
Prices are relative (1.0 = normal input token). Multipliers follow Anthropic's published
5-minute cache rules (write 1.25x, read 0.1x). Check the docs for current numbers.
"""
import argparse  # reads options from the command line


def estimate(static_tokens: int, dynamic_tokens: int, requests: int,
             write_mult: float = 1.25, read_mult: float = 0.10, min_cache: int = 1024) -> dict:
    """Return the relative cost with and without caching for a static-first prompt."""
    no_cache = requests * (static_tokens + dynamic_tokens)          # every token at full price every time
    if static_tokens < min_cache:                                   # too short: the provider will not cache it
        return {"no_cache": no_cache, "with_cache": no_cache, "saving": 0.0}
    first = static_tokens * write_mult + dynamic_tokens             # first call writes the cache
    later = (requests - 1) * (static_tokens * read_mult + dynamic_tokens)  # later calls read it
    with_cache = first + later
    return {"no_cache": no_cache, "with_cache": with_cache, "saving": 1 - with_cache / no_cache}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--static", type=int, default=3000, help="tokens that never change (tools, system, examples)")
    ap.add_argument("--dynamic", type=int, default=200, help="tokens that change every call")
    ap.add_argument("--requests", type=int, default=500, help="calls within the cache lifetime")
    a = ap.parse_args()
    r = estimate(a.static, a.dynamic, a.requests)
    print(f"No cache:   {r['no_cache']:,.0f}")
    print(f"With cache: {r['with_cache']:,.0f}")
    print(f"Saving:     {r['saving']:.0%}")
