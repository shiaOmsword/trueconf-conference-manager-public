from typing import Any

def normalize_groups(raw: Any) -> set[str] | None:
    """
    None  -> None   (значит не трогаем группы в edit)
    ""    -> set()
    str   -> set(split by comma)
    list  -> set(stripped items)
    other -> set()
    """
    if raw is None:
        return None

    if isinstance(raw, str):
        return {g.strip() for g in raw.split(",") if g.strip()}

    if isinstance(raw, list):
        return {str(g).strip() for g in raw if str(g).strip()}

    return set()

def clear_optional_str_field(data:dict, field: str) -> None:
    if field not in data:
        return
    
    value = data[field]
    if isinstance(value, str):
        value = value.strip()
        if not value:
            data.pop(field, None)
        else:
            data[field] = value

def send_or_remove_key(data:dict, key:str, current_value: Any) -> None:
    value = data.get(key).strip()
    
    if not value or value == current_value:
        data.pop(key, None)
    else:
        data[key] = value

def clean_optional_str_list_field(data: dict, field: str) -> None:
    if field not in data:
        return

    raw = data[field]
    if not isinstance(raw, list):
        data[field] = []
        return

    data[field] = [
        item.strip()
        for item in raw
        if isinstance(item, str) and item.strip()
    ]
