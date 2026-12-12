import json
import os
import re
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from openai import OpenAI
from pyvis.network import Network

load_dotenv()

st.set_page_config(page_title="Mythos Engine — AI Архитектор Вселенных", layout="centered")
st.title("Mythos Engine: Поиск архетипов и связей")
st.write("Введите идею персонажа, фракции или конфликта, чтобы построить карту прототипов и сгенерировать лор.")


def get_ai_client():
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://vsegpt.ru")
    if not api_key:
        return None
    return OpenAI(api_key=api_key, base_url=base_url)

client = get_ai_client()
MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-4o-mini")
with open("knowledge_base.json", "r", encoding="utf-8") as f:
    data = json.load(f)

def get_stems(text):
    words = re.findall(r"[а-яёa-z0-9]+", text.lower())
    return {w[:5] if len(w) > 5 else w for w in words if len(w) > 2}

if "best_match" not in st.session_state:
    st.session_state.best_match = None
if "last_query" not in st.session_state:
    st.session_state.last_query = ""
if "generated_story" not in st.session_state:
    st.session_state.generated_story = ""

query = st.text_input(
    "Опишите вашу идею:",
    placeholder="Например: Рыцарь, который скрывает свое происхождение и боится власти..."
)

if st.button("Построить граф связей") and query:
    query_stems = get_stems(query)
    scored = []
    for item in data:
        full_text = f"{item['concept']} {item['root']} {item['adaptation']} {item['mechanics']}"
        item_stems = get_stems(full_text)
        score = len(query_stems & item_stems)
        scored.append((score, item))


    scored.sort(key=lambda x: x[0], reverse=True)
    st.session_state.best_match = scored[0][1]
    st.session_state.last_query = query
    st.session_state.generated_story = ""

if st.session_state.best_match:
    best_match = st.session_state.best_match
    active_query = st.session_state.last_query

    st.subheader("Найденный архетип:")
    with st.expander(f"Архетип: {best_match['concept']}", expanded=True):
        st.markdown(f"**Исторический / мифологический корень:** {best_match['root']}")
        st.markdown(f"**Реализация в поп-культуре:** {best_match['adaptation']}")
        st.markdown(f"**Драматургическая механика:** {best_match['mechanics']}")

    st.subheader("Интерактивный граф связей вселенной:")
    net = Network(height="400px", width="100%", bgcolor="#0e1117", font_color="white")
    
    net.add_node("user", label="Ваша идея", color="#ff4b4b", size=25, title=active_query)
    net.add_node("concept", label=best_match["concept"], color="#ffa421", size=22)
    net.add_node("root", label="Исторический корень", color="#00c0f2", size=18, title=best_match["root"])
    net.add_node("pop", label="Поп-культура", color="#00d26a", size=18, title=best_match["adaptation"])
    net.add_node("mech", label="Конфликт", color="#a366ff", size=18, title=best_match["mechanics"])

    net.add_edge("user", "concept", label="архетип")
    net.add_edge("concept", "root", label="основано на")
    net.add_edge("concept", "pop", label="воплощено в")
    net.add_edge("concept", "mech", label="движок сюжета")

    net.save_graph("graph.html")
    with open("graph.html", "r", encoding="utf-8") as f:
        html_code = f.read()
    components.html(html_code, height=420)

    st.divider()
    st.subheader("AI-генератор лора и сюжетной завязки")
    
    genre = st.selectbox(
        "Выберите тон или жанр вселенной:",
        ["Темное фэнтези", "Научная фантастика / Киберпанк", "Классическая мифология", "Постапокалипсис", "Мистический триллер"]
    )

    if st.button("Сгенерировать историю "):
        if not client:
            st.error("API-ключ не найден. Проверьте, что файл .env создан и содержит OPENAI_API_KEY.")
        else:
            with st.spinner("Архитектор вселенных плетет сюжет..."):
                system_prompt = (
                    "Ты — профессиональный сценарист, нарративный дизайнер и архитектор миров (Mythos Engine). "
                    "Твоя задача — объединить идею пользователя с найденным мифологическим архетипом и драматургической механикой. "
                    "Пиши образным, живым русским языком, избегай сухих клише. Структурируй ответ строго по разделам:\n"
                    "1. **Концепция и имя** (яркое имя/название и суть)\n"
                    "2. **Мифологический подтекст** (как древний корень преломляется в новом сеттинге)\n"
                    "3. **Внутренний конфликт и слабость**\n"
                    "4. **Сюжетная завязка** (готовая атмосферная сцена для старта истории)."
                )
                user_prompt = (
                    f"Жанр вселенной: {genre}\n"
                    f"Идея пользователя: {active_query}\n"
                    f"Найденный архетип: {best_match['concept']}\n"
                    f"Исторический корень: {best_match['root']}\n"
                    f"Драматургическая механика: {best_match['mechanics']}"
                )
                try:
                    response = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=0.8,
                        max_tokens=300
                    )
                    st.session_state.generated_story = response.choices[0].message.content
                except Exception as e:
                    st.error(f"Ошибка при обращении к API VseGPT: {e}")

    if st.session_state.generated_story:
        st.markdown(st.session_state.generated_story)
