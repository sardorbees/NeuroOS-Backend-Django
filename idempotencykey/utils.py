# api/utils.py
import json
import hashlib

def canonical_json(data):
    """Стабильная сериализация JSON: сортировка ключей, без пробелов"""
    return json.dumps(data or {}, sort_keys=True, separators=(',', ':'))

def calculate_request_hash(method, path, body):
    normalized_body = canonical_json(body)
    to_hash = f"{method.upper()}{path}{normalized_body}".encode('utf-8')
    return hashlib.sha256(to_hash).hexdigest()
