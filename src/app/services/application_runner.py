import io
import asyncio
from contextlib import redirect_stdout

from app.app_config import AppConfig
from app.application import Application
from app.managers.async_manager import AsyncProcessingManager
from app.services.strategy_factory import StrategyFactory
from app.services.vacancy_processor import (
    FilterStrategy,
    NormalizeStrategy,
    VacancyProcessor,
)
from app.sources.source_factory import DataSourceFactory
from app.sources.demo_source import DemoVacancySource
from app.sources.json_source import JsonSource

from app.sources.async_web_vacancy_source import HHVacancySource


class ApplicationRunner:
    def __init__(self):
        self._register_components()

    def _register_components(self) -> None:
        DataSourceFactory.register("demo", DemoVacancySource)
        DataSourceFactory.register("json", JsonSource)
        DataSourceFactory.register("hh", HHVacancySource)

        StrategyFactory.register("normalize", NormalizeStrategy)
        StrategyFactory.register("filter", FilterStrategy)

    def _build_application(self, user_conf: dict) -> Application:
        app_config = AppConfig()

        sources = []
        for source_type in user_conf.get("sources", app_config.sources.keys()):
            params = {k: v for k, v in app_config.sources[source_type].items() if k != "type"}
            sources.append(DataSourceFactory.create(source_type, **params))

        name_strategy = user_conf.get("strategy", app_config.strategy)

        strategy = StrategyFactory.create(name_strategy)
        processor = VacancyProcessor(strategy)


        name_execution_mode = user_conf.get("execution_mode", app_config.execution_mode)
        name_executor_type = user_conf.get("executor_type", app_config.executor_type)

        task_manager = AsyncProcessingManager(
            execution_mode=name_execution_mode,
            executor_type=name_executor_type,
            executor_task=processor,
        )

        return Application(
            sources=sources,
            task_manager=task_manager,
        )

    async def run(self, conf: dict) -> str:
        app = self._build_application(conf)

        buffer = io.StringIO()

        with redirect_stdout(buffer):
            await app.run_async()

        output = buffer.getvalue()

        if not output.strip():
            return "Сценарий завершился, но данных для вывода нет."

        return output