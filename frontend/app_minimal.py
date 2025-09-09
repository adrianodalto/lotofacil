import streamlit as st
import requests
import pandas as pd

# Configure the page
st.set_page_config(
    page_title="Lotofácil Analyzer",
    page_icon="🎰",
    layout="wide"
)

# Backend API configuration
BACKEND_URL = "http://127.0.0.1:5000"
API_URL = f"{BACKEND_URL}/api"

# Utility function to make API requests
def api_request(endpoint, method="GET", params=None, json_data=None):
    try:
        if method.upper() == "GET":
            response = requests.get(f"{API_URL}{endpoint}", params=params)
        elif method.upper() == "POST":
            response = requests.post(f"{API_URL}{endpoint}", json=json_data)
        
        if response.status_code == 200:
            return True, response.json()
        return False, response.json().get("error", "Unknown error")
            
    except requests.exceptions.ConnectionError:
        return False, "Could not connect to the backend. Is the server running?"
    except Exception as e:
        return False, f"Error: {str(e)}"

# Sidebar navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Home", "Contests", "Statistics"])

# Page: Home
if page == "Home":
    st.title("🎰 Lotofácil Analyzer")
    st.markdown("---")
    st.write("Welcome to the Lotofácil Analyzer. Use the sidebar to navigate.")
    
    # Check backend connection
    with st.spinner("Checking backend..."):
        success, response = api_request("/health")
    
    if success:
        st.success("✅ Backend is connected")
    else:
        st.error(f"❌ {response}")

# Page: Contests
elif page == "Contests":
    st.title("📋 Lotofácil Contests")
    st.markdown("---")
    
    # Get contests
    limit = st.slider("Number of contests to show", 1, 100, 10)
    
    success, response = api_request("/concursos", params={"limit": limit})
    
    if not success:
        st.error(f"❌ {response}")
    else:
        contests = response.get("data", [])
        
        if not contests:
            st.warning("No contests found in the database.")
        else:
            # Display contests in a table
            st.dataframe(pd.DataFrame([{
                "ID": c["id"],
                "Date": c["data_sorteio"],
                "Numbers": ", ".join(map(str, sorted(c["numeros"])))
            } for c in contests]))

# Page: Statistics
elif page == "Statistics":
    st.title("📊 Lotofácil Statistics")
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["Number Frequencies", "Game Stats"])
    
    with tab1:
        st.header("Number Frequencies")
        
        success, response = api_request("/estatisticas/frequencia_numeros")
        
        if not success:
            st.error(f"❌ {response}")
        else:
            frequencies = response.get("data", [])
            
            if not frequencies:
                st.warning("No frequency data available.")
            else:
                df = pd.DataFrame(frequencies)
                df = df.rename(columns={
                    "numero": "Number",
                    "frequencia": "Frequency",
                    "percentual": "Percentage"
                })
                
                # Sort by frequency
                df = df.sort_values("Frequency", ascending=False)
                
                # Display bar chart
                st.bar_chart(df.set_index("Number")["Frequency"])
                
                # Display table
                st.dataframe(df)
    
    with tab2:
        st.header("Game Statistics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Even/Odd Stats")
            success, response = api_request("/estatisticas/pares_impares")
            
            if not success:
                st.error(f"❌ {response}")
            else:
                data = response.get("data", {})
                
                if not data:
                    st.warning("No even/odd data available.")
                else:
                    st.metric("Average Even Numbers", f"{data.get('media_pares', 0):.2f}")
                    st.metric("Average Odd Numbers", f"{data.get('media_impares', 0):.2f}")
        
        with col2:
            st.subheader("Sum Statistics")
            success, response = api_request("/estatisticas/soma_numeros")
            
            if not success:
                st.error(f"❌ {response}")
            else:
                data = response.get("data", {})
                
                if not data:
                    st.warning("No sum data available.")
                else:
                    st.metric("Minimum Sum", data.get("min_soma", 0))
                    st.metric("Maximum Sum", data.get("max_soma", 0))
                    st.metric("Average Sum", f"{data.get('media_soma', 0):.2f}")

# Add some custom CSS
st.markdown("""
    <style>
    .stButton>button {
        width: 100%;
        border-radius: 20px;
    }
    .stTextInput>div>div>input {
        border-radius: 20px;
    }
    </style>
""", unsafe_allow_html=True)
