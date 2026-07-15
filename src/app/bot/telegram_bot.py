from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram import F

from app.services.application_runner import ApplicationRunner
from app.services.result_formatter import TelegramResultFormatter

import os

class UserForm(StatesGroup):
    waiting_for_sources = State()
    waiting_for_strategy = State()
    waiting_for_execution_mode = State()
    waiting_for_executor_type = State()
    confirming = State()



class BotApp:
    def __init__(self, token: str):
        self.token = token
        self.formatter = TelegramResultFormatter()
        self.dp = Dispatcher()

        self._setup_handlers()
    

    async def start_bot(self):
        proxy = os.getenv("TELEGRAM_PROXY")
        session = AiohttpSession(
            proxy=proxy,
            timeout=60,
        )

        bot = Bot(token=self.token, session=session)

        try:
            await bot.delete_webhook(drop_pending_updates=True)

            print("Polling started...")
            await self.dp.start_polling(
                bot,
                allowed_updates=self.dp.resolve_used_update_types(),
            )
        finally:
            await bot.session.close()
    
    def _setup_handlers(self):
        formatter = self.formatter


        @self.dp.message(Command("start"))
        async def start_handler(message: Message):
            await message.answer(
                "Команды:\n"
                "/run — запустить сбор и обработку вакансий\n"
                "/help — помощь"
            )


        @self.dp.message(Command("help"))
        async def help_handler(message: Message):
            await message.answer(
                "Доступные команды:\n"
                "/run — запустить основной сценарий\n"
                "/config — настройка поиска\n"
                "/help — показать помощь"
            )


        @self.dp.message(Command("config"))
        async def start_config(message: Message, state: FSMContext):
            await state.set_state(UserForm.waiting_for_sources)
            await _show_sources_keyboard(message)
        

        async def _show_sources_keyboard(message: Message):
            source_keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="DEMO", callback_data="add_source_demo")],
                [InlineKeyboardButton(text="JSON", callback_data="add_source_json")],
                [InlineKeyboardButton(text="HH", callback_data="add_source_hh")],
                [InlineKeyboardButton(text="Готово", callback_data="sources_done")]
            ])
            
            await message.answer(
                "Выберите источники, откуда будут взяты данные:",
                reply_markup=source_keyboard
            )


        @self.dp.callback_query(UserForm.waiting_for_sources, F.data.startswith("add_source_"))
        async def add_source(callback: CallbackQuery, state: FSMContext):
            data = await state.get_data()
            sources = data.get("sources", [])

            source = callback.data.replace("add_source_", "")
            sources.append(source)

            await state.update_data(sources=sources)


        @self.dp.callback_query(F.data == "sources_done")
        async def sources_done(callback: CallbackQuery, state: FSMContext):
            await state.set_state(UserForm.waiting_for_strategy)
            await _show_strategy_keyboard(callback.message)


        async def _show_strategy_keyboard(message: Message):
            strategy_keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="filter", callback_data="set_strategy_filter")],
                [InlineKeyboardButton(text="normalize", callback_data="set_strategy_normalize")],
                [InlineKeyboardButton(text="Готово", callback_data="strategy_done")]
            ])
            
            await message.answer(
                "Выберите стратегию обработки:",
                reply_markup=strategy_keyboard
            )
        

        @self.dp.callback_query(UserForm.waiting_for_strategy, F.data.startswith("set_strategy_"))
        async def set_strategy(callback: CallbackQuery, state: FSMContext):
            data = await state.get_data()
            strategy = data.get("strategy", "")

            strategy = callback.data.replace("set_strategy_", "")

            await state.update_data(strategy=strategy)


        @self.dp.callback_query(F.data == "strategy_done")
        async def strategy_done(callback: CallbackQuery, state: FSMContext):
            await state.set_state(UserForm.waiting_for_execution_mode)
            await _show_execution_mode_keyboard(callback.message)


        async def _show_execution_mode_keyboard(message: Message):
            execution_mode_keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="async", callback_data="set_execution_mode_async")],
                [InlineKeyboardButton(text="hybrid", callback_data="set_execution_mode_hybrid")],
                [InlineKeyboardButton(text="Готово", callback_data="execution_mode_done")]
            ])
            
            await message.answer(
                "Выберите режим работы:",
                reply_markup=execution_mode_keyboard
            )
        

        @self.dp.callback_query(UserForm.waiting_for_execution_mode, F.data.startswith("set_execution_mode_"))
        async def set_execution_mode(callback: CallbackQuery, state: FSMContext):
            data = await state.get_data()
            execution_mode = data.get("execution_mode", "")

            execution_mode = callback.data.replace("set_execution_mode_", "")

            await state.update_data(execution_mode=execution_mode)


        @self.dp.callback_query(F.data == "execution_mode_done")
        async def execution_mode_done(callback: CallbackQuery, state: FSMContext):
            await callback.message.answer(
                "Настройка закончена",
                reply_markup=None
            )

        
        @self.dp.message(Command("run"))
        async def run_handler(message: Message, state: FSMContext):
            data = await state.get_data()

            conf = {}

            if data.get("sources") is not None:
                conf["sources"] = data.get("sources")
            if data.get("strategy") is not None:
                conf["strategy"] = data.get("strategy")
            if data.get("execution_mode") is not None:
                conf["execution_mode"] = data.get("execution_mode")


            await message.answer("Запускаю сбор и обработку вакансий...")

            try:
                runner = ApplicationRunner()

                result_text = await runner.run(conf)

                chunks = formatter.format_chunks(result_text)

                for chunk in chunks[:5]:
                    await message.answer(chunk)

                if len(chunks) > 5:
                    await message.answer(
                        f"Вывод слишком большой. Показаны первые 5 сообщений из {len(chunks)}."
                    )

            except Exception as error:
                await message.answer(f"Ошибка при запуске сценария: {error}")
            