from datetime import datetime

next_text = False
reminder_active = False
current_reminder_text = ""
time_reminder = None

def reminder_create(inp):
    linje = inp.strip().split(":", 1)
    tid = linje[0].strip()
    text = linje[1].strip()

    try: #Tester om tidspunkt er gyldig
        datetime.strptime(
            f"{datetime.now().year}/{datetime.now().month}/{tid}",
            "%Y/%m/%d/%H/%M"
        )
    except ValueError:
        after_reminder()
        return False

    global next_text 
    next_text = False
    global reminder_active
    reminder_active = True
    global current_reminder_text
    current_reminder_text = text
    global time_reminder
    now = datetime.now()
    time_reminder = datetime.strptime(f"{now.year}/{now.month}/{tid}", "%Y/%m/%d/%H/%M")

    return True

def after_reminder():
    global reminder_active
    reminder_active = False
    global current_reminder_text
    current_reminder_text = ""
    global time_reminder
    time_reminder = None