import requests

def get_long_lived_token():
    """
    Обмін короткострокового токена на довгостроковий
    """
    
    # URL для обміну токенів
    url = "https://graph.facebook.com/v21.0/oauth/access_token"
    
    # Параметри запиту
    params = {
        "grant_type": "fb_exchange_token",
        "client_id": "2096665204238177",  # ID твого додатку
        "client_secret": "863b41f2e0b80435cc45e6d51ad0a41d",  # Secret твого додатку
        "fb_exchange_token": "EAAdy5ZBi2J2EBQNawCBrZBLY6AfziWhVb4BSUbbQwYuQboPA3LvfQ956l1NOuG0SQj9ZBVgtWpuse7pXu6iUm08kiRuoiLyeLOKBZC075jP8nMBOCCHuQ4HJtEPak8d1eiWvkhRsshGxreameDHzUVUDFklWLrqBo4ipNe40QOYBHQraObDjcHhla0UnZBiycArZBZA5dcwT7IGrPKU56hfgFoeIGfwANWkCUEbkRyghXbIHYfSaiNSAfxZBSeCaV0PqIZB0JDaztvsd6BcVSQ4k176QDswZDZD"
    }
    
    try:
        # Виконання запиту
        response = requests.get(url, params=params)
        data = response.json()
        
        if "access_token" in data:
            print("✅ Успішно отримано новий токен!")
            print(f"Новий токен: {data['access_token']}")
            print(f"Тип токена: {data.get('token_type', 'bearer')}")
            if "expires_in" in data:
                print(f"Діє: {data['expires_in']} секунд ({data['expires_in']/86400:.1f} днів)")
            return data['access_token']
        else:
            print("❌ Помилка:", data)
            return None
            
    except Exception as e:
        print(f"❌ Виникла помилка: {e}")
        return None

# Виконати обмін токена
new_token = get_long_lived_token()