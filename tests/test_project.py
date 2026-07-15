import pytest

from app.models.vacancy import Vacancy
from app.services.vacancy_processor import (
    NormalizeStrategy,
    FilterStrategy,
    VacancyProcessor,
)
from app.sources.async_web_vacancy_source import HHVacancySource
from app.managers.async_manager import AsyncProcessingManager


def make_vacancy(
    record_id: int = 1,
    title: str = "Python Developer",
    description: str = "Разработка backend сервиса на Python",
    company: str = "Test Company",
    source_name: str = "test",
    salary: int | None = 150000,
):
    return Vacancy(
        record_id=record_id,
        title=title,
        description=description,
        company=company,
        source_name=source_name,
        created_at="2026-05-17T10:00:00",
        tags=["python", "backend"],
        salary=salary,
    )


def test_normalize_strategy_processes_valid_vacancy():
    vacancy = make_vacancy()

    result = list(NormalizeStrategy().process([vacancy]))

    assert len(result) == 1
    assert result[0].normalized_title == "python developer"
    assert result[0].source_name == "test"


def test_filter_strategy_drops_vacancy_without_salary():
    vacancy = make_vacancy(salary=None)

    result = list(FilterStrategy().process([vacancy]))

    assert result == []


def test_hh_source_parse_valid_item_without_network():
    source = HHVacancySource(
        text="Python developer",
        pages=1,
        per_page=1,
        request_delay=0,
        use_mock_on_fail=False,
    )

    item = {
        "id": "123",
        "name": "Python Backend Developer",
        "employer": {"name": "HH Test Company"},
        "snippet": {
            "requirement": "Python, FastAPI",
            "responsibility": "Разработка backend сервиса",
        },
        "salary": {"from": 100000, "to": 200000},
        "published_at": "2026-05-17T10:00:00+0300",
    }

    vacancy = source._parse_item(item)

    assert vacancy is not None
    assert vacancy.record_id == 123
    assert vacancy.title == "Python Backend Developer"
    assert vacancy.company == "HH Test Company"
    assert vacancy.salary == 150000


def test_hh_source_parse_invalid_item_returns_none():
    source = HHVacancySource(
        text="Python developer",
        pages=1,
        per_page=1,
        request_delay=0,
        use_mock_on_fail=False,
    )

    item = {
        "id": "bad-id",
        "name": "Python Developer",
        "employer": {"name": "Company"},
        "snippet": {
            "requirement": "Python",
            "responsibility": "Backend",
        },
        "salary": None,
        "published_at": "2026-05-17T10:00:00+0300",
    }

    vacancy = source._parse_item(item)

    assert vacancy is None
    assert source.errors_total == 1


@pytest.mark.asyncio
async def test_hh_source_get_data_async_with_fake_fetch():
    source = HHVacancySource(
        text="Python developer",
        pages=1,
        per_page=1,
        request_delay=0,
        use_mock_on_fail=False,
    )

    async def fake_fetch_page(session, page):
        return {
            "items": [
                {
                    "id": "1",
                    "name": "Python Developer",
                    "employer": {"name": "Fake HH"},
                    "snippet": {
                        "requirement": "Python",
                        "responsibility": "Backend development",
                    },
                    "salary": {"from": 100000, "to": 120000},
                    "published_at": "2026-05-17T10:00:00+0300",
                }
            ]
        }

    source._fetch_page = fake_fetch_page

    result = []
    async for vacancy in source.get_data_async():
        result.append(vacancy)

    assert len(result) == 1
    assert result[0].title == "Python Developer"
    assert result[0].salary == 110000
    assert source.yielded_vacancies_total == 1


class FakeProcessor:
    async def process_async(self, stream):
        async for item in stream:
            yield f"async:{item}"

    def single_process(self, item):
        return f"hybrid:{item}"


async def fake_stream():
    for item in [1, 2, 3]:
        yield item


@pytest.mark.asyncio
async def test_async_processing_manager_async_mode():
    manager = AsyncProcessingManager(
        execution_mode="async",
        executor_type="thread",
        executor_task=FakeProcessor(),
    )

    result = []
    async for item in manager.stream_process(fake_stream()):
        result.append(item)

    assert result == ["async:1", "async:2", "async:3"]


@pytest.mark.asyncio
async def test_async_processing_manager_hybrid_thread_mode():
    manager = AsyncProcessingManager(
        execution_mode="hybrid",
        executor_type="thread",
        executor_task=FakeProcessor(),
    )

    result = []
    async for item in manager.stream_process(fake_stream()):
        result.append(item)

    assert result == ["hybrid:1", "hybrid:2", "hybrid:3"]