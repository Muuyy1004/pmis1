import streamlit as st
import numpy as np
import pandas as pd
import sqlite3
from pathlib import Path

conn = sqlite3.connect('Test1013.db')
conn.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    category TEXT,
    level TEXT,
    is_papered TEXT,
    event_date TEXT,
    notes TEXT,
    created_at TEXT
);
""")
st.set_page_config(page_title="个人信息管理系统", page_icon="🌱", layout="wide")

COLUMNS = ["id", "title", "category", "level", "is_papered", "event_date", "notes", "created_at"]

def load_data() -> pd.DataFrame:
    return pd.read_sql_query("SELECT * FROM products", conn)

def input_form(df: pd.DataFrame):
    with st.form("add_form", clear_on_submit=True):
        new = {}
        new["title"] = st.text_input("标题 *", placeholder="例如：三好学生")
        CATEGORIES = ["荣誉/称号", "教育经历", "竞赛", "证书", "成绩", "账号", "其他"]
        new["category"] = st.selectbox("类别", CATEGORIES, index=6)
        LEVEL = ["全球", "国家级", "市级", "区级", "校级", "其他"]
        new["level"] = st.selectbox("级别", LEVEL, index=5)
        new["is_papered"] = st.checkbox("是否有纸质证明", value=False)
        new["event_date"] = st.date_input("事件日期")
        new["notes"] = st.text_area("备注（可选）", placeholder="关键信息、链接等", height=100)

        submitted = st.form_submit_button("保存", type="primary", use_container_width=True)

    if submitted:
        sql = f"""
            INSERT INTO products(title, category, level, is_papered, event_date, notes, created_at)
            VALUES(
                "{new['title']}", 
                "{new['category']}", 
                "{new['level']}", 
                "{new['is_papered']}", 
                "{new['event_date']}", 
                "{new['notes']}", 
                datetime('now')
            );
        """
        conn.execute(sql)
        conn.commit()
        st.success("✅ 成功提交！")

def delete_record(record_id):
    conn.execute(f"DELETE FROM products WHERE id={record_id}")
    conn.commit()

def update_record(record_id, column, new_value):
    conn.execute(f"UPDATE products SET {column}='{new_value}' WHERE id={record_id}")
    conn.commit()

st.title("🌱 个人信息管理系统（PMIS）")
st.caption("用于收集、管理个人信息，如荣誉、竞赛、证书、成绩等。")

st.subheader("📥 新建记录")
df = load_data()
input_form(df)

st.markdown("---")
st.subheader("🧹 管理现有数据")

delete_id = st.number_input("输入要删除的ID：", min_value=1, step=1)
if st.button("删除记录"):
    delete_record(delete_id)
    st.success(f"已删除 ID={delete_id} 的记录。")

st.write("✏️ 更新记录：")
update_id = st.number_input("输入要更新的ID：", min_value=1, step=1, key="update_id")
column = st.selectbox("选择要更新的字段", ["title", "category", "level", "is_papered", "event_date", "notes"], key="update_col")
new_value = st.text_input("输入新的值", key="update_val")
if st.button("更新记录"):
    update_record(update_id, column, new_value)
    st.success(f"✅ 已更新 ID={update_id} 的字段 {column}。")

st.subheader("📋 当前数据")
df = load_data()
st.dataframe(df, use_container_width=True)
