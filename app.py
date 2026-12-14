import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="نظام إدارة الصيانة الذكي", layout="wide")

st.title("🚜 نظام التنبؤ وأتمتة الصيانة الوقائية للأساطيل")
st.markdown("ارفع ملف الإكسل اليومي لقراءات العدادات للحصول على تحليل فوري لحالة المعدات.")

def load_sample_data():
    data = {
        "رقم المعدة": ["CAT-950GC-01", "CAT-950GC-02", "GRD-140K-01", "EXC-320D-01", "BUL-D6R-01"],
        "النوع": ["شيول", "شيول", "غريدر", "حفار", "بلدوزر"],
        "ساعات التشغيل الحالية": [2480, 1950, 3020, 490, 4450],
        "ساعة الصيانة القادمة": [2500, 2000, 3000, 500, 4500],
        "متوسط التشغيل اليومي (ساعة)": [10, 8, 12, 9, 11],
        "التكلفة التقديرية للصيانة (ريال)": [4500, 2200, 6800, 1500, 8200]
    }
    return pd.DataFrame(data)

uploaded_file = st.file_uploader("اختر ملف الإكسل (Excel / CSV)", type=["xlsx", "csv"])
df = pd.read_excel(uploaded_file) if uploaded_file else load_sample_data()

df["الساعات المتبقية"] = df["ساعة الصيانة القادمة"] - df["ساعات التشغيل الحالية"]
df["الأيام المتبقية للصيانة"] = (df["الساعات المتبقية"] / df["متوسط التشغيل اليومي (ساعة)"]).round(1)

def get_status(hours):
    if hours <= 0:
        return "🔴 متأخرة (توقف فوري)"
    elif hours <= 50:
        return "🟡 حرجة (خلال أسبوع)"
    else:
        return "🟢 سليمة"

df["حالة المعدة"] = df["الساعات المتبقية"].apply(get_status)

col1, col2, col3 = st.columns(3)
col1.metric("إجمالي المعدات", len(df))
col2.metric("معدات تحتاج صيانة عاجلة", len(df[df["الساعات المتبقية"] <= 50]))
col3.metric("ميزانية الصيانة المتوقعة", f"{df[df['الساعات المتبقية'] <= 50]['التكلفة التقديرية للصيانة (ريال)'].sum():,} ريال")

st.divider()

st.subheader("📋 حالة الأسطول والتنبيهات")
st.dataframe(df, use_container_width=True)

fig = px.bar(df, x="رقم المعدة", y="الساعات المتبقية", color="حالة المعدة",
             title="الساعات المتبقية حتى موعد الصيانة الدورية القادمة",
             color_discrete_map={"🔴 متأخرة (توقف فوري)": "red", "🟡 حرجة (خلال أسبوع)": "orange", "🟢 سليمة": "green"})
st.plotly_chart(fig, use_container_width=True)
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; padding: 15px; background-color: #1E293B; border-radius: 10px; color: #F8FAFC;'>
        <h4 style='margin: 0; color: #38BDF8;'>تطوير وإشراف: م. علي أحمد الزبيدي</h4>
        <p style='margin: 5px 0; font-size: 14px;'>هندسة المشاريع وأنظمة تحليل بيانات الصيانة الوقائية للمعدات الثقيلة</p>
        <p style='margin: 0; font-size: 15px; font-weight: bold;'>للطلب وتخصيص نسخة لأسطولكم (واتساب / اتصال): 0554922595</p>
    </div>
    """,
    unsafe_allow_html=True
)
