from abc import ABC, abstractmethod


class BaseProcessor(ABC):

    @abstractmethod
    def normalize(self, vacancies):
        pass
