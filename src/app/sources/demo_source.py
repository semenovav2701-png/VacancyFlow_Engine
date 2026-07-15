"""Демонстрационный источник данных для тестирования."""

from app.models.vacancy import Vacancy
from app.sources.base_source import BaseDataSource


class DemoVacancySource(BaseDataSource):
    """
    Демонстрационный источник вакансий с тестовыми данными.
    """

    def __init__(self):
        super().__init__(name="Demo Vacancy Source", source_type="demo")

    def get_data(self):

        yield Vacancy(
                record_id=1,
                title="Python Developer",
                description="Очень крутая должность",
                company="Арасака",
                source_name=self.name,
                created_at="11:12 01.02.2025",
                tags=["python", "backend"],
                salary=150000,
            )
        yield Vacancy(
                record_id=2,
                title="Scam",
                description="Скам",
                company="Арасака",
                source_name=self.name,
                created_at="11:12 01.02.2025",
                tags=["python", "backend"],
                salary=150000,
            )
        yield Vacancy(
                record_id=3,
                title="ЛучшаЯ должность",
                description="Очень крутая должность, советую",
                company="Арасака",
                source_name=self.name,
                created_at="11:12 01.02.2025",
                tags=["python", "backend"],
                salary=10,
            )


    async def get_data_async(self):
        yield Vacancy(
                record_id=1,
                title="Python Developer",
                description="Очень крутая должность",
                company="Арасака",
                source_name=self.name,
                created_at="11:12 01.02.2025",
                tags=["python", "backend"],
                salary=150000,
            )
        yield Vacancy(
                record_id=2,
                title="Scam",
                description="Скам",
                company="Арасака",
                source_name=self.name,
                created_at="11:12 01.02.2025",
                tags=["python", "backend"],
                salary=150000,
            )
        yield Vacancy(
                record_id=3,
                title="ЛучшаЯ должность",
                description="Очень крутая должность, советую",
                company="Арасака",
                source_name=self.name,
                created_at="11:12 01.02.2025",
                tags=["python", "backend"],
                salary=10,
            )