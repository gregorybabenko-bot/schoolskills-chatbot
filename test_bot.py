"""Автоматизированные тесты SchoolSkills ChatBot (стандартный модуль unittest).

Запуск тестов:          python -m unittest -v test_bot
Отчёт точности/скорости: python test_bot.py report
"""
import sys
import time
import unittest

from bot import (EMPTY_ANSWER, FALLBACK_ANSWER, INTENTS, detect_intent,
                 get_response, run_chat)

# Семь обязательных сценариев индивидуального задания.
REQUIRED_SCENARIOS = [
    ("Привет", "greeting"),
    ("Какие есть курсы?", "courses"),
    ("Как записаться?", "registration"),
    ("Сколько стоит обучение?", "price"),
    ("Когда занятия?", "schedule"),
    ("Как связаться с поддержкой?", "support"),
    ("Пока", "goodbye"),
]

# Фиксированная тестовая выборка для расчёта точности распознавания (40 запросов).
# Включает штатные формулировки, варианты, регистр, пробелы, ошибочный ввод
# и несколько заведомо трудных формулировок для проверки ограничений.
ACCURACY_SET = REQUIRED_SCENARIOS + [
    ("Здравствуйте", "greeting"),
    ("Добрый день!", "greeting"),
    ("  ПРИВЕТ  ", "greeting"),
    ("Какие курсы у вас есть?", "courses"),
    ("Расскажите о программах обучения", "courses"),
    ("Есть курс по математике?", "courses"),
    ("Хочу записаться на курс", "registration"),
    ("Где пройти регистрацию?", "registration"),
    ("Как оформить запись?", "registration"),
    ("Какая цена?", "price"),
    ("Сколько стоят занятия?", "price"),
    ("Обучение платное?", "price"),
    ("Есть бесплатные уроки?", "price"),
    ("Какое расписание?", "schedule"),
    ("Во сколько начинается урок?", "schedule"),
    ("В какое время занятие?", "schedule"),
    ("Нужна помощь", "support"),
    ("У меня ошибка на сайте", "support"),
    ("Дайте контакты поддержки", "support"),
    ("До свидания", "goodbye"),
    ("пока!", "goodbye"),
    ("", "empty"),
    ("     ", "empty"),
    ("???", "empty"),
    ("Как дела?", "unknown"),
    ("Какая погода?", "unknown"),
    ("asdfgh", "unknown"),
    # Трудные формулировки (синонимы и разговорная речь):
    ("Хочу учиться у вас", "courses"),
    ("Сколько длится курс?", "courses"),
    ("Чему у вас можно научиться?", "courses"),
    ("Как к вам попасть?", "registration"),
    ("Не могу войти в личный кабинет", "support"),
    ("Пока не понял, где курсы", "courses"),
]


class RequiredScenariosTest(unittest.TestCase):
    def test_seven_required_scenarios(self):
        for message, expected in REQUIRED_SCENARIOS:
            with self.subTest(message=message):
                self.assertEqual(detect_intent(message), expected)

    def test_answers_match_scenarios(self):
        self.assertEqual(get_response("Привет"), "Здравствуйте! Чем могу помочь?")
        self.assertEqual(get_response("Пока"), "До свидания!")
        self.assertIn("программах обучения", get_response("Какие есть курсы?"))
        self.assertIn("записи", get_response("Как записаться?"))
        self.assertIn("уточнить", get_response("Сколько стоит обучение?"))
        self.assertIn("Расписание", get_response("Когда занятия?"))
        self.assertIn("поддержку", get_response("Как связаться с поддержкой?"))


class InputHandlingTest(unittest.TestCase):
    def test_letter_case(self):
        for message in ("ПРИВЕТ", "привет", "ПрИвЕт"):
            self.assertEqual(detect_intent(message), "greeting")

    def test_spaces_around_text(self):
        self.assertEqual(detect_intent("   Когда занятия?   "), "schedule")

    def test_several_variants_of_one_question(self):
        for message in ("Сколько стоит обучение?", "Какая цена?",
                        "Стоимость курса", "Как оплатить?"):
            with self.subTest(message=message):
                self.assertEqual(detect_intent(message), "price")

    def test_word_forms(self):
        for message, expected in (("Когда занятие?", "schedule"),
                                  ("Когда будут занятия?", "schedule"),
                                  ("Список курсов", "courses"),
                                  ("Запись на курс", "registration")):
            with self.subTest(message=message):
                self.assertEqual(detect_intent(message), expected)

    def test_unknown_question(self):
        self.assertEqual(get_response("Какая погода?"), FALLBACK_ANSWER)

    def test_empty_input(self):
        for message in ("", "   ", "!!!", None):
            with self.subTest(message=message):
                self.assertEqual(get_response(message), EMPTY_ANSWER)

    def test_poka_inside_other_word_is_not_goodbye(self):
        self.assertNotEqual(detect_intent("Покажите курсы"), "goodbye")

    def test_every_intent_has_answer(self):
        for intent in INTENTS:
            self.assertTrue(intent["answer"].strip())


class DialogTest(unittest.TestCase):
    def run_dialog(self, messages):
        inputs = iter(messages)
        output = []

        def fake_input(prompt):
            try:
                return next(inputs)
            except StopIteration:
                raise EOFError

        run_chat(read=fake_input, write=output.append)
        return output

    def test_several_messages_in_a_row(self):
        out = self.run_dialog(["Привет", "Какие есть курсы?", "Пока", "Не должно читаться"])
        self.assertEqual(len(out), 4)  # приветствие программы + 3 ответа
        self.assertEqual(out[1], "SchoolSkills Bot: Здравствуйте! Чем могу помочь?")
        self.assertIn("программах обучения", out[2])
        self.assertEqual(out[3], "SchoolSkills Bot: До свидания!")

    def test_end_of_input_finishes_dialog(self):
        out = self.run_dialog(["Как записаться?"])
        self.assertEqual(out[-1], "SchoolSkills Bot: До свидания!")


def accuracy_report():
    correct = 0
    print(f"{'№':>3} | {'Запрос':38} | {'Ожидалось':12} | {'Получено':12} | Итог")
    for number, (message, expected) in enumerate(ACCURACY_SET, 1):
        actual = detect_intent(message)
        ok = actual == expected
        correct += ok
        print(f"{number:>3} | {message!r:38} | {expected:12} | {actual:12} | {'да' if ok else 'НЕТ'}")
    total = len(ACCURACY_SET)
    print(f"\nКорректно распознано: {correct} из {total}; точность = {correct / total * 100:.1f}%")

    repeats = 10000
    start = time.perf_counter()
    for _ in range(repeats):
        for message, _expected in ACCURACY_SET:
            get_response(message)
    elapsed = time.perf_counter() - start
    calls = repeats * total
    print(f"Скорость: {calls} вызовов get_response за {elapsed:.3f} с; "
          f"среднее время ответа {elapsed / calls * 1e6:.1f} мкс")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "report":
        accuracy_report()
    else:
        unittest.main(verbosity=2)
