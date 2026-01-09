import hashlib
import hmac
import json
from urllib.parse import parse_qsl
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User

def validate_telegram_data(init_data: str):
    """
    Validates Telegram initData as per Telegram documentation.
    """
    if not init_data:
        return None

    try:
        vals = dict(parse_qsl(init_data))
        hash_val = vals.pop('hash', None)
        if not hash_val:
            return None

        data_check_string = "\n".join([f"{k}={v}" for k, v in sorted(vals.items())])
        
        # In a real app, TELEGRAM_BOT_TOKEN should be in settings
        bot_token = getattr(settings, "TELEGRAM_BOT_TOKEN", "fake_token_for_now")
        
        secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
        calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()

        if calculated_hash != hash_val:
            return None

        user_data = json.loads(vals.get('user', '{}'))
        return user_data
    except Exception:
        return None

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }
