"""Главный класс приложения, координирующий работу компонентов."""

from app.services.base_processor import BaseProcessor
from app.sources.base_source import BaseDataSource


class Application:
    """
    Главное приложение, управляющее конвейером обработки данных.

    Координирует работу источников данных и обработчиков.
    """

    def __init__(self, sources: list[BaseDataSource], processor: BaseProcessor):

        self.sources = sources
        self.processor = processor


    def run(self):
        def combined_stream(sources):
            for source in sources:
                yield from source.get_data()

        """Запускает основной конвейер обработки данных."""
        all_vacancies_stream = combined_stream(self.sources)

        processed_vacancies_stream = self.processor.process(all_vacancies_stream)

        source_count_el = {}

        for vacancy in processed_vacancies_stream:
            print(vacancy)
            source_count_el[vacancy.source_name] = source_count_el.get(vacancy.source_name, 0) + 1

        print("\nСтатистика по количеству записей по источникам:")
        for source_name, count in source_count_el.items():
            print(f"{source_name}: {count}")
