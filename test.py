import requests
import random
import string


BASE_URL = "http://localhost:9000/api/v1"


detal_id = None


def random_string(length=8):
    """Генерирует случайную строку из букв и цифр."""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def random_phone_number():
    """Генерирует случайный номер телефона"""
    return "8" + ''.join(random.choices(string.digits, k=10))



def test_api():
    # Данные пользователя
    username = f"user_{random_string()}"
    email = f"{username}@example.com"
    phone_number = f"{random_phone_number()}"
    password = "testpass123"


    # # 1. Регистрация нового пользователя
    # register_data = {
    #     "username": username,
    #     "email": email,
    #     "phone_number" : str(phone_number),
    #     "password": password
    # }
      
    # print("1. Регистрация пользователя")
    # resp = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    # if resp.status_code == 200:
    #     print("Успешно", resp.json())
    # else:
    #     print(f"Ошибка {resp.status_code}" , resp.text)
    #     return


    # 2. Логин (Получение токена)
    print("2. Логин")

    login_data = {
        "username": "user_v955kt1w",
        "email": "user_v955kt1w@example.com",
        "password": "testpass123"
    }

    # login_data = {
    #     "username": username,
    #     "email": email,
    #     "password": password
    # }
    
    resp = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    if resp.status_code == 200:
        token = resp.json().get("access_token")
        print("   Токен получен")
    else:
        print(f"   Ошибка {resp.status_code}:", resp.text)
        return

    headers = {"Authorization": f"Bearer {token}"}

    # 3. Создание продукта (требует авторизации)
    print("\n3. Создание детали...")
    global detal_id

    

    detal_data = {
        #"id": ,
        "name": f"detal_{random_string()}",
        "manufacturer": "Описание товара",
        "article_number": f"arc{random_string()}",
        "price": 99,
        "quantity_in_stock": 1
    }
    resp = requests.post(f"{BASE_URL}/detals/create_new_detal", json=detal_data, headers=headers)
    print(resp.status_code, resp.text)
    if resp.status_code == 200:
        data = resp.json()
        detal_id=data["id"]
        if "id" in data or "article_number" in data:
            print("[OK] Деталь создана")
        
        
    else:
        print(f"   Ошибка {resp.status_code}:", resp.text)
        # return

   
    # 4. Получение списка деталей (без авторизации)
    print("\n4. Получение списка деталей...")
    resp = requests.get(f"{BASE_URL}/detals/get_all_detal_from_db", params={"offset": 0, "limit": 10})
    if resp.status_code == 200:
        detals = resp.json()
        print(f"   Получено деталей: {len(detals)}")
        if detals:
            print(f"   Первая деталь: {detals[0].get('name')}")
        else:
            print(f"   Ошибка {resp.status_code}:", resp.text)


    # 5. Создание заказа (требует авторизации) с правильным форматом items
    print("\n5. Создание заказа...")
    order_data = {
        "items": [
            {
                "detal_id": detal_id,
                "quantity": 1
            }
        ]
    }
    resp = requests.post(f"{BASE_URL}/orders/order", json=order_data, headers=headers)
    if resp.status_code == 200:
        print("   Заказ создан:", resp.json())
    else:
        print(f"   Ошибка {resp.status_code}:", resp.text)

    print("\nТестирование завершено.")



    
   
    


    


if __name__ == "__main__":
    test_api()
    