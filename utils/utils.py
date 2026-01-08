from os import getenv
from random import randint
from dotenv import load_dotenv
load_dotenv()
import httpx



def send_telegram_message(chat_id: int, text: str):
    url = f"https://api.telegram.org/bot{getenv('TELEGRAM_BOT_TOKEN')}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}

    with httpx.Client() as client:
        response = client.post(url, json=payload)
    return response.json()


def generate_code() -> int:
    return randint(100000, 999999)


def verification_send_telegram(chat_id: int, code: int):
    text = f"🔑 Your verification code is: {code}"
    return send_telegram_message(chat_id, text)
