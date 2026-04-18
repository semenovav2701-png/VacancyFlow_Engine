from app.sources.base_source import BaseDataSource


class DataSourceFactory:
    _creators = {}

    @classmethod
    def register(cls, name: str, creator):
        cls._creators[name] = creator

    @classmethod
    def create(cls, name: str, **kwargs) -> BaseDataSource:
        creator = cls._creators.get(name)
        if creator is None:
            raise ValueError(f"Неизвестный источник данных: {name}")
        return creator(**kwargs)
