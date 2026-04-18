from app.app_config import AppConfig
from app.application import Application
from app.services.strategy_factory import StrategyFactory
from app.services.vacancy_processor import (
    FilterStrategy,
    NormalizeStrategy,
    VacancyProcessor,
)
from app.sources.demo_source import DemoVacancySource
from app.sources.json_source import JsonSource
from app.sources.source_factory import DataSourceFactory

from app.parser.web_parser import WebParser

DataSourceFactory.register("demo", DemoVacancySource)
DataSourceFactory.register("json", JsonSource)
StrategyFactory.register("normalize", NormalizeStrategy)
StrategyFactory.register("filter", FilterStrategy)


def main():
    config = AppConfig()

    parser = WebParser(
        url="https://jsonplaceholder.typicode.com/posts",
        output_file="./src/app/data/web_data.json",
    )
    parser.run()

    sources = []

    for conf in config.sources:
        name = conf["type"]
        params = {k: v for k, v in conf.items() if k != "type"}
        sources.append(DataSourceFactory.create(name, **params))

    
    strategy = StrategyFactory.create(config.strategy)
    processor = VacancyProcessor(strategy)

    app = Application(sources=sources, processor=processor)

    app.run()


if __name__ == "__main__":
    main()