import time

from app.services.base_processor import BaseProcessor
from app.sources.base_source import BaseDataSource
from app.managers.async_manager import BaseTaskManager



class Application:
    def __init__(
        self,
        sources: list[BaseDataSource],
        #processor: BaseProcessor,
        task_manager: BaseTaskManager
    ):
        self.sources = sources
        #self.processor = processor
        self.task_manager = task_manager
    

    async def combined_stream(self):
        for source in self.sources:
            async for vacancy in source.get_data_async():
                yield vacancy


    async def run_async(self):
        print(f"Запустился run в режиме {self.task_manager.execution_mode}")
        start = time.time()

        combined_stream_data = self.combined_stream()

        processed_stream = self.task_manager.stream_process(combined_stream_data)

        source_count_el = {}

        async for vacancy in processed_stream:
            print(vacancy)
            source_count_el[vacancy.source_name] = (
                source_count_el.get(vacancy.source_name, 0) + 1
            )

        print("\nСтатистика по количеству записей по источникам:")
        for source_name, count in source_count_el.items():
            print(f"{source_name}: {count}")

        end = time.time()
        print(f"\n Время выполнения {self.task_manager.execution_mode}: {end - start:.4f} сек")
