class MetaData:
    def __init__(
        self,
        record_id: int,
        source_name: str,
        created_at: str,
        tags: list[str] | None = None,
    ):
        if record_id <= 0:
            raise ValueError("record_id must be positive")

        self.record_id = record_id
        self.source_name = source_name
        self.created_at = created_at
        self.tags = tags or []

    def __repr__(self) -> str:
        return (
            f"<{self.__class__.__name__} "
            f"id={self.record_id} "
            f"source={self.source_name} "
            f"created_at={self.created_at}>"
        )
