"""Модели данных для вакансий."""

from .base_record import BaseRecord


class Vacancy(BaseRecord):
    """
    Класс, представляющий вакансию.

    Наследуется от BaseRecord и добавляет специфичные для вакансии поля.
    """

    def __init__(
        self,
        record_id: int,
        title: str,
        description: str,
        company: str,
        source_name: str,
        created_at: str,
        tags: list[str] | None = None,
        salary: int | None = None,
    ):
        super().__init__(record_id, source_name, created_at, tags)

        if not title or not title.strip():
            raise ValueError("title cannot be empty")

        if not description or not description.strip():
            raise ValueError("description cannot be empty")

        self.title = title.strip()
        self.description = description.strip()
        self.company = company.strip()
        self.salary = salary


    @property
    def source_name(self):
        return self.metadata.source_name


    def __eq__(self, other: object) -> bool:
        if not isinstance(other, "Vacancy"):
            return NotImplemented
        return (
            self.title == other.title
            and self.company == other.company
            and self.salary == other.salary
        )

    def __ne__(self, other: "Vacancy") -> bool:
        return not (self == other)

    def __lt__(self, other: "Vacancy") -> bool:
        if self.salary is None:
            return True
        if other.salary is None:
            return False
        return self.salary < other.salary

    def __gt__(self, other: "Vacancy") -> bool:
        if self.salary is None:
            return True
        if other.salary is None:
            return False
        return self.salary > other.salary

    def __str__(self) -> str:
        """
        Возвращает читаемое представление вакансии.
        """
        return (
            f"Vacancy #{self.record_id}\n"
            f"Title: {self.title}\n"
            f"Company: {self.company}\n"
            f"Salary: {self.salary if self.salary else 'Not specified'}\n"
        )

    def __repr(self) -> str:
        """
        Возвращает техническое представление вакансии.
        """
        return (
            f"Vacancy #{self.record_id}\n"
            f"Title: {self.title}\n"
            f"Company: {self.company}\n"
            f"Salary: {self.salary if self.salary else 'Not specified'}\n"
            f"Metadata: {self.metadata}"
        )


class NormalizedVacancy:
    """
    Нормализованная вакансия после обработки.

    Содержит очищенные и подготовленные данные для анализа.
    Ссылается на исходную вакансию через metadata.
    """

    def __init__(self, vacancy: Vacancy):
        self.metadata = vacancy.metadata
        self.record_id = vacancy.record_id
        self.normalized_title = vacancy.title.lower().strip()
        self.normalized_description = vacancy.description.lower().strip()
        self.word_count = len(vacancy.title.split()) + len(vacancy.description.split())
        self.is_valid = self.word_count >= 5 and len(self.normalized_title) > 0

    @property
    def source_name(self):
        return self.metadata.source_name

    def __str__(self):
        """
        Читаемое представление нормализованной вакансии.
        """
        return (
            f"NormalizedVacancy #{self.record_id}\n"
            f"Title: {self.normalized_title}\n"
            f"Word count: {self.word_count}\n"
            f"Source name: {self.source_name}\n"
            f"Valid: {self.is_valid}"
        )

    def __repr__(self):
        """
        Техническое представление вакансии.
        """
        return (
            f"NormalizedVacancy #{self.record_id}("
            f"title={self.normalized_title}, "
            f"word_count={self.word_count}, "
            f"source={self.source_name}, "
            f"valid={self.is_valid}"
            f")"
        )