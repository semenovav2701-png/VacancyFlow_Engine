"""Базовые классы для источников данных."""

from abc import ABC, abstractmethod


class BaseDataSource(ABC):
    """
    Абстрактный базовый класс для всех источников данных.
    """

    def __init__(self, name: str, source_type: str):
        self.name = name
        self.source_type = source_type

    @abstractmethod
    def get_data(self):
        pass
    
    @abstractmethod
    def get_data_async(self):
        pass