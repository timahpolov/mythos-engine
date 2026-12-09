import json
import re
import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

st.set_page_config(page_title="Mythos Engine — AI Архитектор Вселенных", layout="centered")
st.title("Mythos Engine: Поиск архетипов и связей")
st.write("Введите идею персонажа, фракции или конфликта, чтобы построить карту прототипов.")

with open("knowledge_base.json", "r", encoding="utf-8") as f:
    data = json.load(f)

def get_stems(text):
    words = re.findall(r"[а-яёa-z0-9]+", text.lower())
    return {w[:5] if len(w) > 5 else w for w in words if len(w) > 2}

query = st.text_input("Опишите вашу идею:", placeholder="Например: Рыцарь, который скрывает свое происхождение и боится власти...")

if st.button("Построить граф связей") and query:
    query_stems = get_stems(query)
    scored = []
    for item in data:
        full_text = f"{item['concept']} {item['root']} {item['adaptation']} {item['mechanics']}"
        item_stems = get_stems(full_text)
        score = len(query_stems & item_stems)
        scored.append((score, item))
    
    scored.sort(key=lambda x: x[0], reverse=True)
    best_match = scored[0][1]
    st.subheader("Найденный архетип:")
    with st.expander(f"Архетип: {best_match['concept']}", expanded=True):
        st.markdown(f"**Исторический / мифологический корень:** {best_match['root']}")
        st.markdown(f"**Реализация в поп-культуре:** {best_match['adaptation']}")
        st.markdown(f"**Драматургическая механика:** {best_match['mechanics']}")

    st.subheader("Интерактивный граф связей вселенной:")
    net = Network(height="400px", width="100%", bgcolor="#0e1117", font_color="white")
    
    net.add_node("user", label="Ваша идея", color="#ff4b4b", size=25, title=query)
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