class AppConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):

            self.sources = {
                "demo": {"type": "demo"},
                "json": {"type": "json", "filepath": "./src/app/data/test.json"},
                #{"type": "json", "filepath": "./src/app/data/web_data.json"},
                "hh": {
                    "type": "hh",
                    "text": "Python developer",
                    "area": "1",
                    "pages": 1,
                    "per_page": 20,
                    "use_mock_on_fail": True,
                },
            }

            self.strategy = "normalize" #"filter" | "normalize"

            self.execution_mode = "async" #"async" | "hybrid"
            self.executor_type = "thread" #"thread" | "process"
            self.max_workers = 4

            self._initialized = True
