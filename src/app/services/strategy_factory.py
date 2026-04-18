from app.services.vacancy_processor import ProcessingStrategy


class StrategyFactory:
    _creators = {}

    @classmethod
    def register(cls, name: str, creator):
        cls._creators[name] = creator

    @classmethod
    def create(cls, name: str, **kwargs) -> ProcessingStrategy:
        creator = cls._creators.get(name)
        if creator is None:
            raise ValueError(f"Неизвестный источник данных: {name}")
        return creator(**kwargs)
