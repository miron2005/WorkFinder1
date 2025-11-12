import time
import jwt
import json
import requests

# Укажите путь к вашему JSON-файлу с ключами.
# Замените этот путь на реальный.
key_path = 'authorized_key.json'

try:
    # Чтение закрытого ключа из JSON-файла
    with open(key_path, 'r') as f:
        obj = json.load(f)
        private_key = obj['private_key']
        key_id = obj['id']
        service_account_id = obj['service_account_id']
except FileNotFoundError:
    print(f"Ошибка: Файл '{key_path}' не найден. Укажите правильный путь.")
    exit()
except json.JSONDecodeError:
    print(f"Ошибка: Не удалось разобрать JSON из файла '{key_path}'. Убедитесь, что файл имеет корректный формат.")
    exit()
except KeyError as e:
    print(f"Ошибка: Отсутствует необходимый ключ в JSON-файле: {e}")
    exit()


def create_jwt():
    """
    Создает JWT для получения IAM-токена в Yandex Cloud.
    """
    now = int(time.time())
    payload = {
        'aud': 'https://iam.api.cloud.yandex.net/iam/v1/tokens',
        'iss': service_account_id,
        'iat': now,
        'exp': now + 3600  # Срок жизни токена — 1 час
    }

    # Формирование JWT с использованием алгоритма PS256
    encoded_token = jwt.encode(
        payload,
        key=private_key,  # Передаем ключ для подписи
        algorithm='PS256',
        headers={'kid': key_id}
    )

    return encoded_token


def get_iam_token_from_jwt():
    """
    Обменивает JWT на IAM-токен, делая POST-запрос к Yandex Cloud IAM.
    """
    try:
        encoded_jwt = create_jwt()

        url = 'https://iam.api.cloud.yandex.net/iam/v1/tokens'

        headers = {
            "Content-Type": "application/json"
        }

        data = {
            "jwt": encoded_jwt
        }

        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()  # Вызовет исключение при ошибке HTTP

        iam_token = response.json().get('iamToken')

        if iam_token:
            print("Успешно получен IAM-токен:")
            print(iam_token)
            return iam_token
        else:
            print("Ошибка: IAM-токен не найден в ответе.")
            return None

    except requests.exceptions.RequestException as e:
        print(f"Ошибка при выполнении HTTP-запроса: {e}")
        return None


# Вызов функции для получения IAM-токена
if __name__ == '__main__':
    get_iam_token_from_jwt()