import requests
import time
from datetime import datetime
from telegram import Bot
import os

TELEGRAM_BOT_TOKEN = "1839297599:AAHxzOWP567CEDpSOZE0fh1pb7qBAtpIMKU"

#TELEGRAM_CHAT_ID = "YOUR_CHAT_ID_HERE" 

# API endpoint for CoWIN public calendar by district
COWIN_API_URL = "https://cdn-api.co-vin.in/api/v2/appointment/sessions/public/calendarByDistrict"

# Headers to mimic a browser request
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36'
}

def get_vaccine_slots(district_id):
    """Fetches vaccine slot data for a given district."""
    today = datetime.now()
    date_str = today.strftime("%d-%m-%Y")
    
    params = {
        'district_id': district_id,
        'date': date_str
    }
    
    try:
        response = requests.get(COWIN_API_URL, params=params, headers=HEADERS)
        response.raise_for_status() 
        return response.json()['centers']
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from CoWIN API: {e}")
        return []

def send_telegram_alert(message):
    """Sends a message to the specified Telegram chat."""
    try:
        bot = Bot(token=TELEGRAM_BOT_TOKEN)
        bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)
        print("Telegram alert sent successfully.")
    except Exception as e:
        print(f"Error sending Telegram message: {e}")

def check_and_alert(district_id):
    """Checks for available slots and sends an alert if found."""
    centers = get_vaccine_slots(district_id)
    
    available_slots = []
    
    for center in centers:
        for session in center['sessions']:
            if session['min_age_limit'] >= 18 and session['available_capacity'] > 0:
                available_slots.append({
                    "name": center['name'],
                    "address": center['address'],
                    "pincode": center['pincode'],
                    "date": session['date'],
                    "vaccine": session['vaccine'],
                    "available_capacity": session['available_capacity']
                })
    
    if available_slots:
        message = "✅ **VACCINE SLOTS AVAILABLE!** ✅\n\n"
        for slot in available_slots:
            message += (
                f"🏥 **Center:** {slot['name']}\n"
                f"📍 **Address:** {slot['address']} (Pincode: {slot['pincode']})\n"
                f"🗓️ **Date:** {slot['date']}\n"
                f"💉 **Vaccine:** {slot['vaccine']}\n"
                f"🔢 **Capacity:** {slot['available_capacity']}\n"
                "----------------------------------------\n"
            )
        send_telegram_alert(message)
    else:
        print("No slots available for 18+ at this time.")

if __name__ == "__main__":
    DISTRICT_ID = input("Please enter your district ID: ")
    print(f"Starting vaccine slot tracker for district ID: {DISTRICT_ID}...")
    
    while True:
        check_and_alert(DISTRICT_ID)
        # Wait for 60 seconds before checking again to avoid API rate limits
        time.sleep(60)