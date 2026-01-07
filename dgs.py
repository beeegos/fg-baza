import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import json

# --- SŁOWNIK TŁUMACZEŃ (PL, DE, ENG) ---
TRANSLATIONS = {
    "PL": {
        "login_title": "🔐 Logowanie - Fiber System",
        "user_label": "Użytkownik",
        "pass_label": "Hasło",
        "login_btn": "Zaloguj",
        "login_error": "Błędny login lub hasło",
        "logout_btn": "Wyloguj",
        "sidebar_login_info": "Zalogowano jako:",
        "sidebar_admin_warning": "Panel Administratora",
        
        # Formularz Montera
        "form_title": "🛠️ Formularz Pracy (DG)",
        "expander_data": "📍 Dane Zlecenia",
        "date_label": "Data",
        "obj_num_label": "Numer Obiektu",
        "addr_label": "Adres",
        "worker_header": "👤 Zespół i Czas Pracy",
        "worker_select_label": "Wybierz Pracownika",
        "add_worker_btn": "➕ Dodaj kolejnego pracownika",
        "remove_worker_btn": "Usuń ostatniego",
        "start_label": "Początek",
        "break_label": "Przerwa (min)",
        "end_label": "Koniec",
        
        "section_1_title": "1. Wykaz Prac (Mieszkania)",
        "lbl_we_count": "Liczba WE",
        "err_we_count": "Uzupełnij liczbę WE i przejdź dalej.",
        
        "section_2_title": "2. Zużyte Materiały",
        "section_3_title": "3. Status Zakończenia",
        
        "lbl_addr_finished": "Czy adres jest skończony?",
        "lbl_mfr_ready": "Czy MFR jest gotowa?",
        "lbl_reason": "Podaj powód (Wymagane):",
        "opt_yes": "Tak",
        "opt_no": "Nie",
        
        "save_btn": "💾 Zapisz Raport w Bazie",
        "save_success": "Raport zapisany! Zespół: {}. Wykonano Gf-TA: {}",
        "save_error": "Błąd zapisu! Sprawdź komunikaty powyżej.",
        
        "col_flat": "Mieszkanie (Nr)",
        "col_activation": "Aktywacja",
        "tech_label": "Rodzaj Technologii",
        
        # Admin Dashboard
        "dash_title": "📊 Dashboard Zarządzania",
        "tab_day": "📅 Raport Dzienny",
        "tab_month": "📈 Statystyki Miesięczne",
        "tab_emp": "👥 Pracownicy",
        "tab_db": "🗄️ Pełna Baza",
        "no_data": "Brak danych w bazie.",
        
        # Admin Employees
        "emp_header": "Zarządzanie Pracownikami",
        "add_emp_label": "Dodaj nowego pracownika (Imię i Nazwisko)",
        "add_emp_btn": "Dodaj do listy",
        "del_emp_btn": "Usuń z listy",
        "current_emp_list": "Aktualna lista pracowników:",
        "emp_added": "Dodano pracownika: {}",
        "emp_deleted": "Usunięto pracownika: {}",
        
        # Admin Metrics
        "day_summary_header": "Podsumowanie dnia - wg Teamów",
        "pick_day": "Wybierz dzień",
        "no_reports_day": "Brak raportów z tego dnia.",
        "team_header": "👷 TEAM",
        
        "lbl_tab_summary": "📌 Podsumowanie",
        "total_day_label": "∑ SUMA DNIA (Wszystkie zlecenia)",
        
        "metric_hours": "🕒 Godziny",
        "metric_we": "🏠 WE",
        "metric_gfta": "📦 Gf-TA",
        "metric_ont": "modem ONT",
        "metric_activations": "⚡ Aktywacje",
        "lbl_activated_list": "Aktywowane ONT (nr mieszkań):",
        "lbl_gfta_list": "Zamontowane Gf-TA (nr mieszkań):",
        "metric_kanal": "📏 Metalikanal 30x30",
        "metric_srv": "🖥️ Serveschrank",
        "metric_tech_used": "⚙️ Technologia",
        "details_expander": "Szczegóły raportu",
        
        "col_materials": "Zużyte Materiały",
        "col_status_addr": "Status Adres",
        "col_status_mfr": "Status MFR",
        "lbl_workers": "Pracownicy:",
        "lbl_worker_hours": "Godziny Pracy:",
        
        "month_header": "Analiza Miesięczna",
        "pick_month": "Wybierz miesiąc",
        "chart_hours": "Godziny pracy (Pracownik)",
        "chart_team": "Instalacje (Team)",
        "db_header": "Pełny zrzut bazy danych"
    },
    "DE": {
        "login_title": "🔐 Anmeldung - Fiber System",
        "user_label": "Benutzername",
        "pass_label": "Passwort",
        "login_btn": "Anmelden",
        "login_error": "Falscher Benutzername oder Passwort",
        "logout_btn": "Abmelden",
        "sidebar_login_info": "Angemeldet als:",
        "sidebar_admin_warning": "Administrator-Panel",
        
        "form_title": "🛠️ Arbeitsbericht (DG)",
        "expander_data": "📍 Auftragsdaten",
        "date_label": "Datum",
        "obj_num_label": "Objektnummer",
        "addr_label": "Adresse",
        "worker_header": "👤 Team und Arbeitszeit",
        "worker_select_label": "Mitarbeiter wählen",
        "add_worker_btn": "➕ Nächsten Mitarbeiter hinzufügen",
        "remove_worker_btn": "Letzten entfernen",
        "start_label": "Beginn",
        "break_label": "Pause (Min)",
        "end_label": "Ende",
        
        "section_1_title": "1. Wohnungsliste",
        "lbl_we_count": "Anzahl WE",
        "err_we_count": "Bitte Anzahl WE ausfüllen und fortfahren.",
        
        "section_2_title": "2. Materialverbrauch",
        "section_3_title": "3. Fertigstellungsstatus",
        
        "lbl_addr_finished": "Ist die Adresse fertig?",
        "lbl_mfr_ready": "Ist MFR fertig?",
        "lbl_reason": "Grund angeben (Erforderlich):",
        "opt_yes": "Ja",
        "opt_no": "Nein",
        
        "save_btn": "💾 Bericht Speichern",
        "save_success": "Gespeichert! Team: {}. Gf-TA installiert: {}",
        "save_error": "Fehler beim Speichern! Überprüfen Sie die Nachrichten.",
        
        "col_flat": "Wohnung (Nr)",
        "col_activation": "Aktivierung",
        "tech_label": "Technologieart",
        
        "dash_title": "📊 Management-Dashboard",
        "tab_day": "📅 Tagesbericht",
        "tab_month": "📈 Monatsstatistik",
        "tab_emp": "👥 Mitarbeiter",
        "tab_db": "🗄️ Datenbank",
        "no_data": "Keine Daten in der Datenbank.",
        
        "emp_header": "Mitarbeiterverwaltung",
        "add_emp_label": "Neuen Mitarbeiter hinzufügen",
        "add_emp_btn": "Hinzufügen",
        "del_emp_btn": "Entfernen",
        "current_emp_list": "Aktuelle Mitarbeiterliste:",
        "emp_added": "Mitarbeiter hinzugefügt: {}",
        "emp_deleted": "Mitarbeiter entfernt: {}",
        
        "day_summary_header": "Tageszusammenfassung - nach Teams",
        "pick_day": "Tag wählen",
        "no_reports_day": "Keine Berichte für diesen Tag.",
        "team_header": "👷 TEAM",
        
        "lbl_tab_summary": "📌 Zusammenfassung",
        "total_day_label": "∑ TAGES-SUMME:",

        "metric_hours": "🕒 Stunden",
        "metric_we": "🏠 WE",
        "metric_gfta": "📦 Gf-TA",
        "metric_ont": "modem ONT",
        "metric_activations": "⚡ Aktivierungen",
        "lbl_activated_list": "Aktivierte ONT (Wohnungsnr.):", 
        "lbl_gfta_list": "Installierte Gf-TA (Liste):",
        "metric_kanal": "📏 Metalikanal 30x30",
        "metric_srv": "🖥️ Serveschrank",
        "metric_tech_used": "⚙️ Technologie",
        "details_expander": "Bericht Details",
        
        "col_materials": "Materialien",
        "col_status_addr": "Status Adresse",
        "col_status_mfr": "Status MFR",
        "lbl_workers": "Mitarbeiter:",
        "lbl_worker_hours": "Arbeitszeiten:",
        
        "month_header": "Monatsanalyse",
        "pick_month": "Monat wählen",
        "chart_hours": "Arbeitsstunden (Mitarbeiter)",
        "chart_team": "Installationen (Team)",
        "db_header": "Vollständiger Datenbankauszug"
    },
    "ENG": {
        "login_title": "🔐 Login - Fiber System",
        "user_label": "Username",
        "pass_label": "Password",
        "login_btn": "Login",
        "login_error": "Invalid username or password",
        "logout_btn": "Logout",
        "sidebar_login_info": "Logged in as:",
        "sidebar_admin_warning": "Admin Panel",
        
        "form_title": "🛠️ Work Report (DG)",
        "expander_data": "📍 Order Data",
        "date_label": "Date",
        "obj_num_label": "Object Number",
        "addr_label": "Address",
        "worker_header": "👤 Team & Working Time",
        "worker_select_label": "Select Worker",
        "add_worker_btn": "➕ Add Next Worker",
        "remove_worker_btn": "Remove Last",
        "start_label": "Start Time",
        "break_label": "Break (min)",
        "end_label": "End Time",
        
        "section_1_title": "1. Work List (Apartments)",
        "lbl_we_count": "WE Count",
        "err_we_count": "Fill in WE count and proceed.",
        
        "section_2_title": "2. Used Materials",
        "section_3_title": "3. Completion Status",
        
        "lbl_addr_finished": "Is address finished?",
        "lbl_mfr_ready": "Is MFR ready?",
        "lbl_reason": "Provide reason (Required):",
        "opt_yes": "Yes",
        "opt_no": "No",
        
        "save_btn": "💾 Save Report",
        "save_success": "Report saved! Team: {}. Gf-TA installed: {}",
        "save_error": "Save failed! Check messages above.",
        
        "col_flat": "Flat (No)",
        "col_activation": "Activation",
        "tech_label": "Technology Type",
        
        "dash_title": "📊 Management Dashboard",
        "tab_day": "📅 Daily Report",
        "tab_month": "📈 Monthly Stats",
        "tab_emp": "👥 Employees",
        "tab_db": "🗄️ Full Database",
        "no_data": "No data in database.",
        
        "emp_header": "Employee Management",
        "add_emp_label": "Add New Employee",
        "add_emp_btn": "Add to List",
        "del_emp_btn": "Remove",
        "current_emp_list": "Current Employee List:",
        "emp_added": "Added employee: {}",
        "emp_deleted": "Removed employee: {}",
        
        "day_summary_header": "Daily Summary - by Teams",
        "pick_day": "Select Day",
        "no_reports_day": "No reports for this day.",
        "team_header": "👷 TEAM",
        
        "lbl_tab_summary": "📌 Summary",
        "total_day_label": "∑ DAILY TOTAL:",

        "metric_hours": "🕒 Hours",
        "metric_we": "🏠 WE",
        "metric_gfta": "📦 Gf-TA",
        "metric_ont": "modem ONT",
        "metric_activations": "⚡ Activations",
        "lbl_activated_list": "Activated ONT (Flat No):", 
        "lbl_gfta_list": "Installed Gf-TA (List):",
        "metric_kanal": "📏 Metalikanal 30x30",
        "metric_srv": "🖥️ Serveschrank",
        "metric_tech_used": "⚙️ Technology",
        "details_expander": "Report Details",
        
        "col_materials": "Materials",
        "col_status_addr": "Status Address",
        "col_status_mfr": "Status MFR",
        "lbl_workers": "Workers:",
        "lbl_worker_hours": "Working Hours:",
        
        "month_header": "Monthly Analysis",
        "pick_month": "Select Month",
        "chart_hours": "Working Hours (Worker)",
        "chart_team": "Installations (Team)",
        "db_header": "Full Database Dump"
    }
}

# --- STAŁE ---
MATERIALS_LIST = [
    {"name": "FTTP 4 faser kabel", "unit": "m"},
    {"name": "MultiHüp", "unit": "st."},
    {"name": "Hüp", "unit": "st."},
    {"name": "T-stücke", "unit": "st."},
    {"name": "Instalacionsrohr", "unit": "m"},
    {"name": "Muffe M 20", "unit": "st."},
    {"name": "Quick Schellen M 20", "unit": "st."},
    {"name": "Schutzrohr", "unit": "m"},
    {"name": "Metalikanal 30x30", "unit": "m"},
    {"name": "Plastik kanal 15x15", "unit": "m"},
    {"name": "Plombe", "unit": "st."},
    {"name": "Serveschrank", "unit": "st."},
]

TECH_OPTIONS = ["LSK", "Lr", "Ws", "Srv", "Af", "Ka"]

DB_FILE = "fiber_system_v2.db"

# --- BAZA DANYCH ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            name TEXT PRIMARY KEY
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            team_name TEXT,
            address TEXT,
            object_num TEXT,
            we_count INTEGER,
            technology_type TEXT,
            
            workers_json TEXT,
            
            gfta_sum INTEGER,
            ont_gpon_sum INTEGER,
            ont_xgs_sum INTEGER,
            patch_ont_sum INTEGER,
            activation_sum INTEGER,
            
            address_finished TEXT,
            address_finished_reason TEXT,
            mfr_ready TEXT,
            mfr_ready_reason TEXT,
            
            work_table_json TEXT,
            materials_json TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# --- HELPERY BAZOWE ---
def add_employee(name):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO employees (name) VALUES (?)", (name,))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def remove_employee(name):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM employees WHERE name = ?", (name,))
    conn.commit()
    conn.close()

def get_employees():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT name FROM employees ORDER BY name", conn)
    conn.close()
    return df['name'].tolist()

def calculate_hours(start, end, break_minutes):
    if not start or not end:
        return 0.0
    fmt = "%H:%M:%S" if len(str(start)) > 5 else "%H:%M"
    try:
        t1 = datetime.strptime(str(start), fmt)
        t2 = datetime.strptime(str(end), fmt)
    except:
        try:
            t1 = datetime.strptime(str(start)[:5], "%H:%M")
            t2 = datetime.strptime(str(end)[:5], "%H:%M")
        except:
            return 0.0
    delta = t2 - t1
    total_minutes = delta.total_seconds() / 60
    try:
        brk = int(break_minutes)
    except:
        brk = 0
    actual_minutes = total_minutes - brk
    return round(actual_minutes / 60, 2)

def save_report_to_db(data):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO reports (
            date, team_name, address, object_num, we_count, technology_type,
            workers_json,
            gfta_sum, ont_gpon_sum, ont_xgs_sum, patch_ont_sum, activation_sum,
            address_finished, address_finished_reason, mfr_ready, mfr_ready_reason,
            work_table_json, materials_json
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['date'], data['team'], data['address'], data['object_num'], data['we_count'], data['tech'],
        json.dumps(data['workers']),
        data['gfta_sum'], data['ont_gpon_sum'], data['ont_xgs_sum'], data['patch_ont_sum'], data['act_sum'],
        data['addr_fin'], data['addr_reason'], data['mfr_ready'], data['mfr_reason'],
        json.dumps(data['work_table']), json.dumps(data['materials'])
    ))
    conn.commit()
    conn.close()

def load_all_data():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query("SELECT * FROM reports", conn)
    conn.close()
    return df

# --- CONFIG UI & LANGUAGES ---
st.set_page_config(page_title="Fiber System", layout="wide")
init_db()

if 'lang' not in st.session_state:
    st.session_state['lang'] = 'PL'

def get_text(key):
    return TRANSLATIONS[st.session_state['lang']][key]

# --- SIDEBAR ---
with st.sidebar:
    st.write("🌐 Language / Język / Sprache")
    selected_lang = st.selectbox(
        "Wybierz / Select",
        ["PL", "DE", "ENG"],
        index=["PL", "DE", "ENG"].index(st.session_state['lang']),
        label_visibility="collapsed"
    )
    if selected_lang != st.session_state['lang']:
        st.session_state['lang'] = selected_lang
        st.rerun()
    st.divider()

# --- LOGIN ---
USERS = {
    "admin": "admin123",
    "team1": "fiber1",
    "team2": "fiber2",
    "team3": "fiber3"
}

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
    st.session_state['username'] = None
    st.session_state['role'] = None

def login_screen():
    st.title(get_text("login_title"))
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        username = st.text_input(get_text("user_label"))
        password = st.text_input(get_text("pass_label"), type="password")
        if st.button(get_text("login_btn")):
            if username in USERS and USERS[username] == password:
                st.session_state['logged_in'] = True
                st.session_state['username'] = username
                st.session_state['role'] = "admin" if username == "admin" else "monter"
                st.rerun()
            else:
                st.error(get_text("login_error"))

def logout():
    st.session_state['logged_in'] = False
    st.session_state['username'] = None
    st.rerun()

# --- MONTER VIEW ---
def monter_view():
    st.sidebar.info(f"{get_text('sidebar_login_info')} {st.session_state['username'].upper()}")
    if st.sidebar.button(get_text("logout_btn")):
        logout()

    st.title(get_text("form_title"))
    employee_list = get_employees()

    # 1. Dane Zlecenia
    with st.expander(get_text("expander_data"), expanded=True):
        col1, col2 = st.columns(2)
        date_rep = col1.date_input(get_text("date_label"), datetime.now())
        obj_num = col2.text_input(get_text("obj_num_label"))
        address = st.text_input(get_text("addr_label"))
        
        st.divider()
        st.write(f"**{get_text('worker_header')}**")
        
        if 'worker_count' not in st.session_state:
            st.session_state.worker_count = 1

        workers_data = [] 
        
        for i in range(st.session_state.worker_count):
            st.markdown(f"**Pracownik #{i+1}**")
            c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
            
            if employee_list:
                w_name = c1.selectbox(get_text("worker_select_label"), employee_list, key=f"w_name_{i}")
            else:
                w_name = c1.text_input(get_text("worker_select_label"), key=f"w_name_{i}_txt")
            
            w_start = c2.time_input(get_text("start_label"), key=f"w_start_{i}")
            w_break = c3.text_input(get_text("break_label"), "0", key=f"w_break_{i}")
            w_end = c4.time_input(get_text("end_label"), key=f"w_end_{i}")
            
            workers_data.append({
                "name": w_name,
                "start": str(w_start),
                "break": w_break,
                "end": str(w_end)
            })

        bc1, bc2 = st.columns(2)
        if bc1.button(get_text("add_worker_btn")):
            st.session_state.worker_count += 1
            st.rerun()
        
        if st.session_state.worker_count > 1:
            if bc2.button(get_text("remove_worker_btn")):
                st.session_state.worker_count -= 1
                st.rerun()

    # 2. Tabela Mieszkań
    st.subheader(get_text("section_1_title"))
    
    # WE Count
    we_count = st.number_input(get_text("lbl_we_count"), min_value=0, step=1)
    
    default_table = {
        "Wohnung": [""] * 12, "Gfta": [False] * 12, "Ont gpon": [False] * 12,
        "Ont xgs": [False] * 12, "Patch Ont": [False] * 12, "Activation": [False] * 12, 
    }
    edited_df = st.data_editor(
        pd.DataFrame(default_table),
        column_config={
            "Wohnung": st.column_config.TextColumn(get_text("col_flat"), width="small"),
            "Gfta": st.column_config.CheckboxColumn("Gfta", default=False),
            "Ont gpon": st.column_config.CheckboxColumn("Ont gpon", default=False),
            "Ont xgs": st.column_config.CheckboxColumn("Ont xgs", default=False),
            "Patch Ont": st.column_config.CheckboxColumn("Patch Ont", default=False),
            "Activation": st.column_config.CheckboxColumn(get_text("col_activation"), default=False),
        },
        width='stretch', hide_index=False
    )

    st.info(get_text("tech_label"))
    selected_tech = st.selectbox(get_text("tech_label"), TECH_OPTIONS, label_visibility="collapsed")

    # 3. Materiały
    st.subheader(get_text("section_2_title"))
    materials_collected = {}
    m_cols = st.columns(3)
    for i, item in enumerate(MATERIALS_LIST):
        with m_cols[i % 3]:
            qty = st.number_input(f"{i+1}. {item['name']} ({item['unit']})", min_value=0, step=1, key=f"mat_{i}")
            if qty > 0: materials_collected[item['name']] = qty

    st.divider()

    # 4. Status Zakończenia
    st.subheader(get_text("section_3_title"))
    col_stat1, col_stat2 = st.columns(2)
    
    with col_stat1:
        st.write(f"**{get_text('lbl_addr_finished')}**")
        addr_finished = st.radio("addr_fin_radio", [get_text("opt_yes"), get_text("opt_no")], horizontal=True, label_visibility="collapsed")
        addr_reason = ""
        if addr_finished == get_text("opt_no"):
            addr_reason = st.text_input(get_text("lbl_reason"), key="addr_reason_input")
            
    with col_stat2:
        st.write(f"**{get_text('lbl_mfr_ready')}**")
        mfr_ready = st.radio("mfr_ready_radio", [get_text("opt_yes"), get_text("opt_no")], horizontal=True, label_visibility="collapsed")
        mfr_reason = ""
        if mfr_ready == get_text("opt_no"):
            mfr_reason = st.text_input(get_text("lbl_reason"), key="mfr_reason_input")

    st.divider()

    if st.button(get_text("save_btn"), type="primary"):
        if we_count <= 0:
            st.error(get_text("err_we_count"))
            return

        valid_workers = True
        final_workers_list = []
        for w in workers_data:
            hrs = calculate_hours(w['start'], w['end'], w['break'])
            if hrs <= 0: valid_workers = False
            w['calculated_hours'] = hrs
            final_workers_list.append(w)
            
        valid_status = True
        if addr_finished == get_text("opt_no") and not addr_reason.strip():
            valid_status = False
        if mfr_ready == get_text("opt_no") and not mfr_reason.strip():
            valid_status = False

        if address and valid_workers and len(final_workers_list) > 0 and valid_status:
            gfta_total = int(edited_df["Gfta"].sum())
            ont_g_total = int(edited_df["Ont gpon"].sum())
            ont_x_total = int(edited_df["Ont xgs"].sum())
            patch_total = int(edited_df["Patch Ont"].sum())
            act_total = int(edited_df["Activation"].sum())
            
            report_payload = {
                "date": date_rep.strftime("%Y-%m-%d"),
                "team": st.session_state['username'],
                "address": address,
                "object_num": obj_num,
                "we_count": we_count,
                "tech": selected_tech,
                "workers": final_workers_list,
                "gfta_sum": gfta_total,
                "ont_gpon_sum": ont_g_total,
                "ont_xgs_sum": ont_x_total,
                "patch_ont_sum": patch_total,
                "act_sum": act_total,
                "addr_fin": addr_finished,
                "addr_reason": addr_reason,
                "mfr_ready": mfr_ready,
                "mfr_reason": mfr_reason,
                "work_table": edited_df.to_dict(orient='records'),
                "materials": materials_collected
            }
            save_report_to_db(report_payload)
            st.session_state.worker_count = 1
            st.success(get_text("save_success").format(st.session_state['username'], gfta_total))
        else:
            st.error(get_text("save_error"))

# --- ADMIN VIEW ---
def admin_view():
    st.sidebar.warning(get_text("sidebar_admin_warning"))
    if st.sidebar.button(get_text("logout_btn")):
        logout()
        
    st.title(get_text("dash_title"))
    df = load_all_data()
    
    tab1, tab2, tab3, tab4 = st.tabs([
        get_text("tab_day"), get_text("tab_month"), get_text("tab_emp"), get_text("tab_db")
    ])

    # --- TAB 1: Dzienny ---
    with tab1:
        if df.empty:
            st.info(get_text("no_data"))
        else:
            df['date'] = pd.to_datetime(df['date'])
            st.header(get_text("day_summary_header"))
            day_sel = st.date_input(get_text("pick_day"), datetime.now())
            d_df = df[df['date'].dt.date == day_sel]
            
            if d_df.empty:
                st.info(get_text("no_reports_day"))
            else:
                active_teams = d_df['team_name'].unique()
                
                # --- ITERACJA PO ZESPOŁACH ---
                for team in active_teams:
                    team_data = d_df[d_df['team_name'] == team]
                    
                    with st.container(border=True):
                        st.subheader(f"{get_text('team_header')} {team.upper()}")
                        
                        # --- 1. GLOBALNE PODSUMOWANIE DNIA DLA TEAMU ---
                        daily_total_hours = 0
                        daily_total_we = 0
                        daily_total_gfta = 0
                        daily_total_ont = 0
                        daily_total_activations = 0
                        
                        for idx, row in team_data.iterrows():
                            # Godziny
                            if row['workers_json']:
                                workers = json.loads(row['workers_json'])
                                for w in workers:
                                    daily_total_hours += w.get('calculated_hours', 0)
                            # WE, GfTA, ONT, Aktywacje
                            daily_total_we += row['we_count']
                            daily_total_gfta += row['gfta_sum']
                            daily_total_ont += (row['ont_gpon_sum'] + row['ont_xgs_sum'])
                            daily_total_activations += row['activation_sum']

                        # --- 2. ZAKŁADKI (PODSUMOWANIE + ADRESY) ---
                        report_indices = team_data.index.tolist()
                        
                        # Lista etykiet (Najpierw PODSUMOWANIE, potem Adresy)
                        tab_labels = [get_text("lbl_tab_summary")] # Index 0
                        
                        for idx in report_indices:
                            row = team_data.loc[idx]
                            label = f"{row['address']} ({row['object_num']})"
                            if not label or label == " ()": 
                                label = f"Raport #{idx}"
                            tab_labels.append(label)
                        
                        tabs = st.tabs(tab_labels)
                        
                        # --- ITERACJA PO ZAKŁADKACH ---
                        for i, tab in enumerate(tabs):
                            with tab:
                                # A) ZAKŁADKA PODSUMOWANIE (INDEX 0)
                                if i == 0:
                                    st.caption(f"**{get_text('total_day_label')}**")
                                    cols_sum = st.columns(5)
                                    cols_sum[0].metric(get_text("metric_hours"), f"{daily_total_hours:.1f} h")
                                    cols_sum[1].metric(get_text("metric_we"), daily_total_we)
                                    cols_sum[2].metric(get_text("metric_gfta"), daily_total_gfta)
                                    cols_sum[3].metric(get_text("metric_ont"), daily_total_ont)
                                    cols_sum[4].metric(get_text("metric_activations"), daily_total_activations)
                                
                                # B) ZAKŁADKI ADRESOWE (INDEX 1..N)
                                else:
                                    # Musimy mapować index zakładki na index raportu (i-1)
                                    row_idx = report_indices[i-1]
                                    row = team_data.loc[row_idx]
                                    
                                    # --- SZCZEGÓŁY POJEDYNCZEGO RAPORTU ---
                                    report_hours = 0
                                    workers_details_list = []
                                    if row['workers_json']:
                                        w_data = json.loads(row['workers_json'])
                                        for w in w_data:
                                            report_hours += w.get('calculated_hours', 0)
                                            s_time = str(w['start'])[:5]
                                            e_time = str(w['end'])[:5]
                                            workers_details_list.append(f"{w['name']} {s_time}-{e_time} ({w['break']})")
                                    
                                    r_gfta = row['gfta_sum']
                                    r_ont = row['ont_gpon_sum'] + row['ont_xgs_sum']
                                    r_act = row['activation_sum']
                                    r_we = row['we_count']
                                    r_tech = row['technology_type']
                                    
                                    metric_label_mat = get_text("metric_kanal")
                                    metric_unit_mat = "m"
                                    target_key = "Metalikanal 30x30"
                                    if r_tech == "Srv":
                                        metric_label_mat = get_text("metric_srv")
                                        metric_unit_mat = "st."
                                        target_key = "Serveschrank"
                                    
                                    r_mat_val = 0
                                    if row['materials_json']:
                                        mats = json.loads(row['materials_json'])
                                        r_mat_val = mats.get(target_key, 0)
                                        
                                    c1, c2, c3, c4 = st.columns(4)
                                    c1.metric(get_text("metric_hours"), f"{report_hours:.1f} h")
                                    c2.metric(get_text("metric_we"), r_we)
                                    c3.metric(metric_label_mat, f"{r_mat_val} {metric_unit_mat}")
                                    c4.metric(get_text("metric_tech_used"), r_tech)

                                    st.divider()

                                    # LISTA PRACOWNIKÓW I GODZINY
                                    if workers_details_list:
                                        st.write(f"**{get_text('lbl_worker_hours')}**")
                                        for w_det in workers_details_list:
                                            st.write(f"• {w_det}") 

                                    st.divider()

                                    # Zbieranie list mieszkań (Gf-TA i Aktywacje)
                                    active_flats = []
                                    gfta_flats = []
                                    if row['work_table_json']:
                                        wtable = json.loads(row['work_table_json'])
                                        for entry in wtable:
                                            flat_num = str(entry.get('Wohnung', ''))
                                            if entry.get('Activation'):
                                                active_flats.append(flat_num)
                                            if entry.get('Gfta'):
                                                gfta_flats.append(flat_num)

                                    # --- NOWA ZMIANA: WYŚWIETLANIE LIST PŁASKO ---
                                    if gfta_flats:
                                        st.write(f"**{get_text('lbl_gfta_list')}** {', '.join(gfta_flats)}")
                                    
                                    if active_flats:
                                        st.write(f"**{get_text('lbl_activated_list')}** {', '.join(active_flats)}")
                                        
                                    # Tabela szczegółów
                                    def format_status(status, reason, yes_val, no_val):
                                        if status == yes_val: return "✅"
                                        elif status == no_val: return f"❌ {reason}"
                                        return str(status)
                                    
                                    mat_str = "-"
                                    if row['materials_json']:
                                        try:
                                            md = json.loads(row['materials_json'])
                                            items = [f"{k}: {v}" for k,v in md.items() if v>0]
                                            if items: mat_str = ", ".join(items)
                                        except: pass

                                    st_addr = format_status(row['address_finished'], row['address_finished_reason'], "Tak", "Nie")
                                    if row['address_finished'] not in ["Tak", "Nie"]:
                                        st_addr = f"{row['address_finished']} {row['address_finished_reason'] or ''}"

                                    st_mfr = format_status(row['mfr_ready'], row['mfr_ready_reason'], "Tak", "Nie")
                                    if row['mfr_ready'] not in ["Tak", "Nie"]:
                                        st_mfr = f"{row['mfr_ready']} {row['mfr_ready_reason'] or ''}"

                                    single_view = pd.DataFrame([{
                                        "mat": mat_str,
                                        "st_addr": st_addr,
                                        "st_mfr": st_mfr
                                    }])
                                    
                                    st.dataframe(
                                        single_view,
                                        column_config={
                                            "mat": get_text("col_materials"),
                                            "st_addr": get_text("col_status_addr"),
                                            "st_mfr": get_text("col_status_mfr")
                                        },
                                        hide_index=True,
                                        width='stretch'
                                    )

    # --- TAB 2: Miesięczny ---
    with tab2:
        if df.empty:
            st.info(get_text("no_data"))
        else:
            df['month'] = df['date'].dt.to_period('M').astype(str)
            st.header(get_text("month_header"))
            all_months = df['month'].unique()
            if len(all_months) > 0:
                sel_month = st.selectbox(get_text("pick_month"), all_months)
                m_df = df[df['month'] == sel_month]
                
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader(get_text("chart_hours"))
                    if not m_df.empty:
                        worker_hours_data = []
                        for idx, row in m_df.iterrows():
                            if row['workers_json']:
                                w_list = json.loads(row['workers_json'])
                                for w in w_list:
                                    worker_hours_data.append({
                                        'name': w['name'],
                                        'hours': w.get('calculated_hours', 0)
                                    })
                        
                        if worker_hours_data:
                            wh_df = pd.DataFrame(worker_hours_data)
                            hrs_chart = wh_df.groupby('name')['hours'].sum().reset_index()
                            st.bar_chart(hrs_chart, x='name', y='hours')
                        else:
                            st.write("Brak danych o godzinach.")

                with col2:
                    st.subheader(get_text("chart_team"))
                    if not m_df.empty:
                        team_stats = m_df.groupby('team_name')[['gfta_sum', 'ont_gpon_sum', 'ont_xgs_sum']].sum().reset_index()
                        st.bar_chart(team_stats.set_index('team_name'))
            else:
                st.write(get_text("no_data"))

    # --- TAB 3: Pracownicy ---
    with tab3:
        st.header(get_text("emp_header"))
        col_form, col_list = st.columns(2)
        with col_form:
            with st.form("add_emp_form", clear_on_submit=True):
                new_emp_name = st.text_input(get_text("add_emp_label"))
                submitted = st.form_submit_button(get_text("add_emp_btn"))
                if submitted and new_emp_name:
                    if add_employee(new_emp_name):
                        st.success(get_text("emp_added").format(new_emp_name))
                        st.rerun()
                    else: st.error("Pracownik już istnieje.")
        
        with col_list:
            st.write(get_text("current_emp_list"))
            emps = get_employees()
            if emps:
                for emp in emps:
                    c1, c2 = st.columns([4, 1])
                    c1.write(f"👤 {emp}")
                    if c2.button(get_text("del_emp_btn"), key=f"del_{emp}"):
                        remove_employee(emp)
                        st.success(get_text("emp_deleted").format(emp))
                        st.rerun()
            else: st.info("Lista pusta.")

    # --- TAB 4: Baza ---
    with tab4:
        st.write(get_text("db_header"))
        st.dataframe(df)

# --- START ---
if not st.session_state['logged_in']:
    login_screen()
else:
    if st.session_state['role'] == 'admin':
        admin_view()
    else:
        monter_view()