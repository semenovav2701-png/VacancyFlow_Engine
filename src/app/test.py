from app.sources.base_source import BaseDataSource
from app.models.vacancy import Vacancy
from app.application import Application
from app.services.vacancy_processor import VacancyProcessor, NormalizeStrategy
import datetime

class BigGeneratorSource(BaseDataSource):
    def __init__(self, total: int):
        super().__init__(name="BigGenerator", source_type="generator")
        self.total = total

    def get_data(self):
        for i in range(1, self.total + 1):
            yield Vacancy(
                record_id=i,
                title=f"Job {i}",
                description="This is a test vacancy for performance check",
                company="TestCompany",
                source_name=self.name,
                created_at=str(datetime.datetime.now()),
                tags=["test", "bigdata"],
                salary=i % 100000
            )

def test_big_data():
    big_source = BigGeneratorSource(total=1_000_000)

    processor = VacancyProcessor(NormalizeStrategy())
    app = Application(sources=[big_source], processor=processor)

    app.run()


test_big_data()