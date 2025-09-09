import streamlit as st
import requests
import pandas as pd
import json

# Backend API URL
BACKEND_URL = "http://127.0.0.1:5000" # Assuming Flask app runs on 5000

st.set_page_config(layout="wide")

st.title("Lotofácil Analyzer")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Import Data", "View Contests", "View Statistics", "Generate Games"])

if page == "Import Data":
    st.header("Import Lotofácil Data from CSV File")
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])
    if uploaded_file is not None:
        file_name = uploaded_file.name
        file_extension = file_name.split('.')[-1].lower()
        
        if file_extension == 'csv':
            if st.button("Upload and Populate Database"):
                try:
                    # Streamlit's file_uploader provides a file-like object
                    # We need to send it as a multipart/form-data
                    files = {'file': (file_name, uploaded_file.getvalue(), 'text/csv')}
                    response = requests.post(f"{BACKEND_URL}/api/populate_db", files=files)
                    if response.status_code == 200:
                        st.success(response.json().get("message", "CSV file uploaded and database populated successfully!"))
                    else:
                        st.error(f"Error populating database: {response.json().get('error', 'Unknown error')}")
                except requests.exceptions.ConnectionError:
                    st.error("Could not connect to the backend. Please ensure the Flask backend is running.")
                except Exception as e:
                    st.error(f"An unexpected error occurred: {e}")
        else:
            st.warning("Unsupported file type. Please upload a CSV file.")
 
elif page == "View Contests":
    st.header("Lotofácil Contests")
    
    col1, col2 = st.columns(2)
    with col1:
        limit_input = st.number_input("Limit number of contests (optional)", min_value=1, value=None, format="%d")
    with col2:
        concurso_id_input = st.number_input("View specific Contest ID (optional)", min_value=1, value=None, format="%d")

    if st.button("Load Contests"):
        try:
            if concurso_id_input:
                response = requests.get(f"{BACKEND_URL}/api/concursos/{concurso_id_input}")
                if response.status_code == 200:
                    data = [response.json()] # Wrap single contest in a list for DataFrame
                    df = pd.DataFrame(data)
                    df['numeros'] = df['numeros'].apply(lambda x: ', '.join(map(str, x)))
                    st.dataframe(df)
                elif response.status_code == 404:
                    st.info(f"Contest {concurso_id_input} not found.")
                else:
                    st.error(f"Error loading contest: {response.json().get('error', 'Unknown error')}")
            else:
                params = {}
                if limit_input:
                    params['limit'] = limit_input
                response = requests.get(f"{BACKEND_URL}/api/concursos", params=params)
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        df = pd.DataFrame(data)
                        df['numeros'] = df['numeros'].apply(lambda x: ', '.join(map(str, x)))
                        st.dataframe(df)
                    else:
                        st.info("No contests found.")
                else:
                    st.error(f"Error loading contests: {response.json().get('error', 'Unknown error')}")
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to the backend. Please ensure the Flask backend is running.")
        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")

elif page == "View Statistics":
    st.header("Lotofácil Statistics")
    st.header("Lotofácil Statistics")

    # Number Frequency
    st.subheader("Frequency of Numbers")
    try:
        response_freq = requests.get(f"{BACKEND_URL}/api/estatisticas/frequencia_numeros")
        if response_freq.status_code == 200:
            frequencia_data = response_freq.json()
            freq_df = pd.DataFrame(list(frequencia_data.items()), columns=['Number', 'Frequency']).set_index('Number')
            st.bar_chart(freq_df)
        else:
            st.error(f"Error loading number frequency: {response_freq.json().get('error', 'Unknown error')}")
    except requests.exceptions.ConnectionError:
        st.error("Could not connect to the backend. Please ensure the Flask backend is running.")

    col_mais, col_menos = st.columns(2)
    with col_mais:
        st.subheader("Most Drawn Numbers")
        top_mais = st.number_input("Top N Most Drawn", min_value=1, value=10, key="top_mais")
        try:
            response_mais = requests.get(f"{BACKEND_URL}/api/estatisticas/numeros_mais_sorteados", params={'top': top_mais})
            if response_mais.status_code == 200:
                mais_sorteados_data = response_mais.json()
                st.dataframe(pd.DataFrame(mais_sorteados_data))
            else:
                st.error(f"Error loading most drawn numbers: {response_mais.json().get('error', 'Unknown error')}")
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to the backend.")

    with col_menos:
        st.subheader("Least Drawn Numbers")
        top_menos = st.number_input("Top N Least Drawn", min_value=1, value=10, key="top_menos")
        try:
            response_menos = requests.get(f"{BACKEND_URL}/api/estatisticas/numeros_menos_sorteados", params={'top': top_menos})
            if response_menos.status_code == 200:
                menos_sorteados_data = response_menos.json()
                st.dataframe(pd.DataFrame(menos_sorteados_data))
            else:
                st.error(f"Error loading least drawn numbers: {response_menos.json().get('error', 'Unknown error')}")
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to the backend.")

    # Even/Odd Distribution
    st.subheader("Even/Odd Distribution per Contest")
    try:
        response_pares_impares = requests.get(f"{BACKEND_URL}/api/estatisticas/pares_impares")
        if response_pares_impares.status_code == 200:
            pares_impares_data = response_pares_impares.json()
            if pares_impares_data:
                df_pares_impares = pd.DataFrame(pares_impares_data)
                st.line_chart(df_pares_impares.set_index('concurso_id')[['pares', 'impares']])
                st.dataframe(df_pares_impares)
            else:
                st.info("No even/odd data available.")
        else:
            st.error(f"Error loading even/odd data: {response_pares_impares.json().get('error', 'Unknown error')}")
    except requests.exceptions.ConnectionError:
        st.error("Could not connect to the backend.")

    # Sum of Numbers
    st.subheader("Sum of Numbers per Contest")
    try:
        response_soma = requests.get(f"{BACKEND_URL}/api/estatisticas/soma_numeros")
        if response_soma.status_code == 200:
            soma_numeros_data = response_soma.json()
            if soma_numeros_data:
                df_soma = pd.DataFrame(soma_numeros_data)
                st.line_chart(df_soma.set_index('concurso_id')['soma'])
                st.dataframe(df_soma)
            else:
                st.info("No sum of numbers data available.")
        else:
            st.error(f"Error loading sum of numbers: {response_soma.json().get('error', 'Unknown error')}")
    except requests.exceptions.ConnectionError:
        st.error("Could not connect to the backend.")

    # Repetition Patterns
    st.subheader("Repetition Patterns")
    concursos_anteriores_input = st.number_input("Number of previous contests to check for repetition:", min_value=1, value=1, key="concursos_anteriores")
    try:
        response_padroes = requests.get(f"{BACKEND_URL}/api/estatisticas/padroes_repeticao", params={'concursos_anteriores': concursos_anteriores_input})
        if response_padroes.status_code == 200:
            padroes_data = response_padroes.json()
            if padroes_data:
                df_padroes = pd.DataFrame(padroes_data)
                df_padroes['numeros_repetidos'] = df_padroes['numeros_repetidos'].apply(lambda x: ', '.join(map(str, x)))
                st.dataframe(df_padroes)
            else:
                st.info("No repetition patterns found.")
        else:
            st.error(f"Error loading repetition patterns: {response_padroes.json().get('error', 'Unknown error')}")
    except requests.exceptions.ConnectionError:
        st.error("Could not connect to the backend.")

    # Frequent Combinations (keeping this as an extra feature)
    st.subheader("Frequent Combinations")
    n_combinations_input = st.number_input("Combination size (e.g., 2 for pairs, 3 for triplets):", min_value=2, max_value=15, value=2, key="n_combinations")
    if st.button("Calculate Combinations"):
        try:
            # This still calls the LotofacilAnalyzer directly, not an API endpoint.
            # If an API endpoint for this is created, this should be updated.
            # For now, assuming it's a client-side calculation or a future backend endpoint.
            st.warning("This feature currently requires a backend endpoint for combinations, which is not yet implemented in the new API structure. Displaying placeholder.")
            st.info("To implement this, a new backend endpoint `/api/estatisticas/combinacoes_frequentes` would be needed.")
        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")

elif page == "Generate Games":
    st.header("Generate Automatic Games")
    strategy = st.selectbox(
        "Select Strategy",
        options=['aleatorio', 'mais_sortidos', 'menos_sortidos', 'balanced'],
        format_func=lambda x: x.replace('_', ' ').title()
    )
    quantity = st.slider("Number of Games to Generate", min_value=1, max_value=10, value=1)

    st.subheader("Custom Constraints (Optional)")
    include_numbers_str = st.text_input("Numbers to INCLUDE (comma-separated, e.g., 1,5,10)")
    exclude_numbers_str = st.text_input("Numbers to EXCLUDE (comma-separated, e.g., 2,12,20)")
    
    col1, col2 = st.columns(2)
    with col1:
        even_count = st.number_input("Desired EVEN count (0-15)", min_value=0, max_value=15, value=None, format="%d")
    with col2:
        odd_count = st.number_input("Desired ODD count (0-15)", min_value=0, max_value=15, value=None, format="%d")

    if st.button("Generate Games"):
        try:
            include_numbers = [int(n.strip()) for n in include_numbers_str.split(',') if n.strip().isdigit()] if include_numbers_str else []
            exclude_numbers = [int(n.strip()) for n in exclude_numbers_str.split(',') if n.strip().isdigit()] if exclude_numbers_str else []

            # Basic validation for even/odd counts
            if even_count is not None and odd_count is not None and (even_count + odd_count) != 15:
                st.error("The sum of desired EVEN and ODD numbers must be 15.")
            else:
                payload = {
                    "estrategia": strategy,
                    "quantidade": quantity,
                    "include_numbers": include_numbers,
                    "exclude_numbers": exclude_numbers,
                    "even_count": even_count,
                    "odd_count": odd_count
                }
                response = requests.post(f"{BACKEND_URL}/api/generate_game", json=payload)
                if response.status_code == 200:
                    generated_games = response.json().get("jogos", [])
                    if generated_games:
                        st.subheader("Generated Games:")
                        games_df = pd.DataFrame(generated_games, columns=[f"Number {i+1}" for i in range(15)])
                        st.dataframe(games_df)
    
                        # Export functionality
                        csv_export = games_df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="Export Games to CSV",
                            data=csv_export,
                            file_name="lotofacil_games.csv",
                            mime="text/csv",
                        )
                    else:
                        st.info("No games generated. Check backend logs for issues.")
                else:
                    st.error(f"Error generating games: {response.json().get('message', 'Unknown error')}")
        except requests.exceptions.ConnectionError:
            st.error("Could not connect to the backend. Please ensure the Flask backend is running.")
        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")
