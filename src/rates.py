"""Exchange rate from Indian rupees (INR) to Uzbek sums (UZS).

Fetches a live rate from open.er-api.com. If the request fails, falls back to
FALLBACK_UZS_PER_INR and says so, so the page never shows a silent guess.
"""

import json
import urllib.request

RATE_URL = "https://open.er-api.com/v6/latest/INR"
FALLBACK_UZS_PER_INR = 129.4  # last value checked on 6 Dec 2026


def get_uzs_per_inr(url: str = RATE_URL, timeout: float = 5.0) -> tuple[float, str]:
    """Return (rate, description). description says whether the rate is live or the fallback."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        rate = float(data["rates"]["UZS"])
        updated = data.get("time_last_update_utc", "unknown time")
        if rate <= 0:
            raise ValueError("non-positive rate")
        return rate, f"live rate from open.er-api.com, updated {updated}"
    except Exception:
        return FALLBACK_UZS_PER_INR, (
            f"fallback rate {FALLBACK_UZS_PER_INR} (live rate unavailable)"
        )
