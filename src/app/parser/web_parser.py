import requests
import json


class WebParser:
    """
    Компонент для получения данных из внешнего API
    и сохранения их в файл.
    """

    def __init__(self, url: str, output_file: str):
        self.url = url
        self.output_file = output_file

    def fetch(self) -> list[dict]:
        """
        Выполняет HTTP-запрос и возвращает сырые данные.
        """
        try:
            response = requests.get(self.url, timeout=5)
            response.raise_for_status()

            data = response.json()

            if not data:
                print("API вернул пустой ответ")
                return []

            print(f"[WebParser] Получено записей: {len(data)}")
            return data

        except requests.RequestException as e:
            print(f"[WebParser] Ошибка запроса: {e}")
            return []

    def transform(self, raw_data: list[dict]) -> list[dict]:
        """
        Преобразует данные API в формат проекта.
        """
        result = []

        for item in raw_data:
            try:
                result.append({
                    "record_id": item.get("id"),
                    "title": item.get("title", ""),
                    "description": item.get("body", ""),
                    "company": "API Company",
                    "source_name": "web",
                    "created_at": "",
                    "tags": [],
                    "salary": None
                })
            except Exception:
                continue

        return result

    def save(self, data: list[dict]):
        """
        Сохраняет данные в JSON Lines файл.
        """
        try:
            with open(self.output_file, "w", encoding="utf-8") as f:
                for item in data:
                    f.write(json.dumps(item, ensure_ascii=False) + "\n")

            print(f"[WebParser] Сохранено в {self.output_file}")

        except Exception as e:
            print(f"[WebParser] Ошибка записи файла: {e}")

    def run(self):
        """
        Полный цикл: получить → преобразовать → сохранить
        """
        raw_data = self.fetch()
        structured_data = self.transform(raw_data)
        self.save(structured_data)