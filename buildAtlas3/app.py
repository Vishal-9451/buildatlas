# TOP ME ADD KARO (imports ke baad)
from database import db
import streamlit as st
from dotenv import load_dotenv
load_dotenv()

# SESSION STATE INIT
if "user_id" not in st.session_state:
    st.session_state.user_id = f"user_{int(time.time())}"

# 🔥 UPDATED BILL SCANNER
def bill_scanner():
    st.markdown('<h2 class="main-header">🧾 AI Bill Scanner</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1,3])
    with col1:
        uploaded_file = st.file_uploader("Upload Bill", type=['jpg','png','jpeg'])
        if uploaded_file and st.button("🔍 SCAN & SAVE", type="primary"):
            with st.spinner("Processing..."):
                ocr_result = ocr_with_api(uploaded_file)
                if ocr_result['success']:
                    bill_data = extract_bill_data(ocr_result['text'])
                    
                    # 🔥 DATABASE SAVE
                    bill_id = db.add_bill(st.session_state.user_id, bill_data, ocr_result['text'])
                    
                    st.success(f"✅ Bill Saved! ID: {bill_id[:8]}")
                    st.metric("💰 Total", f"₹{bill_data['total']/1000:.0f}K")
                    st.metric("🏢 Supplier", bill_data['supplier'])
    
    # 🔥 RECENT BILLS
    st.subheader("📋 Recent Bills")
    bills_list = db.get_bills(st.session_state.user_id)
    if bills_list:
        df = pd.DataFrame(bills_list)[['supplier', 'total', 'date']]
        st.dataframe(df, use_container_width=True)

# 🔥 UPDATED LABOUR
def labour():
    user_id = st.session_state.user_id
    
    # Load today's data
    today_records = list(workers.find({
        "user_id": user_id,
        "date": datetime.now().strftime("%Y-%m-%d")
    }).sort("created_at", -1).limit(1))
    
    if today_records:
        df = pd.DataFrame(today_records[0]['workers'])
    else:
        # Default data
        df = pd.DataFrame({
            'ID': [f'W{i:03d}' for i in range(1, 152)],
            'Name': [f'Worker {i}' for i in range(1, 152)],
            'Status': ['Present']*142 + ['Half Day']*5 + ['Absent']*4,
            'Hours': [8.0]*142 + [4.0]*5 + [0.0]*4
        })
        st.session_state.workers_data = df
    
    # Your existing UI code...
    
    # 🔥 SAVE BUTTON
    if st.button("💾 SAVE ATTENDANCE", type="primary"):
        db.save_attendance(user_id, df)
        st.success("✅ Saved to database!")

# 🔥 UPDATED DASHBOARD
def dashboard():
    project = db.get_project(st.session_state.user_id)
    bills_list = db.get_bills(st.session_state.user_id, 5)
    total_spent = sum([b['total'] for b in bills_list])
    
    col1, col2, col3, col4 = st.columns(4)
    with col1: st.metric("💰 Spent", f"₹{total_spent/100000:.1f} Cr")
    with col2: st.metric("📈 Progress", f"{project['progress']}%")
    with col3: st.metric("👷 Workers", project.get('workers', 150))
    with col4: st.metric("⏰ Days Left", project['days_left'])