"""Демонстрационный источник данных для тестирования."""

import json

from app.models.vacancy import Vacancy
from app.sources.base_source import BaseDataSource


class JsonSource(BaseDataSource):
    """
    Демонстрационный источник вакансий с тестовыми данными.
    """

    def __init__(self, filepath: str | None = None):
        if filepath is None:
            raise ValueError("JSON не имеет пути")
        super().__init__(name="JSON Vacancy Source", source_type="json")
        self.filepath = filepath

    @staticmethod
    def read_json_lines(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    yield json.loads(line)


    def get_data(self):
        try:
            for ex in self.read_json_lines(self.filepath):
                try:
                    yield Vacancy(
                            ex["record_id"],
                            ex["title"],
                            ex["description"],
                            ex["company"],
                            self.name,
                            ex["created_at"],
                            ex["tags"],
                            ex["salary"],
                         )
                except KeyError:
                    continue

        except FileNotFoundError:
            pass
        except json.JSONDecodeError:
            pass

