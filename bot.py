"""SchoolSkills ChatBot — консультационный чат-бот образовательного проекта SchoolSkills.pro.

Программа работает локально, использует только стандартную библиотеку Python
и выбирает ответ по заранее заданным правилам (ключевые слова и основы слов).
Запуск: python bot.py
"""
import re

BOT_NAME = "SchoolSkills Bot"

# Каждая тема (намерение) описывается:
#   words  — ключевые слова, которые должны совпасть целиком;
#   stems  — основы слов: совпадение по началу слова, чтобы учитывать
#            словоформы русского языка («курс», «курсы», «курсов»...);
#   answer — готовый ответ.
# Порядок в списке задаёт приоритет, если в запросе есть слова нескольких тем.
INTENTS = [
    {
        "name": "support",
        "words": {"помогите", "помоги", "почта", "почту", "телефон"},
        "stems": ("поддержк", "связ", "контакт", "оператор", "помощ", "ошибк", "проблем"),
        "answer": "Для обращения в поддержку используйте контактные данные, "
                  "указанные на сайте образовательного проекта SchoolSkills.pro, "
                  "или обратитесь к администрации проекта.",
    },
    {
        "name": "registration",
        "words": set(),
        "stems": ("запис", "регистр", "зарегистр", "зачисл", "поступ"),
        "answer": "Для записи на обучение обратитесь к администрации образовательного "
                  "проекта SchoolSkills.pro: вам подскажут порядок записи.",
    },
    {
        "name": "price",
        "words": {"сколько", "почем", "почём"},
        "stems": ("стоит", "стоим", "цен", "оплат", "плат", "бесплат", "руб"),
        "answer": "Стоимость обучения зависит от выбранной программы. "
                  "Актуальную стоимость необходимо уточнить у администрации проекта.",
    },
    {
        "name": "schedule",
        "words": {"когда", "время", "времени"},
        "stems": ("расписан", "заняти", "урок", "график"),
        "answer": "Расписание занятий зависит от выбранной программы. "
                  "Его необходимо уточнить у администрации проекта.",
    },
    {
        "name": "courses",
        "words": set(),
        "stems": ("курс", "программ", "направлени", "предмет"),
        "answer": "Информацию о доступных программах обучения можно уточнить "
                  "у администрации образовательного проекта.",
    },
    {
        "name": "greeting",
        "words": {"привет", "здравствуй", "здравствуйте", "добрый", "хай", "hello", "hi"},
        "stems": (),
        "answer": "Здравствуйте! Чем могу помочь?",
    },
    {
        "name": "goodbye",
        "words": {"пока", "свидания", "досвидания", "выход", "exit", "quit"},
        "stems": (),
        "answer": "До свидания!",
    },
]

EMPTY_ANSWER = "Пожалуйста, введите вопрос."
FALLBACK_ANSWER = ("Извините, я не понял вопрос. Я могу рассказать о курсах, записи, "
                   "стоимости, расписании занятий и поддержке.")


def normalize(text):
    """Приводит текст к нижнему регистру, убирает пробелы по краям, заменяет ё на е."""
    if text is None:
        return ""
    return str(text).strip().lower().replace("ё", "е")


def split_words(text):
    """Возвращает список слов (русские и латинские буквы, цифры)."""
    return re.findall(r"[а-яa-z0-9]+", normalize(text))


def detect_intent(text):
    """Определяет тему запроса: имя намерения, 'empty' или 'unknown'."""
    words = split_words(text)
    if not words:
        return "empty"
    for intent in INTENTS:
        for word in words:
            if word in intent["words"] or word.startswith(intent["stems"]):
                return intent["name"]
    return "unknown"


def get_response(text):
    """Возвращает ответ бота на сообщение пользователя."""
    intent_name = detect_intent(text)
    if intent_name == "empty":
        return EMPTY_ANSWER
    for intent in INTENTS:
        if intent["name"] == intent_name:
            return intent["answer"]
    return FALLBACK_ANSWER


def run_chat(read=input, write=print):
    """Диалог в командной строке. Завершается по «Пока» или концу ввода."""
    write(f"{BOT_NAME}: Здравствуйте! Я консультационный бот SchoolSkills.pro. "
          f"Для выхода напишите «Пока».")
    while True:
        try:
            message = read("Пользователь: ")
        except (EOFError, KeyboardInterrupt):
            write(f"{BOT_NAME}: До свидания!")
            break
        write(f"{BOT_NAME}: {get_response(message)}")
        if detect_intent(message) == "goodbye":
            break


if __name__ == "__main__":
    run_chat()
