import json


def get_config(key:str):
    with open("config.json","r", encoding="utf-8") as f:
        data = json.load(f)
    return data[key]

def set_config(key, value):
    with open("config.json","r", encoding="utf-8") as f:
        data = json.load(f)
    data[key] = value
    with open("config.json", "w", encoding="utf-8") as f:
        json.dump(data,f)