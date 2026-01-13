import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional


def generate_uuid() -> str:
    """Generate a new UUID string."""
    return str(uuid.uuid4())


def now() -> datetime:
    """Get current UTC datetime."""
    return datetime.utcnow()


def filter_none(data: Dict[str, Any]) -> Dict[str, Any]:
    """Filter out None values from a dictionary."""
    return {k: v for k, v in data.items() if v is not None}


def paginate(items: List[Any], page: int = 1, size: int = 20) -> Dict[str, Any]:
    """Paginate a list of items."""
    total = len(items)
    start = (page - 1) * size
    end = start + size

    return {
        "items": items[start:end],
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size
    }
