import streamlit as st
import requests

API_BASE_URL = "http://localhost:8000"

# --- Helper Functions for API calls ---
def get_auth_headers():
    if "token" in st.session_state and st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

# --- App State Initialization ---
if "token" not in st.session_state:
    st.session_state.token = None
if "selected_campaign_id" not in st.session_state:
    st.session_state.selected_campaign_id = None

# --- Main App ---
st.set_page_config(page_title="DM's Assistant", layout="wide")
st.title("🐉 AI Dungeon Master's Assistant")

# --- Authentication Logic ---
if not st.session_state.token:
    st.header("Login or Register")
    login_tab, register_tab = st.tabs(["Login", "Register"])
    
    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")
            if submitted:
                response = requests.post(f"{API_BASE_URL}/token", data={"username": username, "password": password})
                if response.status_code == 200:
                    st.session_state.token = response.json()["access_token"]
                    st.success("Logged in successfully!")
                    st.experimental_rerun()
                else:
                    st.error("Failed to log in. Check username or password.")

    with register_tab:
        with st.form("register_form"):
            username = st.text_input("Choose a Username")
            password = st.text_input("Choose a Password", type="password")
            submitted = st.form_submit_button("Register")
            if submitted:
                response = requests.post(f"{API_BASE_URL}/users/", json={"username": username, "password": password})
                if response.status_code == 200:
                    st.success("Registration successful! Please log in.")
                else:
                    st.error(f"Registration failed: {response.text}")
else:
    # --- Logged-in Main Application ---
    st.sidebar.success(f"Logged in as a Dungeon Master!")
    if st.sidebar.button("Logout"):
        st.session_state.token = None
        st.experimental_rerun()

    # --- Page Navigation ---
    page = st.sidebar.radio("Navigate", ["Campaign Management", "Game Session Assistant"])

    if page == "Campaign Management":
        st.header("Campaign Management")
        
        # --- Display and Select Campaigns ---
        headers = get_auth_headers()
        response = requests.get(f"{API_BASE_URL}/campaigns/", headers=headers)
        if response.status_code == 200:
            campaigns = response.json()
            campaign_names = [c["name"] for c in campaigns]
            selected_campaign_name = st.selectbox("Your Campaigns", campaign_names)
            
            if selected_campaign_name:
                selected_campaign = next((c for c in campaigns if c["name"] == selected_campaign_name), None)
                st.session_state.selected_campaign_id = selected_campaign["id"]
                
                # --- World-Building Forms ---
                st.subheader(f"Editing World: {selected_campaign_name}")
                npc_tab, loc_tab, lore_tab = st.tabs(["NPCs", "Locations", "Lore"])

                with npc_tab:
                    st.write("Current NPCs:", ", ".join([npc['name'] for npc in selected_campaign['npcs']]))
                    with st.form("npc_form", clear_on_submit=True):
                        st.write("Add a new NPC")
                        name = st.text_input("NPC Name")
                        description = st.text_area("Description")
                        personality = st.text_area("Personality Traits")
                        submitted = st.form_submit_button("Add NPC")
                        if submitted:
                            payload = {"name": name, "description": description, "personality": personality}
                            requests.post(f"{API_BASE_URL}/campaigns/{st.session_state.selected_campaign_id}/npcs/", headers=headers, json=payload)
                            st.success(f"Added NPC: {name}")

                with loc_tab:
                    st.write("Current Locations:", ", ".join([loc['name'] for loc in selected_campaign['locations']]))
                    with st.form("loc_form", clear_on_submit=True):
                        st.write("Add a new Location")
                        name = st.text_input("Location Name")
                        description = st.text_area("Description")
                        submitted = st.form_submit_button("Add Location")
                        if submitted:
                            payload = {"name": name, "description": description}
                            requests.post(f"{API_BASE_URL}/campaigns/{st.session_state.selected_campaign_id}/locations/", headers=headers, json=payload)
                            st.success(f"Added Location: {name}")
                
                with lore_tab:
                    st.write("Current Lore Entries:", ", ".join([lore['title'] for lore in selected_campaign['lores']]))
                    with st.form("lore_form", clear_on_submit=True):
                        st.write("Add a new Lore Entry")
                        title = st.text_input("Lore Title")
                        content = st.text_area("Content")
                        submitted = st.form_submit_button("Add Lore")
                        if submitted:
                            payload = {"title": title, "content": content}
                            requests.post(f"{API_BASE_URL}/campaigns/{st.session_state.selected_campaign_id}/lores/", headers=headers, json=payload)
                            st.success(f"Added Lore: {title}")

        # --- Create New Campaign Form ---
        with st.expander("Create a New Campaign"):
            with st.form("campaign_form", clear_on_submit=True):
                name = st.text_input("Campaign Name")
                description = st.text_area("Campaign Description")
                submitted = st.form_submit_button("Create Campaign")
                if submitted:
                    requests.post(f"{API_BASE_URL}/campaigns/", headers=get_auth_headers(), json={"name": name, "description": description})
                    st.success("Campaign created!")


    elif page == "Game Session Assistant":
        st.header("Game Session Assistant")
        if not st.session_state.selected_campaign_id:
            st.warning("Please select a campaign from the 'Campaign Management' page first.")
        else:
            request = st.text_area("What do you need?", height=150, placeholder="e.g., Describe the 'Whispering Woods' at dusk, focusing on a sense of dread.")
            if st.button("Generate"):
                with st.spinner("The AI is weaving its magic..."):
                    payload = {"campaign_id": st.session_state.selected_campaign_id, "request": request}
                    response = requests.post(f"{API_BASE_URL}/generate/", headers=get_auth_headers(), json=payload)
                    if response.status_code == 200:
                        st.markdown("---")
                        st.subheader("AI Response:")
                        st.write(response.json()["response"])
                    else:
                        st.error(f"Error: {response.text}")