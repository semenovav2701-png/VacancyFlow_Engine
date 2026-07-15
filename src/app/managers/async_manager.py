from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from abc import ABC, abstractmethod

import asyncio

class BaseTaskManager(ABC):
    @abstractmethod
    def stream_process(self):
        pass


class AsyncProcessingManager(BaseTaskManager):
    def __init__(self, execution_mode: str, executor_type:str, executor_task):
        self.execution_mode = execution_mode
        self.executor_type = executor_type
        self.executor_task = executor_task
    

    async def process_async(self, stream):
        async for raw in self.executor_task.process_async(stream):
                yield raw


    async def process_hybrid(self, stream):

        if self.executor_type == "sequential":
            async for vacancy in stream:
                result = self.executor_task.single_process(vacancy)
                if result is not None:
                    yield result

        elif self.executor_type == "thread":
            loop = asyncio.get_running_loop()

            with ThreadPoolExecutor() as executor:
                async for vacancy in stream:
                    result = await loop.run_in_executor(
                        executor,
                        self.executor_task.single_process,
                        vacancy
                    )

                    if result is not None:
                        yield result  

        elif self.executor_type == "process":
            loop = asyncio.get_running_loop()

            with ProcessPoolExecutor() as executor:
                async for vacancy in stream:
                    result = await loop.run_in_executor(
                        executor,
                        self.executor_task.single_process,
                        vacancy
                    )

                    if result is not None:
                        yield result

        else:
            raise ValueError(f"Unknown mode: {self.executor_type}")


    async def stream_process(self, stream):
        if self.execution_mode == "async":
            async for item in self.process_async(stream):
                yield item

        elif self.execution_mode == "hybrid":
            async for item in self.process_hybrid(stream):
                yield item
        else:
            raise ValueError(f"Unknown mode: {self.execution_mode}")