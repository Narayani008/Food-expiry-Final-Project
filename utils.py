# utils.py

def carbon_footprint(metadata):
    """
    Calculate approximate carbon footprint based on transport type and distance.
    Example: metadata is a list of dicts with keys: transport_type, distance_travelled
    """
    footprint = 0
    for entry in metadata:
        transport = entry.get("transport_type", "").lower()
        distance = entry.get("distance_travelled", 0)
        if transport == "truck":
            footprint += 0.271 * distance   # kg CO2 per km per ton (example)
        elif transport == "train":
            footprint += 0.041 * distance
        elif transport == "air":
            footprint += 1.3 * distance
    return footprint
