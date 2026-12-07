import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="SKILLMATE AI — демо", page_icon="🥐")

st.title("SKILLMATE AI — учебный прототип")
st.caption("Демонстрационная версия. Ответы ИИ нужно сверять с источником и наставником.")

try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    st.error("Не найден ключ. Проверьте файл .streamlit/secrets.toml")
    st.stop()

# Необязательный пароль доступа (для публичной ссылки). Если APP_PASSWORD
# не задан в secrets, сайт открыт без пароля.
try:
    app_password = st.secrets["APP_PASSWORD"]
except Exception:
    app_password = None

if app_password:
    entered = st.text_input("Пароль доступа", type="password")
    if entered != app_password:
        if entered:
            st.error("Неверный пароль")
        st.stop()

source_name = st.text_input("Название источника", "Учебный пример — неофициальное задание")
source_page = st.text_input("Страница или раздел", "Раздел 1")
source_text = st.text_area(
    "Вставьте короткий фрагмент задания",
    height=180,
    placeholder="Вставьте текст, который разрешено использовать. Не добавляйте личные данные или закрытое задание.",
)
question = st.text_input(
    "Что хотите узнать?",
    placeholder="Например: какие требования указаны в этом фрагменте?",
)

if st.button("Получить объяснение", type="primary"):
    if not source_text.strip() or not question.strip():
        st.warning("Заполните фрагмент задания и вопрос.")
    else:
        prompt = f"""Ты учебный помощник SKILLMATE AI. Отвечай на русском языке.
Используй только текст источника ниже. Не придумывай отсутствующие требования, цифры, оценки или параметры.
Если ответа нет в тексте, прямо скажи: «В предоставленном фрагменте этого нет».
Отделяй точные требования источника от своего объяснения. Не выдавай ответ за экспертную проверку.

Источник: {source_name}, {source_page}

Текст источника:
{source_text}

Вопрос пользователя: {question}
"""
        # Ждём ответ не дольше 30 секунд и без бесконечных повторов.
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=30000,
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )
        answer = None
        errors = []

        # Основная модель и две запасные (у бесплатного уровня есть дневные лимиты)
        models = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.6-flash"]

        with st.spinner("Запрос к ИИ… до 30 секунд"):
            for model_name in models:
                try:
                    result = client.interactions.create(
                        model=model_name,
                        input=prompt,
                        store=False,
                    )
                    answer = result.output_text
                    if answer:
                        break
                except Exception as e:
                    errors.append(f"{model_name}: {str(e)[:400]}")

        if answer:
            st.subheader("Ответ для тренировки")
            st.write(answer)
            st.caption(
                f"Проверьте по источнику: {source_name}, {source_page}. "
                "Ответ ИИ не является официальной оценкой."
            )
        else:
            st.error("Запрос не прошёл. Проверьте интернет, ключ API и бесплатную квоту.")
            for err in errors:
                st.code(err)

st.divider()
st.caption(
    "Для учебной демонстрации. Не использовать для закрытых заданий, личных данных "
    "или опасных инструкций без проверки наставником."
)
