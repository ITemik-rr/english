import random
import speech_recognition as sr
import pyttsx3
from googletrans import Translator  # для автоматического перевода

def setup_tts():
    """Настройка движка для голосового вывода."""
    engine = pyttsx3.init()
    return engine

def speak(text, engine, language='en'):
    """Произносит текст голосом. language: 'en' или 'ru'."""
    voices = engine.getProperty('voices')
    target_voice = None

    for voice in voices:
        if language == 'ru' and ('ru' in voice.languages or 'russian' in voice.name.lower()):
            target_voice = voice.id
            break
        elif language == 'en' and ('en' in voice.languages or 'english' in voice.name.lower()):
            target_voice = voice.id
            break

    if target_voice:
        engine.setProperty('voice', target_voice)

    engine.say(text)
    engine.runAndWait()

def recognize_speech():
    """Распознаёт английскую речь. Возвращает текст в нижнем регистре или None."""
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Говорите сейчас (английский)...")
        audio = r.listen(source)
        try:
            recognized = r.recognize_google(audio, language="en-US")
            return recognized.lower()
        except sr.UnknownValueError:
            print("❌ Не удалось распознать речь.")
            return None
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return None

def get_translation(word):
    """Переводит слово с русского на английский через googletrans."""
    translator = Translator()
    try:
        translation = translator.translate(word, src='ru', dest='en')
        return translation.text.lower()
    except Exception as e:
        print(f"❌ Ошибка перевода: {e}")
        return None

def play_game():
    """Основная функция игры — перевод с русского на английский с проверкой произношения."""
    print("🎮 Добро пожаловать в игру «Переведи и произнеси»!")
    print("💡 Правила:")
    print("  1. Я назову русское слово.")
    print("  2. Переведите его на английский и произнесите перевод в микрофон.")
    print("  3. Три ошибки — игра окончена!")
    print("  4. После ошибки можно попробовать ещё раз.")
    print("----------------------------------------")

    # Русский словарь (только исходные слова)
    words_by_level = {
        "easy": ["кот", "собака", "яблоко", "молоко", "солнце"],
        "medium": ["банан", "школа", "друг", "окно", "жёлтый"],
        "hard": ["технология", "университет", "информация", "произношение", "воображение"]
    }

    # Настройка голосового движка
    engine = setup_tts()

    # Выбор уровня сложности
    while True:
        level = input("Выберите уровень сложности (easy/medium/hard): ").strip().lower()
        if level in words_by_level:
            break
        else:
            print("❌ Неверный уровень. Попробуйте снова.")
            speak("Неверный уровень. Попробуйте снова.", engine, 'ru')

    score = 0
    errors = 0

    print(f"\n✅ Вы выбрали уровень: {level}. Начнём!\n")
    speak(f"Вы выбрали уровень {level}. Начнём игру!", engine, 'ru')

    while errors < 3:
        # Выбираем случайное русское слово
        russian_word = random.choice(words_by_level[level])
        
        # Получаем автоматический перевод
        english_word = get_translation(russian_word)
        if not english_word:
            print("❌ Не удалось получить перевод. Пропускаем слово.")
            continue

        print(f"🔊 Русское слово: {russian_word}")
        
        
        # Озвучиваем задание
        speak(
            f"Translate: {russian_word}. Say the English word: {english_word}.",
            engine,
            'en'
        )

        attempts = 2  # 2 попытки на слово
        while attempts > 0:
            # Распознаём английскую речь
            recognized = recognize_speech()

            if recognized is None:
                attempts -= 1
                if attempts > 0:
                    print(f"❌ Попытка не засчитана. Осталось попыток: {attempts}")
                    speak("Try again!", engine, 'en')
                else:
                    errors += 1
                    print(f"❌ Все попытки исчерпаны. Ошибка №{errors}. Осталось: {3 - errors}")
                    speak(f"The correct word is {english_word}. That's a mistake.", engine, 'en')
                continue

            # Гибкое сравнение (учитываем возможные ошибки распознавания)
            if (english_word in recognized or
                recognized in english_word or
                abs(len(recognized) - len(english_word)) <= 2 and
                sum(1 for a, b in zip(recognized, english_word) if a == b) > len(english_word) // 2):

                score += 1
                print(f"✅ Правильно! Ваш счёт: {score}")
                speak("Correct! Well done!", engine, 'en')
                break
            else:
                attempts -= 1
                if attempts > 0:
                    print(f"❌ Неправильно! Вы сказали: '{recognized}'. Попробуйте ещё раз.")
                    speak("Not quite. Try again!", engine, 'en')
                else:
                    errors += 1
                    print(f"❌ Неправильно! Вы сказали: '{recognized}'. Правильное слово: '{english_word}'.")
                    print(f"❌ Ошибка №{errors}. Осталось: {3 - errors}")
                    speak(f"The correct word is {english_word}. That's a mistake.", engine, 'en')

        print("-! * 50")

    print("\n🛑 Игра окончена!")
    speak("Game over!", engine, 'en')
    print(f"Ваш итоговый счёт: {score}")
    speak(f"Your final score is {score}", engine, 'en')
    print("Спасибо за игру! 👋")
    speak("Thank you for playing!", engine, 'en')

# Запуск игры
if __name__ == "__main__":
    play_game()
