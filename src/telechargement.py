import os
import shutil
import zipfile

import requests

url = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"

reponse = requests.get(url)

with open("data/raw/bank-marketing.zip", "wb") as f:
    f.write(reponse.content)

with zipfile.ZipFile("data/raw/bank-marketing.zip") as z:
    z.extractall("data/raw")

with zipfile.ZipFile("data/raw/bank-additional.zip") as z:
    z.extractall("data/raw")

shutil.move("data/raw/bank-additional/bank-additional-full.csv", "data/raw/bank-additional-full.csv")

os.remove("data/raw/bank-marketing.zip")
os.remove("data/raw/bank-additional.zip")
os.remove("data/raw/bank.zip")
shutil.rmtree("data/raw/bank-additional")
shutil.rmtree("data/raw/__MACOSX", ignore_errors=True)

print("CSV prêt : data/raw/bank-additional-full.csv")