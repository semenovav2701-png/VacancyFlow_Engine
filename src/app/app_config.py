class AppConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):

            self.sources = [
                {"type": "demo"},
                {"type": "json", "filepath": "./src/app/data/test.json"},
                {"type": "json", "filepath": "./src/app/data/web_data.json"},
            ]

            self.strategy = "normalize"

            self._initialized = True
