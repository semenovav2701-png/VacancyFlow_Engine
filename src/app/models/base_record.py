"""Базовые модели данных."""

from .metadata import MetaData

"""
    Базовый класс для всех записей данных.
"""


class BaseRecord:
    def __init__(
        self,
        record_id: int,
        source_name: str,
        created_at: str,
        tags: list[str] | None = None,
    ):

        self.metadata = MetaData(record_id, source_name, created_at, tags)

    @property
    def record_id(self):
        return self.metadata.record_id

    def __repr__(self) -> str:
        """
        Возвращает строковое представление для отладки.
        """
        return self.metadata.__repr__()
