from .helpers import generate_sku, slugify, calculate_discount_percentage

def generate_sku(prefix: str = "SKU", length: int = 8) -> str:
    import random
    import string
    chars = string.ascii_uppercase + string.digits
    random_str = ''.join(random.choices(chars, k=length))
    return f"{prefix}-{random_str}"

def slugify(text: str) -> str:
    import re
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '-', text)
    return text.strip('-')

def calculate_discount_percentage(price: float, compare_at_price: float) -> float:
    if compare_at_price and compare_at_price > price:
        return round((compare_at_price - price) / compare_at_price * 100, 2)
    return 0.0 
