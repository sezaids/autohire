import streamlit as st
import pandas as pd
from processor import extract_text_from_pdf
from ai_engine import screen_candidate, generate_interview_questions, generate_honesty_report
from datetime import datetime
import random
from docx import Document

st.set_page_config(page_title="AutoHire Pro AI", layout="wide")
st.markdown("""
    <style>
    .metric-card { background-color: #f8f9fa; padding: 20px; border-radius: 12px; border-left: 6px solid #007bff; text-align: center; margin-bottom: 20px; }
    .chat-bubble { background-color: #f1f3f5; padding: 15px; border-radius: 15px; border-left: 5px solid #007bff; margin-bottom: 15px; }
    .info-tag {
        display: inline-flex !important;
        align-items: center !important;
        background-color: #e7f3ff !important;
        padding: 6px 14px !important;
        border-radius: 50px !important;
        border: 1.5px solid #007bff !important;
        margin-right: 8px !important;
        margin-bottom: 8px !important;
        white-space: nowrap !important;
        
        color: #007bff !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;
        font-family: 'Source Sans Pro', sans-serif !important;
    }

    .info-tag * {
        color: inherit !important;
        font-size: inherit !important;
        font-weight: inherit !important;
        background-color: transparent !important;
        display: inline !important;
    }
    div.stButton > button { 
        background-color: #007bff !important; 
        color: white !important; 
        font-weight: bold; 
        width: 100% !important; 
        border-radius: 8px;
    }
    div[data-baseweb="input"] input::placeholder {
        color: #888888 !important;
        font-size: 0.8rem !important;
        font-weight: 400 !important;
        opacity: 0.8 !important;
    }
    </style>
""", unsafe_allow_html=True)

# State Management
if 'jobs_df' not in st.session_state:
    st.session_state.jobs_df = pd.DataFrame({
        "Position": ["Senior Software Engineer (AI/ML Focus)", "Senior Medical Officer"],
        "Location": ["Gojra, Pakistan", "Dhaka, Bangladesh"],
        "Type": ["Full-time", "Full-time"],
        "Salary": ["3000 - 5000", "4000 - 5500"],
        "Requirements": [
            "Minimum 3 years of professional experience in software development. Strong command over Java, Python, and C++. Expertise in Artificial Intelligence (AI), Machine Learning (ML), and Deep Learning (DL) frameworks is mandatory.",
            "Valid MBBS degree with clinical residency experience. Must be capable of handling emergency cases, patient diagnosis, and possess a valid medical license."
        ]
    })

if 'step' not in st.session_state: st.session_state.step = "screening"
if 'screening_results' not in st.session_state: st.session_state.screening_results = {}
if 'current_question' not in st.session_state: st.session_state.current_question = ""
if 'selected_job_reqs' not in st.session_state: st.session_state.selected_job_reqs = ""

# Navigation
user_role = st.sidebar.radio("Navigation", ["Manager View", "Applicant View"])

if st.sidebar.button("Reset Session"):
    st.session_state.step = "screening"
    st.session_state.screening_results = {}
    st.rerun()

st.title("🏛️ AutoHire Portal")
st.divider()

# --- MANAGER VIEW ---
if user_role == "Manager View":
    st.subheader("📊 Unified Manager Dashboard")
    tab1, tab2 = st.tabs(["🎯 Recruitment Overview", "📦 Asset Management"])

    with tab1:
        c1, c2, c3 = st.columns(3)
        c1.markdown(f'<div class="metric-card">Active Jobs<br><h2>{len(st.session_state.jobs_df)}</h2></div>', unsafe_allow_html=True)
        c2.markdown('<div class="metric-card">Hired<br><h2>0</h2></div>', unsafe_allow_html=True)
        c3.markdown('<div class="metric-card" style="border-left-color: #28a745;">Total Apps<br><h2>0</h2></div>', unsafe_allow_html=True)

        with st.expander("➕ Post a New Job Listing"):
            with st.form("add_job_form", clear_on_submit=True):
                f1, f2 = st.columns(2)
                p_pos = f1.text_input("Job Position", placeholder="e.g. AI Engineer")
                p_loc = f2.text_input("Location", placeholder="e.g. Remote")
                p_type = f1.selectbox("Job Type", ["Full-time", "Part-time", "Remote"])
                p_sal = f2.text_input("Salary Range", placeholder="e.g. 2000 - 3000")
                p_req = st.text_area("Requirements")
                
                if st.form_submit_button("Publish"):
                    if p_pos and p_req:
                        new_job = pd.DataFrame({"Position": [p_pos], "Location": [p_loc], "Type": [p_type], "Salary": [p_sal], "Requirements": [p_req]})
                        st.session_state.jobs_df = pd.concat([st.session_state.jobs_df, new_job], ignore_index=True)
                        st.success("Posted!")
                        st.rerun()

        st.dataframe(st.session_state.jobs_df, use_container_width=True)

    with tab2:

        if 'asset_requests' not in st.session_state or len(st.session_state.asset_requests) == 0:
            st.session_state.asset_requests = [
                {"Item": "MacBook Pro", "Type": "Hardware", "Qty": 1, "Status": "Pending", "Date": "2026-02-05"},
                {"Item": "Office 365", "Type": "Software", "Qty": 5, "Status": "Delivered", "Date": "2026-02-06"},
                {"Item": "Adobe CC", "Type": "Software", "Qty": 1, "Status": "Declined", "Date": "2026-02-07"},
                {"Item": "JetBrains IDE License", "Type": "Software", "Qty": 1, "Status": "In Process", "Date": "2026-02-05"},
                {"Item": "Logitech MX Master 3S", "Type": "Hardware", "Qty": 1, "Status": "In Process", "Date": "2026-02-06"}
            ]

        p = len([r for r in st.session_state.asset_requests if r['Status'] == "Pending"])
        dl = len([r for r in st.session_state.asset_requests if r['Status'] == "Delivered"])
        ip = len([r for r in st.session_state.asset_requests if r['Status'] == "In Process"])
        dc = len([r for r in st.session_state.asset_requests if r['Status'] == "Declined"])

        m1, m2, m3, m4 = st.columns(4)
        m1.markdown(f'<div class="metric-card">Pending<br><h2>{p}</h2></div>', unsafe_allow_html=True)
        m2.markdown(f'<div class="metric-card" style="border-left-color: #28a745;">Delivered<br><h2>{dl}</h2></div>', unsafe_allow_html=True)
        m3.markdown(f'<div class="metric-card" style="border-left-color: #ffc107;">In Process<br><h2>{ip}</h2></div>', unsafe_allow_html=True)
        m4.markdown(f'<div class="metric-card" style="border-left-color: #dc3545;">Declined<br><h2>{dc}</h2></div>', unsafe_allow_html=True)

        with st.expander("➕ Add New Asset Request"):
            with st.form("manual_add", clear_on_submit=True):
                c1, c2, c3 = st.columns(3)
                n_item = c1.text_input("Asset Name")
                n_type = c2.selectbox("Category", ["Hardware", "Software"])
                n_qty = c3.number_input("Quantity", min_value=1, value=1)
                
                if st.form_submit_button("Submit Request"):
                    if n_item:
                        today = datetime.now().strftime("%Y-%m-%d")
                        st.session_state.asset_requests.append({
                            "Item": n_item, "Type": n_type, "Qty": n_qty, 
                            "Status": "Pending", "Date": today
                        })
                        st.rerun()

        st.divider()
        st.write("### 📂 Filter Assets")
        f_col1, f_col2 = st.columns(2)
        status_filter = f_col1.multiselect("Filter by Status", ["Pending", "Delivered", "In Process", "Declined"], default=["Pending", "Delivered", "In Process", "Declined"])
        search_filter = f_col2.text_input("Search Asset Name", placeholder="e.g. MacBook")

        filtered_list = [r for r in st.session_state.asset_requests 
                         if r['Status'] in status_filter and search_filter.lower() in r['Item'].lower()]

        for idx, req in enumerate(filtered_list):
            with st.container(border=True):
                r1, r2, r3, r4 = st.columns([2, 1, 1, 1.5])
                r1.write(f"**{req['Item']}** (Requested on: {req['Date']})")
                r2.write(f"📁 {req['Type']}")
                r3.write(f"Qty: {req['Qty']}")
                color = {"Pending": "🟠", "Delivered": "🟢", "In Process": "🟡", "Declined": "🔴"}
                r4.write(f"{color.get(req['Status'], '⚪')} {req['Status']}")

# --- APPLICANT VIEW ---
else:
    if st.session_state.step == "live_interview":
        st.subheader(f"🎙️ AI Technical Interview: {st.session_state.current_job}")
        st.info(st.session_state.interview_questions)
        st.divider()
        ans_text = st.text_area("Apne answers yahan likhein...", height=300)
        
        if st.button("Submit Interview & Generate Report"):
            if ans_text.strip():
                st.session_state.final_answers = ans_text
                st.session_state.step = "final_report"
                st.rerun()
            else:
                st.warning("Please provide answers.")
        if st.button("Cancel & Go Back"):
            st.session_state.step = "screening"
            st.rerun()

    elif st.session_state.step == "final_report":
        st.title("📄 AI Hiring Decision & Honesty Report")
        with st.spinner("Analyzing..."):
            report_text = generate_honesty_report(st.session_state.resume_text, st.session_state.final_answers)
        
        lines = report_text.split('\n')
        h_score = 0
        try:
            h_text = next((l.split(":")[1] for l in lines if "CONSISTENCY_SCORE" in l.upper()), "0")
            h_score = int(''.join(filter(str.isdigit, h_text)))
        except: h_score = 0

        r_match = 0
        if st.session_state.current_job in st.session_state.screening_results:
            scr_text = st.session_state.screening_results[st.session_state.current_job]["res"]
            try:
                r_text = next((l.split(":")[1] for l in scr_text.split('\n') if "SCORE" in l.upper()), "0")
                r_match = int(''.join(filter(str.isdigit, r_text)))
            except: r_match = 0

        is_hired = "HIRED" in report_text.upper() or "RECOMMENDED" in report_text.upper()
        raw_verdict = next((l.split(":")[1] for l in lines if "FINAL_VERDICT" in l.upper()), "Undecided")
        raw_reason = next((l.split(":")[1] for l in lines if "REASON" in l.upper()), "Analysis complete.")

        c1, c2, c3 = st.columns(3)
        with c1: st.markdown(f'<div class="metric-card" style="border-left-color:{"#28a745" if r_match>=75 else "#dc3545"}">Match<br><h1>{r_match}%</h1></div>', unsafe_allow_html=True)
        with c2: st.markdown(f'<div class="metric-card" style="border-left-color:{"#28a745" if h_score>=70 else "#dc3545"}">Honesty<br><h1>{h_score}%</h1></div>', unsafe_allow_html=True)
        with c3: st.markdown(f'<div class="metric-card" style="border-left-color:{"#28a745" if is_hired else "#dc3545"}">Verdict<br><h3>{raw_verdict.strip()}</h3></div>', unsafe_allow_html=True)

        if is_hired:
            st.divider()
            st.subheader("📩 Official Documents (Hiring Package)")
            
            today = datetime.now()
            emp_name = "Zaid Sohail"
            job_title = st.session_state.current_job
            final_wage = "5000" if r_match >= 85 else "4000"
            work_mode = "Virtual" if "remote" in job_title.lower() else "In-person"
            comp_addr = "ABC Colony, Gojra, Punjab, Pakistan"

            def get_ai_responsibilities(title):
                title_lower = title.lower()
                if "software" in title_lower or "engineer" in title_lower or "ai" in title_lower:
                    return [
                        "1. Design and optimize high-performance software architectures and AI models.",
                        "2. Implement automated testing and continuous integration (CI/CD) pipelines.",
                        "3. Collaborate on technical documentation and version control via GitHub."
                    ]
                return [
                    f"1. Execute primary duties associated with the {title} role effectively.",
                    "2. Maintain professional standards and ensure data confidentiality.",
                    "3. Facilitate team communication and report technical progress."
                ]

            resp_pts = get_ai_responsibilities(job_title)
            three_responsibilities = "\n".join(resp_pts[:3])
            main_goal = f"lead the technical and operational goals of the {job_title} department"

            col_docs1, col_docs2 = st.columns(2)

            with col_docs1:
                if st.button("📄 Generate Offer Letter"):
                    try:
                        
                        doc = Document("offer_letters.docx")
                        
                        today = datetime.now()
                        emp_name = "Zaid Sohail"
                        job_title = st.session_state.current_job
                        final_wage = "5000" if r_match >= 85 else "4000"
                        work_mode = "Virtual" if "remote" in job_title.lower() else "In-person"
                        comp_addr = "ABC Colony, Gojra, Punjab, Pakistan"

                        offer_map = {
                            "[Position Title]": job_title,
                            "[position title]": job_title,
                            "[Employee’s first and last name]": emp_name,
                            "[Employee's first and last name]": emp_name,
                            "[Employee number]": f"EMP-{random.randint(100, 999)}",
                            
                            "[Start Date]": today.strftime("%B %d, %Y"),
                            "[hours]": "40",
                            "[details]": "Monday to Friday (9:00 AM - 5:00 PM)",
                            "[in-person/hybrid/virtual]": work_mode,
                            "[address]": comp_addr,
                            
                            "[wage amount]": final_wage,
                            "[number of hours]": "120",
                            
                            "[supervisor’s first name]": "Kamran",
                            "[supervisor’s job title]": "Technical Lead",
                            "[email]": "hr@neuralknights.ai",
                            "[phone number]": "+92 300 1234567",
                            
                            "[Your first and last name]": "Sarah Ahmed",
                            "[Your job title]": "Hiring Manager",
                            "[Your colleague’s first and last name]": "Kamran Ashraf",
                            "[Your colleague’s job title]": "Technical Lead",
                            
                            "[Your first and last name]": "Sarah Ahmed",
                            "[Your job title]": "Hiring Manager",
                            "[Your colleague’s first and last name]": "Kamran Ashraf",
                            "[Your colleague’s job title]": "Technical Lead",
                            
                            "Contract Agreement": "Contract Agreement (Confirmed)",
                            "I, the undersigned Employee, confirm that I have read this agreement and that I consent to its terms.": 
                                f"I, {emp_name}, confirm that I have read this agreement and that I consent to its terms.",
                            "Employee Name: ________________________________": f"Employee Name: {emp_name}",
                            "Date: ________________________": f"Date: {today.strftime('%d %B, %Y')}",
                            
                            "Witness Name: ________________________________": "Witness Name: Kamran Ashraf",
                            "Witness Signature: ____________________________": "Witness Signature: Digitally Verified",
                        }
                        
                        for p in doc.paragraphs:
                            for k, v in offer_map.items():
                                if k in p.text:
                                    p.text = p.text.replace(k, str(v))
                                    
                        file_offer = f"Offer_Letter_{emp_name.replace(' ', '_')}.docx"
                        doc.save(file_offer)
                        with open(file_offer, "rb") as f:
                            st.download_button("📥 Download Final Offer Letter", f, file_name=file_offer)
                            
                    except Exception as e:
                        st.error(f"Offer Letter Error: {e}")

            with col_docs2:
                if st.button("📜 Generate Final Contract"):
                    try:
                        contract = Document("agreement_contract.docx")
                        contract_map = {
                            "[……]": today.strftime("%d"), 
                            "day……": f"day {today.strftime('%d')}",
                            "[ …………….]": today.strftime("%B"), 
                            "month…...": f"month {today.strftime('%B')}",
                            "[………………]": today.strftime("%Y"), 
                            "year": today.strftime("%Y"),
                            "[………………………………………………………] ": emp_name,

                            'Zaid Sohail(hereinafter referred to as "the Employer")': 'Neural Knights (Pvt) Ltd(hereinafter referred to as "the Employer")',
                            'Zaid Sohail(hereinafter referred to as "the Employee")': f'{emp_name}(hereinafter referred to as "the Employee")',
                            "[ …………….]": today.strftime("%B"),
                            "2026 2026": today.strftime("%Y"),
                            "a. to the Employee: [address]": f"a. to the Employee: {comp_addr}",
                            "b. to the Employer: [address]": f"b. to the Employer: {comp_addr}",
                            "$[Salary Amount]": f"${final_wage}", 
                            "capacity of []": f"capacity of {job_title}",
                            "responsible to …………………………….": f"responsible to {main_goal}",
                            "i. ii. iii. iv. v. vi.": three_responsibilities,
                            "_______________________": job_title,
                            "Minimum ( ) days": "Minimum (10) days",
                            "Casual ()": "Casual (10 days)",
                            "Annual Leave ()": "Annual Leave (15 days)",
                            "(____ %)": "(10%)",
                            "completion of ( )": "completion of (01)",
                            "number of 2026s": "number of years",
                            "Neural Knights (Pvt) Ltd (hereinafter referred to as \"the Employee\")": f"{emp_name} (hereinafter referred to as \"the Employee\")",
                            "[………………………………………………………] ": emp_name,
                            "[ …………….]": today.strftime("%B"), 
                            "2026 2026": today.strftime("%Y"),
                            "a. to the Employee: [address]": f"a. to the Employee: {comp_addr}",
                            "b. to the Employer: [address]": f"b. to the Employer: {comp_addr}",
                            
                            "[Company Name]": "Neural Knights (Pvt) Ltd",
                            "[employee name]": emp_name,
                            "[random Id]": f"NK-{random.randint(100000, 999999)}",
                            
                            "[random name]": "Kamran Ashraf", 
                            "[random id]": f"ID-{today.microsecond}",
                            "Name : …………………..": "Name : Sarah Ahmed",
                            "ID No : ................................": f"NK-{random.randint(1111, 8888)}"
                        }
                        
                        for p in contract.paragraphs:
                            for k, v in contract_map.items():
                                if k in p.text: p.text = p.text.replace(k, str(v))
                        for table in contract.tables:
                            for row in table.rows:
                                for cell in row.cells:
                                    for k, v in contract_map.items():
                                        if k in cell.text: cell.text = cell.text.replace(k, str(v))

                        f_con = f"Contract_{emp_name.replace(' ','_')}.docx"
                        contract.save(f_con)
                        with open(f_con, "rb") as f: 
                            st.download_button("📥 Download Official Contract", f, file_name=f_con)
                        st.success(f"AI has generated complete document for: {job_title}")
                    except Exception as e: st.error(f"Contract Error: {e}")

        st.markdown(f'<div style="background-color:{"#e8f5e9" if is_hired else "#ffebee"}; padding:20px; border-radius:10px; border:1px solid {"#28a745" if is_hired else "#dc3545"}"><h4>📝 Reason</h4><p>{raw_reason.strip()}</p></div>', unsafe_allow_html=True)
        if st.button("🏠 Home"):
            st.session_state.step = "screening"
            st.rerun()

    else:
        st.subheader("📢 Applicant Career Portal")
        for i in range(0, len(st.session_state.jobs_df), 2):
            cols = st.columns(2)
            for j in range(2):
                idx = i + j
                if idx < len(st.session_state.jobs_df):
                    job = st.session_state.jobs_df.iloc[idx]

                    raw_val = str(job["Salary"]).replace("$", "").strip()

                    raw_val = str(job["Salary"]).replace("$", "").strip()

                    if "-" in raw_val:
                        parts = raw_val.split("-")
                        clean_salary = "&#36;" + parts[0].strip() + " - &#36;" + parts[1].strip()
                    else:
                        clean_salary = "&#36;" + raw_val
                    
                    with cols[j]:
                        with st.container(border=True):
                            st.markdown(f"### {job['Position']}")
                            st.markdown(f'<span class="info-tag">📍 {job["Location"]}</span> <span class="info-tag">💰 {clean_salary}</span>', unsafe_allow_html=True)
                            st.write(f"**Requirements:** {job['Requirements']}")
                            if st.button("Apply Now", key=f"ap_{idx}"): st.toast("Applied!")

        st.divider()
        st.markdown("### 🚀 Resume Screening")
        uploaded_file = st.file_uploader("Upload Resume", type=["pdf"])
        if uploaded_file and st.button("Run Analysis"):
            st.session_state.resume_text = extract_text_from_pdf(uploaded_file)
            results = {row['Position']: {"res": screen_candidate(st.session_state.resume_text, row['Requirements']), "reqs": row['Requirements']} for _, row in st.session_state.jobs_df.iterrows()}
            st.session_state.screening_results = results

        if st.session_state.screening_results:
            for pos, data in st.session_state.screening_results.items():
                res_lines = data["res"].split('\n')
                is_qual = "STATUS: QUALIFIED" in data["res"].upper()
                score_scr = next((l.split(":")[1] for l in res_lines if "SCORE" in l.upper()), "0")
                
                with st.container(border=True):
                    c1, c2 = st.columns([4, 1])
                    with c1:
                        if is_qual: st.success(f"✅ **QUALIFIED** - {pos}")
                        else: st.error(f"❌ **DISQUALIFIED** - {pos}")
                    with c2: st.metric("Match Score", f"{score_scr.strip()}%")

                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.write("🟢 **Matched Skills:**")
                        for line in res_lines:
                            if "MATCHED" in line.upper() or "STRENGTHS" in line.upper(): st.info(line.replace("MATCHED:", "").replace("STRENGTHS:", "").strip())
                    
                    with col_b:
                        st.write("🔴 **Missing Skills:**")
                        for line in res_lines:
                            if "MISSING" in line.upper() or "GAPS" in line.upper(): st.warning(line.replace("MISSING:", "").replace("GAPS:", "").strip())

                    for line in res_lines:
                        if "REASON" in line.upper() or "VERDICT" in line.upper():
                            st.markdown(f"**📝 Verdict Reason:** {line.split(':')[-1].strip()}")

                    if is_qual:
                        if st.button("Confirm & Start Interview", key=f"in_{pos}"):
                            with st.spinner("Preparing AI Interview..."):
                                st.session_state.interview_questions = generate_interview_questions(st.session_state.resume_text, data["reqs"])
                            st.session_state.current_job, st.session_state.step = pos, "live_interview"
                            st.rerun()