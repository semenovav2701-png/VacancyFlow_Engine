import asyncio
import aiohttp
import re
from html import unescape

from app.models.vacancy import Vacancy
from app.sources.base_source import BaseDataSource



class HHVacancySource(BaseDataSource):
    API_URL = "https://api.hh.ru/vacancies"

    def __init__(
        self,
        text: str,
        area: str = "1",
        pages: int = 1,
        per_page: int = 20,
        max_concurrent_requests: int = 3,
        request_delay: float = 0.2,
        max_retries: int = 3,
        timeout: int = 5,
        use_mock_on_fail: bool = True,
    ):
        super().__init__(name="HH Vacancy Source", source_type="web")

        self.text = text
        self.area = area
        self.pages = pages
        self.per_page = per_page
        self.max_concurrent_requests = max_concurrent_requests
        self.request_delay = request_delay
        self.max_retries = max_retries
        self.timeout = timeout
        self.headers = {
            "User-Agent": "VacancyParserStudentProject/1.0 (leha.semenov.07@yandex.ru)"
        }

        self._semaphore = asyncio.Semaphore(max_concurrent_requests)

        self.requests_total = 0
        self.responses_success = 0
        self.errors_total = 0
        self.retries_total = 0
        self.rate_limited_total = 0
        self.parsed_items_total = 0
        self.yielded_vacancies_total = 0

        self.use_mock_on_fail = use_mock_on_fail


    def get_data(self):
        raise RuntimeError("HHVacancySource supports only async data loading")
    

    async def _fetch_page(self, session: aiohttp.ClientSession, page: int) -> dict | None:
        params = {
            "text": self.text,
            "area": self.area,
            "page": page,
            "per_page": self.per_page,
        }

        for attempt in range(1, self.max_retries + 1):
            try:
                async with self._semaphore:
                    await asyncio.sleep(self.request_delay)

                    self.requests_total += 1

                    async with session.get(self.API_URL, params=params, headers=self.headers,) as response:
                        if response.status == 200:
                            self.responses_success += 1
                            return await response.json()

                        response_text = await response.text()
                        print(
                            f"[HH] Request failed. "
                            f"Status={response.status}, "
                            f"params={params}, "
                            f"body={response_text}"
                        )

                        if response.status == 429:
                            self.rate_limited_total += 1
                            self.retries_total += 1
                            await asyncio.sleep(1.0 * attempt)
                            continue

                        if response.status >= 500:
                            self.errors_total += 1
                            self.retries_total += 1
                            await asyncio.sleep(0.5 * attempt)
                            continue

                        self.errors_total += 1
                        return None

            except aiohttp.ClientError as error:
                self.errors_total += 1
                self.retries_total += 1
                await asyncio.sleep(0.5 * attempt)

            except asyncio.TimeoutError:
                self.errors_total += 1
                self.retries_total += 1
                await asyncio.sleep(0.5 * attempt)

        return None
    

    def _normalize_salary(self, salary_data: dict | None) -> int | None:
        if not salary_data:
            return None

        salary_from = salary_data.get("from")
        salary_to = salary_data.get("to")

        if salary_from and salary_to:
            return int((salary_from + salary_to) / 2)

        if salary_from:
            return int(salary_from)

        if salary_to:
            return int(salary_to)

        return None
    

    def _parse_item(self, item: dict) -> Vacancy | None:
        try:
            record_id = int(item["id"])
            title = item.get("name", "").strip()

            employer = item.get("employer") or {}
            company = employer.get("name", "Unknown company").strip()

            snippet = item.get("snippet") or {}
            requirement = snippet.get("requirement") or ""
            responsibility = snippet.get("responsibility") or ""

            description = f"{requirement} {responsibility}".strip()

            if not title or not description:
                return None

            salary = self._normalize_salary(item.get("salary"))
            created_at = item.get("published_at", "")

            return Vacancy(
                record_id=record_id,
                title=title,
                description=description,
                company=company,
                source_name=self.name,
                created_at=created_at,
                tags=["hh", "web"],
                salary=salary,
            )

        except (KeyError, ValueError, TypeError) as error:
            self.errors_total += 1
            print(f"[HH] Failed to parse item: {error}")
            return None
    

    def _get_mock_page(self, page: int) -> dict:
        return {
            "items": [
                {
                    "id": str(page * 100 + 1),
                    "name": "Junior Python Developer",
                    "employer": {
                        "name": "Учебная IT Компания"
                    },
                    "snippet": {
                        "requirement": "Python, основы ООП, SQL, Git.",
                        "responsibility": "Разработка учебного backend-сервиса и обработка данных."
                    },
                    "salary": {
                        "from": 70000,
                        "to": 110000,
                        "currency": "RUR"
                    },
                    "published_at": "2026-05-17T10:00:00+0300"
                },
                {
                    "id": str(page * 100 + 2),
                    "name": "Python Backend Developer",
                    "employer": {
                        "name": "Backend Lab"
                    },
                    "snippet": {
                        "requirement": "Python, FastAPI, PostgreSQL, Docker.",
                        "responsibility": "Создание REST API, работа с базой данных, написание асинхронного кода."
                    },
                    "salary": {
                        "from": 120000,
                        "to": 180000,
                        "currency": "RUR"
                    },
                    "published_at": "2026-05-17T11:00:00+0300"
                },
                {
                    "id": str(page * 100 + 3),
                    "name": "Data Analyst Python",
                    "employer": {
                        "name": "DataStart"
                    },
                    "snippet": {
                        "requirement": "Python, pandas, SQL, аналитическое мышление.",
                        "responsibility": "Анализ данных, подготовка отчетов и визуализация результатов."
                    },
                    "salary": {
                        "from": 90000,
                        "to": 130000,
                        "currency": "RUR"
                    },
                    "published_at": "2026-05-17T12:00:00+0300"
                }
            ],
            "page": page,
            "pages": self.pages,
            "per_page": self.per_page,
            "found": 3,
        }


    async def get_data_async(self):
        timeout = aiohttp.ClientTimeout(total=self.timeout)

        async with aiohttp.ClientSession(timeout=timeout) as session:
            tasks = [
                asyncio.create_task(self._fetch_page(session, page))
                for page in range(self.pages)
            ]

            for page, task in enumerate(asyncio.as_completed(tasks)):
                page_data = await task

                if not page_data:
                    if self.use_mock_on_fail:
                        page_data = self._get_mock_page(page)
                    else:
                        continue

                items = page_data.get("items", [])

                for item in items:
                    self.parsed_items_total += 1

                    vacancy = self._parse_item(item)

                    if vacancy is None:
                        continue

                    self.yielded_vacancies_total += 1
                    yield vacancy
    
    def get_stats(self) -> dict:
        return {
            "requests_total": self.requests_total,
            "responses_success": self.responses_success,
            "errors_total": self.errors_total,
            "retries_total": self.retries_total,
            "rate_limited_total": self.rate_limited_total,
            "parsed_items_total": self.parsed_items_total,
            "yielded_vacancies_total": self.yielded_vacancies_total,
        }

