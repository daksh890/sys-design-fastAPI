# controllers/data_controller.py
from datetime import datetime
# In-memory storage for demo
data_items = []

def get_data():
    """
    Return all data items.
    """
    return {"data": data_items}


def create_data(value: int):
    """
    Create a new data item and add to storage.
    """
    if value is None:
        raise ValueError("Value is required")
    
    # Create a simple data item dictionary
    new_item = {
        "id": len(data_items) + 1,
        "value": value,
        "created_at":datetime.utcnow(),
        "updated_at":datetime.utcnow()
    }
    data_items.append(new_item)
    return new_item
