"""Pure profit logic. All amounts are integer cents."""
from statistics import median


def net_profit(item) -> int | None:
    """Realized profit, or None while the item is unsold.

    A return refunds price, shipping charged and (assumed) platform fees.
    Shipping paid and supplies are lost. The item's cost is not counted,
    because the item is back in your hands.
    """
    s = item.sale
    if s is None:
        return None
    if item.status == "returned":
        return -(s.shipping_paid + s.supplies)
    return s.price + s.shipping_charged - s.fees - s.shipping_paid - s.supplies - item.cost


def summarize(items, key) -> list[dict]:
    groups: dict[str, list] = {}
    for item in items:
        name = key(item)
        if name is not None:
            groups.setdefault(name, []).append(item)
    rows = []
    for name, group in groups.items():
        sold = [net_profit(i) for i in group if i.status == "sold"]
        rows.append({
            "name": name,
            "items": len(group),
            "sold": len(sold),
            "profit": sum(net_profit(i) or 0 for i in group),
            "median_profit": round(median(sold)) if sold else None,
            "sell_through": len(sold) / len(group),
        })
    return sorted(rows, key=lambda r: r["profit"], reverse=True)
