"""Демонстрационный источник данных для тестирования."""

import time
import json
import asyncio
import aiofiles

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
                    time.sleep(0.01)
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
    

    @staticmethod
    async def read_json_lines_async(file_path):
        try:
            async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
                async for line in f:
                    line = line.strip()
                    if line:
                        yield json.loads(line)

        except FileNotFoundError:
            raise FileNotFoundError
        except json.JSONDecodeError:
            raise json.JSONDecodeError


    async def get_data_async(self):
        try:
            async for ex in self.read_json_lines_async(self.filepath):
                try:
                    await asyncio.sleep(0.01)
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