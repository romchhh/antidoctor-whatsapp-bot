import requests
from config import ACCESS_TOKEN, PHONE_NUMBER_ID

API_VERSION = "v24.0"

def send_text_message(phone_number, message):
    url = f"https://graph.facebook.com/{API_VERSION}/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": phone_number,
        "type": "text",
        "text": {"preview_url": False, "body": message}
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        result = response.json()
        
        if response.status_code != 200:
            error_msg = result.get('error', {})
            error_code = error_msg.get('code')
            error_subcode = error_msg.get('error_subcode')
            error_message = error_msg.get('message', 'Unknown error')
            
            print(f"❌ WhatsApp API error [{error_code}]: {error_message}")
            
        return result
    except requests.exceptions.Timeout:
        print("❌ Timeout while sending message")
        return {"error": {"message": "Timeout"}}
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {str(e)}")
        return {"error": {"message": str(e)}}

def send_interactive_buttons(phone_number, body_text, buttons, header=None):
    url = f"https://graph.facebook.com/{API_VERSION}/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    
    button_list = []
    for idx, button in enumerate(buttons[:3]):
        button_list.append({
            "type": "reply",
            "reply": {
                "id": button.get("id", f"btn_{idx}"),
                "title": button.get("title", f"Button {idx+1}")[:20]
            }
        })
    
    interactive_data = {
        "type": "button",
        "body": {"text": body_text},
        "action": {"buttons": button_list}
    }
    
    if header:
        interactive_data["header"] = {"type": "text", "text": header}
    
    data = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": phone_number,
        "type": "interactive",
        "interactive": interactive_data
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        result = response.json()
        
        if response.status_code != 200:
            error_msg = result.get('error', {})
            print(f"❌ Buttons error: {error_msg.get('message', 'Unknown error')}")
            
        return result
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error while sending buttons: {str(e)}")
        return {"error": {"message": str(e)}}

def send_list_message(phone_number, body_text, button_text, sections, header=None):
    """
    Send List messages (up to 10 elements)
    sections - list of sections, each section contains rows (up to 10 rows)
    """
    url = f"https://graph.facebook.com/{API_VERSION}/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    
    interactive_data = {
        "type": "list",
        "body": {"text": body_text},
        "action": {
            "button": button_text[:20],  # Maximum 20 characters
            "sections": []
        }
    }
    
    # Limit to 10 sections and 10 rows in each
    for section in sections[:10]:
        section_data = {
            "title": section.get("title", "")[:24],  # Maximum 24 characters
            "rows": []
        }
        
        for row in section.get("rows", [])[:10]:  # Maximum 10 rows
            section_data["rows"].append({
                "id": row.get("id", "")[:200],  # Maximum 200 characters
                "title": row.get("title", "")[:24],  # Maximum 24 characters
                "description": row.get("description", "")[:72] if row.get("description") else None  # Maximum 72 characters
            })
        
        interactive_data["action"]["sections"].append(section_data)
    
    if header:
        interactive_data["header"] = {"type": "text", "text": header[:60]}  # Maximum 60 characters
    
    data = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": phone_number,
        "type": "interactive",
        "interactive": interactive_data
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        result = response.json()
        
        if response.status_code != 200:
            error_msg = result.get('error', {})
            print(f"❌ List error: {error_msg.get('message', 'Unknown error')}")
            
        return result
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error while sending list: {str(e)}")
        return {"error": {"message": str(e)}}

