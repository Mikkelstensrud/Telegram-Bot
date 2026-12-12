from datetime import datetime
import os
import time
import requests
from dotenv import load_dotenv
import aksjer
import weather
import database
import reminders

load_dotenv()

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

url_message = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
url_fil = f"https://api.telegram.org/bot{TOKEN}/sendDocument"
API = f"https://api.telegram.org/bot{TOKEN}"

database.create_database()

offset = None


def hent_melding():
    global offset

    svar = requests.get(
        f"{API}/getUpdates",
        params={"offset": offset, "timeout": 30},
        timeout=40,
    ).json()

    for update in svar["result"]:
        offset = update["update_id"] + 1
        melding = update.get("message")
        if melding and str(melding["chat"]["id"]) == str(CHAT_ID):
            return melding.get("text", "")
    return None

#Stocks
def stockreport():
    nåtid = datetime.now().strftime("%H:%M:%S")
    pdf = aksjer.kjor_aksjerscan(None, None)
    if pdf is None:
        requests.post(url_message, data={"chat_id": CHAT_ID, "text": "Fikk ingen kurser fra Yahoo Finance."})
    else:
        with open(pdf, "rb") as fil:
            requests.post(
                url_fil,
                data={"chat_id": CHAT_ID, "caption": f"📈 Aksjerapport {nåtid}"},
                files={"document": fil},
                timeout=30,
            )

# Weather for the next day
def weatherreport():
    data = {
        "chat_id": CHAT_ID,
        "text": weather.main()
    }
    requests.post(url_message, data=data)

# Weekly stock report
def weekly_report():
    kurser = aksjer.hent_kurser() #get current values
    siste_ukers_kurs = {}
    for stock in kurser:
        sist_uke = database.get_stocks(stock)
        siste_ukers_kurs[stock] = sist_uke
        
    pdf = aksjer.kjor_aksjerscan(siste_ukers_kurs,kurser)
    if pdf is None:
        requests.post(url_message, data={"chat_id": CHAT_ID, "text": "Fikk ingen kurser fra Yahoo Finance."})
    else:
        with open(pdf, "rb") as fil:
            requests.post(
                url_fil,
                data={"chat_id": CHAT_ID, "caption": f"📈 Aksjerapport siste uken"},
                files={"document": fil},
                timeout=30,
            )

    for stock, price in kurser.items(): #saves new values
        database.save_values(stock, price)

def reminder():
    requests.post(url_message, data={"chat_id": CHAT_ID, "text": "Hva skal jeg minne deg om?"})
    requests.post(url_message, data={"chat_id": CHAT_ID, "text": "Day/Hour/Minute: Text"})
    reminders.next_text = True

# Hopp over gamle meldinger én gang ved oppstart
try:
    gamle = requests.get(f"{API}/getUpdates", params={"offset": -1}, timeout=10).json()
    if gamle["result"]:
        offset = gamle["result"][-1]["update_id"] + 1
except requests.RequestException:
    pass

print("Boten kjører... (Ctrl+C for å avslutte)")

flag = True #makes sure that the report only get sent once

while True:
    try:
        day = datetime.now().weekday()
        if day == 0 and flag: #if monday, send weekly report
            weekly_report()
            flag = False
        elif day != 0:
            flag = True

        if reminders.reminder_active:
            if datetime.now() >= reminders.time_reminder:
                requests.post(url_message, data={"chat_id": CHAT_ID, "text": f"REMINDER: {reminders.current_reminder_text}"})
                reminders.after_reminder()

        tekst = hent_melding()
        if tekst is None:
            continue
        print("Fikk:", tekst)

        if reminders.next_text:
            if reminders.reminder_create(tekst):
                requests.post(url_message, data={"chat_id": CHAT_ID, "text": "\U0001F44D"}) #Tommel opp
            else:
                requests.post(url_message, data={"chat_id": CHAT_ID, "text": "Ugyldig dato"})
            continue


        tekst = tekst.lower()
        if tekst == "/aksjer" or tekst == "/stocks":
            stockreport()
        elif tekst == "/vaer":
            weatherreport()
        elif tekst == "/påminnelse" or tekst == "/reminder":
            reminder()
        else:
            requests.post(url_message, data={"chat_id": CHAT_ID, "text": "Ukjent kommando"})

    except KeyboardInterrupt:
        print("Avslutter.")
        break
    except Exception as feil:
        print("Feil:", feil)
        time.sleep(5)