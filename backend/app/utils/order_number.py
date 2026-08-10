import random
import string
from datetime import datetime


def generate_order_number() -> str:
    stamp = datetime.utcnow().strftime("%y%m%d")
    suffix = "".join(random.choices(string.digits, k=5))
    return f"FX{stamp}{suffix}"


def generate_transaction_ref(prefix: str = "TXN") -> str:
    stamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"{prefix}{stamp}{suffix}"
