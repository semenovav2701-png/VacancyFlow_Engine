class TelegramResultFormatter:
    TELEGRAM_MESSAGE_LIMIT = 3900

    def format_chunks(self, text: str) -> list[str]:
        if len(text) <= self.TELEGRAM_MESSAGE_LIMIT:
            return [text]

        chunks = []

        current = []
        current_length = 0

        for line in text.splitlines():
            line_length = len(line) + 1

            if current_length + line_length > self.TELEGRAM_MESSAGE_LIMIT:
                chunks.append("\n".join(current))
                current = []
                current_length = 0

            current.append(line)
            current_length += line_length

        if current:
            chunks.append("\n".join(current))

        return chunks