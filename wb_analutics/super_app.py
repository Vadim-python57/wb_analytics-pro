import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import time

st.set_page_config(page_title="WB Analytics Pro", page_icon="🚀", layout="wide")
st.title("🚀 WB Analytics Pro: Мониторинг конкурентов")
st.markdown("Система автоматического сбора и анализа цен на Wildberries.")

@st.cache_data(ttl=3600)
def fetch_data(query):
    url = f"https://search.wb.ru/exactmatch/ru/common/v5/search?appType=1&curr=rub&dest=-1257786&query={query}&resultset=catalog&sort=popular&spp=30&suppressSpellcheck=false"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
        "Origin": "https://www.wildberries.ru",
        "Referer": "https://www.wildberries.ru/"
    }
    
    with st.spinner("Собираем данные с Wildberries..."):
        time.sleep(1)
        response = requests.get(url, headers=headers)
        
        if response.status_code == 403:
            st.warning("⚠️ Wildberries временно блокирует запросы. Включен демо-режим (данные для примера).")
            demo_data = [
                {"id": 1, "Бренд": "Sony", "Название": "Наушники Sony WH-1000XM5", "Цена": 29990, "Рейтинг": 4.9, "Отзывы": 120, "Ссылка": "#"},
                {"id": 2, "Бренд": "Apple", "Название": "AirPods Pro 2", "Цена": 24990, "Рейтинг": 4.8, "Отзывы": 350, "Ссылка": "#"},
                {"id": 3, "Бренд": "JBL", "Название": "JBL Tune 760NC", "Цена": 7990, "Рейтинг": 4.5, "Отзывы": 80, "Ссылка": "#"},
                {"id": 4, "Бренд": "Xiaomi", "Название": "Xiaomi Buds 4 Pro", "Цена": 6990, "Рейтинг": 4.3, "Отзывы": 45, "Ссылка": "#"},
                {"id": 5, "Бренд": "Marshall", "Название": "Marshall Major IV", "Цена": 15990, "Рейтинг": 4.7, "Отзывы": 60, "Ссылка": "#"},
                {"id": 6, "Бренд": "Sennheiser", "Название": "Sennheiser Momentum 4", "Цена": 34990, "Рейтинг": 4.6, "Отзывы": 30, "Ссылка": "#"},
            ]
            return pd.DataFrame(demo_data)

        if response.status_code == 200:
            data = response.json()
            products = data.get("data", {}).get("products", [])
            items = []
            for p in products[:30]:
                items.append({
                    "id": p.get("id"),
                    "Бренд": p.get("brand", "Unknown"),
                    "Название": p.get("name"),
                    "Цена": p.get("salePriceU", 0) / 100,
                    "Рейтинг": p.get("reviewRating", 0),
                    "Отзывы": p.get("feedbacks", 0),
                    "Ссылка": f"https://www.wildberries.ru/catalog/{p.get('id')}/detail.aspx"
                })
            return pd.DataFrame(items)
        else:
            st.error(f"Ошибка доступа к API WB. Код: {response.status_code}")
            return pd.DataFrame()

search_query = st.text_input("Введите товар для анализа (например, 'наушники'):", "наушники")

if st.button("🔥 Запустить анализ"):
    df = fetch_data(search_query)
    
    if not df.empty:
        col1, col2, col3 = st.columns(3)
        col1.metric("Средняя цена", f"{int(df['Цена'].mean())} ₽")
        col2.metric("Всего конкурентов", len(df))
        col3.metric("Самый дешевый", f"{int(df['Цена'].min())} ₽")
        
        st.subheader("📊 Анализ цен конкурентов")
        fig = px.bar(df, x='Бренд', y='Цена', color='Цена', text='Цена', 
                     hover_data=['Название', 'Рейтинг'],
                     color_continuous_scale='Viridis')
        fig.update_traces(texttemplate='%{text:.0f} ₽', textposition='outside')
        st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("🏆 Топ-10 самых дешевых предложений")
        top_cheap = df.sort_values(by='Цена', ascending=True).head(10)
        st.dataframe(top_cheap[['Бренд', 'Название', 'Цена', 'Рейтинг', 'Ссылка']], use_container_width=True)
        
        st.subheader("🤖 Рекомендация ИИ-Аналитика")
        cheapest = df.loc[df['Цена'].idxmin()]
        st.info(f"**Анализ:** Самый опасный конкурент — бренд **{cheapest['Бренд']}** с ценой **{cheapest['Цена']} ₽**. Рекомендуется запустить акцию или скидку, чтобы не потерять позиции.")
        
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Скачать полный Excel-отчет", csv, "wb_analytics.csv", "text/csv")
    else:
        st.warning("Ничего не найдено. Попробуйте другой запрос.")