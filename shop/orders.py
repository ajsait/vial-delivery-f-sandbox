import json


def save_order(order, path):
    """Append an order, as returned by checkout, to the file as one JSON line."""
    line = json.dumps(order) + "\n"
    with open(path, "a", encoding="utf-8") as file:
        file.write(line)
