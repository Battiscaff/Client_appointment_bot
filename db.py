import json
import datetime

def add_appointment(date, time, username):
    d = {"date" : date, "time" : time, "username" : username}
    data = get_appointments()
    data.append(d)
    with open("apps.json", "w", encoding="utf-8") as f:
        json.dump(data,f)

def get_appointments():
    with open("apps.json","r", encoding="utf-8") as f:
        data = json.load(f)
    return data

def clear_appointments():
    now = datetime.datetime.now()
    apps:list = get_appointments()
    for a in apps:
        t = datetime.datetime.strptime(a["date"]+";"+a["time"],"%d/%m/%Y;%H:%M")
        if t < now:
            apps.remove(a)
    with open("apps.json", "w", encoding="utf-8") as f:
        json.dump(apps,f)