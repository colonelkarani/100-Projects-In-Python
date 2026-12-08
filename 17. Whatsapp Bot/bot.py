from pymongo import MongoClient
import pywhatkit as kit
from datetime import datetime
import time
import os

IDS_FILENAME = "processed_feedback_ids.txt"

def load_processed_ids(filename):
    if not os.path.exists(filename):
        return set()
    with open(filename, "r") as f:
        return set(line.strip() for line in f)

def save_processed_id(filename, feedback_id):
    with open(filename, "a") as f:
        f.write(feedback_id + "\n")

client = MongoClient("mongodb://localhost:27017/")
db = client["JAMHURI"]
collection = db["feedbacks"]

print("Polling for new feedback entries every 10 seconds...")

processed_ids = load_processed_ids(IDS_FILENAME)

while True:
    feedbacks = collection.find()
    for fb in feedbacks:
        fb_id = str(fb["_id"])
        if fb_id not in processed_ids:
            feedback_text = fb.get("feedback", "No feedback provided")
            whatsapp_message = f"New feedback received: {feedback_text}"

            now = datetime.now()
            hour = now.hour
            minute = now.minute + 1

            print(f"Sending WhatsApp message: {whatsapp_message}")

            try:
                kit.sendwhatmsg_instantly("+254741480595", whatsapp_message)
                print("WhatsApp message scheduled successfully.")
            except Exception as e:
                print("Error sending WhatsApp message:", e)

            processed_ids.add(fb_id)
            save_processed_id(IDS_FILENAME, fb_id)
            time.sleep(60)
    time.sleep(10)
