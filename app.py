import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="نظام الصيانة الوقائية للمعدات الثقيلة", layout="wide")

st.markdown(
    """
    <style>
    .main {direction: rtl; text-align: right;}
    h1, h2, h3, p, div {text-align: right;}
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🚜 لوحة التحكم الذكية للصيانة الوقائية وإدارة الأساطيل")
st.markdown("متابعة ساعات التشغيل، التنبيهات الاستباقية، وجدولة الصيانة الدورية للمعدات الثقيلة.")

# بيانات افتراضية احترافية جاهزة للعرض الفوري
default_data = pd.DataFrame({
    "رقم المعدة": ["CAT-950GC-01", "CAT-950GC-02", "GRD-140K-01", "GRD-140K-02", "EXC-320D-01", "DOZ-D8R-01"],
    "نوع المعدة": ["Wheel Loader", "Wheel Loader", "Motor Grader", "Motor Grader", "Excavator", "Bulldozer"],
    "الموديل": ["Cat 950GC", "Cat 950GC", "Cat 140K", "Cat 140K", "Cat 320D", "Cat D8R"],
    "ساعات التشغيل الحالية": [4980, 3120, 6240, 2800, 5510, 7020],
    "ساعات الصيانة القادمة": [5000, 3250, 6250, 3000, 5500, 7250],
})

st.sidebar.header("📂 رفع بيانات الأسطول")
uploaded_file = st.sidebar.file_uploader("ارفع ملف Excel أو CSV لأسطولك", type=["xlsx", "xls", "csv"])

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        df.columns = df.columns.str.strip()
        st.sidebar.success("تم تحميل ملف الأسطول بنجاح!")
    except Exception as e:
        st.sidebar.error(f"تعذر قراءة الملف: {e}")
        df = default_data.copy()
else:
    df = default_data.copy()
    st.info("💡 يتم حالياً عرض بيانات تجريبية لأسطول افتراضي. يمكنك رفع ملف Excel الخاص بشركتك من القائمة الجانبية.")

# توحيد أسماء الأعمدة تلقائياً لتجنب أي KeyError
col_mapping = {
    "Equipment_ID": "رقم المعدة",
    "Type": "نوع المعدة",
    "Model": "الموديل",
    "Current_Hours": "ساعات التشغيل الحالية",
    "Next_Service_Hours": "ساعات الصيانة القادمة"
}
df.rename(columns=col_mapping, inplace=True)

# حساب الساعات المتبقية وحالة المعدة بأمان
if "ساعات الصيانة القادمة" in df.columns and "ساعات التشغيل الحالية" in df.columns:
    df["الساعات المتبقية"] = df["ساعات الصيانة القادمة"] - df["ساعات التشغيل الحالية"]
elif "Last_Service_Hours" in df.columns and "Service_Interval" in df.columns and "ساعات التشغيل الحالية" in df.columns:
    df["ساعات الصيانة القادمة"] = df["Last_Service_Hours"] + df["Service_Interval"]
    df["الساعات المتبقية"] = df["ساعات الصيانة القادمة"] - df["ساعات التشغيل الحالية"]
else:
    st.warning("⚠️ تأكد من وجود أعمدة (ساعات التشغيل الحالية) و (ساعات الصيانة القادمة) في الملف المرفوع. يتم عرض البيانات الافتراضية الآن.")
    df = default_data.copy()
    df["الساعات المتبقية"] = df["ساعات الصيانة القادمة"] - df["ساعات التشغيل الحالية"]

def get_status(hours_left):
    if hours_left <= 0:
        return "🔴 متأخر عن الصيانة"
    elif hours_left <= 50:
        return "🟡 قرب موعد الصيانة"
    else:
        return "🟢 نشط / سليم"

df["حالة الصيانة"] = df["الساعات المتبقية"].apply(get_status)

# بطاقات المؤشرات الرئيسية (KPIs)
col1, col2, col3, col4 = st.columns(4)
col1.metric("إجمالي المعدات", len(df))
col2.metric("🟢 معدات جاهزة", len(df[df["الساعات المتبقية"] > 50]))
col3.metric("🟡 قرب الصيانة (≤ 50 ساعة)", len(df[(df["الساعات المتبقية"] > 0) & (df["الساعات المتبقية"] <= 50)]))
col4.metric("🔴 متأخرة عن الصيانة", len(df[df["الساعات المتبقية"] <= 0]))

st.markdown("---")

# الرسم البياني والجدول
c1, c2 = st.columns([1, 1.3])

with c1:
    st.subheader("📊 الساعات المتبقية لكل معدة")
    fig = px.bar(
        df,
        x="رقم المعدة" if "رقم المعدة" in df.columns else df.columns[0],
        y="الساعات المتبقية",
        color="حالة الصيانة",
        color_discrete_map={
            "🟢 نشط / سليم": "#22C55E",
            "🟡 قرب موعد الصيانة": "#EAB308",
            "🔴 متأخر عن الصيانة": "#EF4444"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("📋 سجل حالة الأسطول التفصيلي")
    st.dataframe(df, use_container_width=True)

# بطاقة التواصل وحقوق التطوير
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; padding: 15px; background-color: #1E293B; border-radius: 10px; color: #F8FAFC;'>
        <h4 style='margin: 0; color: #38BDF8; text-align: center;'>تطوير وإشراف: م. علي أحمد الزبيدي</h4>
        <p style='margin: 5px 0; font-size: 14px; text-align: center;'>هندسة المشاريع وأنظمة تحليل بيانات الصيانة الوقائية للمعدات الثقيلة</p>
        <p style='margin: 0; font-size: 15px; font-weight: bold; text-align: center;'>للطلب وتخصيص نسخة لأسطولكم (واتساب / اتصال): 0506435249</p>
    </div>
    """,
    unsafe_allow_html=True
)
