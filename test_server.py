#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Server ishlayotganini tekshirish uchun skript
"""

import requests
import time
import sys

def test_server():
    """Server ishlayotganini tekshirish"""
    max_attempts = 10
    for attempt in range(max_attempts):
        try:
            print(f"[INFO] Tekshirish {attempt + 1}/{max_attempts}...")
            
            response = requests.get("http://localhost:8000/healthz", timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                print("[SUCCESS] Server ishlayapti!")
                print(f"[DATA] Response: {data}")
                print("[URL] Server URL: http://localhost:8000")
                print("[WEBHOOK] Telegram webhook: http://localhost:8000/telegram/webhook")
                return True
            else:
                print(f"[WARNING] Server javob berdi, lekin status: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("[WAIT] Server hali ishga tushmagan, kutmoqda...")
        except Exception as e:
            print(f"[ERROR] Xatolik: {e}")
        
        if attempt < max_attempts - 1:
            time.sleep(2)
    
    print("[ERROR] Server ishga tushmadi yoki javob bermadi")
    print("[HELP] Yechimlar:")
    print("1. .env faylida BOT_TOKEN to'ldirilganligini tekshiring")
    print("2. Barcha kutubxonalar o'rnatilganligini tekshiring: pip install -r requirements.txt")
    print("3. Port 8000 boshqa dastur tomonidan ishlatilmayotganligini tekshiring")
    return False

if __name__ == "__main__":
    test_server()
