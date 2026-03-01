from typing import Any, Text, Dict, List
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import requests
from langdetect import detect, DetectorFactory

# Ensure consistent language detection
DetectorFactory.seed = 0


class ActionSetLanguage(Action):
    def name(self) -> Text:
        return "action_set_language"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        # Detect language from user's last message if language slot is not set
        last_message = tracker.latest_message.get("text", "")
        language = tracker.get_slot("language")

        if not language:
            try:
                detected_lang = detect(last_message)
                if detected_lang.startswith("hi"):
                    language = "hi"
                elif detected_lang.startswith("or"):
                    language = "or"
                else:
                    language = "en"
            except:
                language = "en"

        # Responses in multiple languages
        responses = {
            "en": "Language set to English!",
            "or": "ଭାଷା ଓଡ଼ିଆରେ ସେଟ୍ ହୋଇଛି!",
            "hi": "भाषा हिंदी में सेट कर दी गई है!"
        }

        dispatcher.utter_message(text=responses.get(language, responses["en"]))

        return [SlotSet("language", language)]


class ActionN8NWebhook(Action):
    def name(self) -> Text:
        return "action_n8n_webhook"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        url = "YOUR_N8N_WEBHOOK_URL"
        payload = {
            "user_id": tracker.sender_id,
            "language": tracker.get_slot("language"),
            "last_message": tracker.latest_message.get("text"),
            "intent": tracker.latest_message.get("intent", {}).get("name")
        }

        try:
            requests.post(url, json=payload, timeout=10)
            dispatcher.utter_message(text="Data sent successfully!")
        except Exception as e:
            dispatcher.utter_message(
                text=f"Failed to send data. Error: {str(e)}")

        return []
