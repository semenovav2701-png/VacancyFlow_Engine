"""Сервисы для обработки вакансий."""

from abc import ABC, abstractmethod

from app.models.vacancy import NormalizedVacancy, Vacancy


class ProcessingStrategy(ABC):
    @abstractmethod
    def process(self, vacancies):
        """Принимает итератор вакансий, возвращает итератор/генератор."""
        pass

class NormalizeStrategy(ProcessingStrategy):
    def process(self, vacancies):
        for vacancy in vacancies:
            normalized = NormalizedVacancy(vacancy)
            if normalized.is_valid:
                yield normalized

class FilterStrategy(ProcessingStrategy):
    def process(self, vacancies):
        for vacancy in vacancies:
            if vacancy.salary and vacancy.salary >= 1000:
                yield vacancy


# class StatisticsStrategy(ProcessingStrategy):
#     def process(self, vacancies: list[Vacancy]):
#         aver_salary = 0
#         max_salary = 0
#         min_salary = 0
#         for v in vacancies:
#             aver_salary += v.salary/len(vacancies)
#             max_salary = max(max_salary, v.salary)
#             min_salary = min(min_salary, v.salary)

#         return {
#             "average_salary": aver_salary,
#             "max_salary": max_salary,
#             "min_salary": min_salary,
#             "count": len(vacancies)
#         }


class VacancyProcessor:
    """Обработчик вакансий, выполняющий нормализацию и фильтрацию и сбор статистики."""

    def __init__(self, strategy: ProcessingStrategy):
        self.strategy = strategy

    def process(self, vacancies):
        return self.strategy.process(vacancies)
