from dotenv import load_dotenv
import os

load_dotenv()  


DATABASE_URL = os.getenv('DATABASE_URL')


import pywhatkit
from pymongo import MongoClient
from pymongo.errors import PyMongoError

# MongoDB setup
client = MongoClient(DATABASE_URL)
db = client["JAMHURI"]
collection = db["contacts"]

# WhatsApp setup
phone_number = "+254741480595"  
message_template = "New addition: {document}"

def send_whatsapp_message(message):
    # Uses web.whatsapp.com via pywhatkit, sends instantly if possible
    pywhatkit.sendwhatmsg_instantly(phone_number, message, wait_time=0, )
    print("message sent successfully")

#send_whatsapp_message("Hello This is a message")

try:
    # Listen for new insertions
    with collection.watch([{"$match": {"operationType": "insert"}}]) as stream:
        print("Listening for new additions...")
        for change in stream:
            new_doc = change["fullDocument"]
            msg = message_template.format(document=new_doc)
            send_whatsapp_message(msg)
except PyMongoError as e:
    print(f"MongoDB error: {e}")
except Exception as e:
    print(f"Error: {e}")
