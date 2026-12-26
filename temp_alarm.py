import subprocess
import requests
import time 
from pathlib import Path
from datetime import datetime


WEBHOOK_URL = (Path(__file__).parent / "webhook_url.txt").read_text().strip()

TEMP_LIMIT = 60
TEMP_RESET = 55
INTERVAL = 50



def get_temp():
    out = subprocess.check_output(["vcgencmd", "measure_temp"]).decode().strip()
    return float(out.split("=")[1].replace("'C", ""))

alarm_sent = False

while True:
    temp = get_temp()

    if temp >= TEMP_LIMIT and not alarm_sent:
        time_now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        data = {
            "content": f"The temp is over {TEMP_LIMIT}. Temp: {temp}, Time: {time_now}"
        }
        try:
            requests.post(WEBHOOK_URL, json=data,
                          timeout=10).raise_for_status()
            alarm_sent = True
        except requests.RequestException as e:
            print(f"Failed to send: {type(e).__name__}")

    elif temp < TEMP_RESET:
        alarm_sent = False


    time.sleep(INTERVAL)