import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io
import re
import sqlite3
from sqlalchemy import create_engine, text
import os
from typing import List, Dict, Tuple, Optional, Union

# Page configuration
st.set_page_config(
    page_title="Lotofácil Analyzer",
    page_icon="🎰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Database connection
@st.cache_resource
def init_connection():
    return create_engine('sqlite:///lotofacil.db')

db = init_connection()

# Custom CSS
st.markdown("""
    <style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .stProgress > div > div > div > div {
        background-color: #FF4B4B;
    }
    .stButton > button {
        background-color: #FF4B4B;
        color: white;
    }
    .stButton > button:hover {
        background-color: #FF6B6B;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# Utility functions
def parse_csv_file(file, is_contest: bool = True) -> Tuple[pd.DataFrame, int, int]:
    """Parse CSV file and return a clean DataFrame with processed data."""
    try:
        chunks = []
        processed = 0
        ignored = 0
        
        # Read file in chunks
        for chunk in pd.read_csv(file, chunksize=1000, dtype=str, encoding='latin1'):
            # Clean column names
            chunk.columns = [str(col).strip().lower() for col in chunk.columns]
            
            # Process contest data
            if is_contest:
                required_cols = ['concurso', 'data'] + [f'd{i}' for i in range(1, 16)]
                if not all(col in chunk.columns for col in required_cols):
                    raise ValueError("Invalid CSV format. Required columns: 'concurso', 'data', 'd1' to 'd15'")
                
                # Convert date format
                chunk['data'] = pd.to_datetime(chunk['data'], dayfirst=True, errors='coerce')
                chunk = chunk.dropna(subset=['data'])
                
                # Convert numbers to integers
                for i in range(1, 16):
                    chunk[f'd{i}'] = pd.to_numeric(chunk[f'd{i}'], errors='coerce').astype('Int64')
                
                # Remove rows with invalid numbers
                invalid_rows = chunk.isna().any(axis=1)
                ignored += invalid_rows.sum()
                chunk = chunk[~invalid_rows]
                
                # Ensure numbers are within valid range (1-25)
                valid_numbers = chunk[[f'd{i}' for i in range(1, 16)]].apply(
                    lambda x: x.between(1, 25).all(), axis=1
                )
                ignored += (~valid_numbers).sum()
                chunk = chunk[valid_numbers]
                
                # Drop duplicates
                chunk = chunk.drop_duplicates(subset=['concurso'], keep='first')
                processed += len(chunk)
                
                # Reorder columns
                chunk = chunk[required_cols]
                
            chunks.append(chunk)
        
        if not chunks:
            return pd.DataFrame(), 0, 0
            
        df = pd.concat(chunks, ignore_index=True)
        return df, processed, ignored
        
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        return pd.DataFrame(), 0, 0

def save_to_database(df: pd.DataFrame, table_name: str) -> Tuple[bool, str]:
    """Save DataFrame to SQLite database."""
    try:
        with db.connect() as conn:
            # Check if table exists and has data
            table_exists = conn.execute(
                text(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")).fetchone()
            
            if table_exists:
                # Get existing concursos to avoid duplicates
                existing = pd.read_sql(f"SELECT concurso FROM {table_name}", conn)
                df = df[~df['concurso'].isin(existing['concurso'])]
                
                if df.empty:
                    return True, "No new records to import."
            
            # Save to database
            df.to_sql(table_name, conn, if_exists='append', index=False)
            return True, f"Successfully imported {len(df)} records."
            
    except Exception as e:
        return False, f"Database error: {str(e)}"

def get_contests(filters: Optional[Dict] = None) -> pd.DataFrame:
    """Retrieve contests with optional filtering."""
    try:
        query = "SELECT * FROM concursos WHERE 1=1"
        params = {}
        
        if filters:
            if 'concurso_min' in filters:
                query += " AND concurso >= :concurso_min"
                params['concurso_min'] = filters['concurso_min']
            if 'concurso_max' in filters:
                query += " AND concurso <= :concurso_max"
                params['concurso_max'] = filters['concurso_max']
            if 'date_min' in filters:
                query += " AND data >= :date_min"
                params['date_min'] = filters['date_min']
            if 'date_max' in filters:
                query += " AND data <= :date_max"
                params['date_max'] = filters['date_max']
            if 'number' in filters:
                query += f" AND (d1 = :num OR d2 = :num OR d3 = :num OR d4 = :num OR d5 = :num OR d6 = :num OR d7 = :num OR d8 = :num OR d9 = :num OR d10 = :num OR d11 = :num OR d12 = :num OR d13 = :num OR d14 = :num OR d15 = :num)"
                params['num'] = filters['number']
        
        with db.connect() as conn:
            df = pd.read_sql(query, conn, params=params)
            
        # Calculate additional statistics
        if not df.empty:
            numbers = df[[f'd{i}' for i in range(1, 16)]].values
            df['soma'] = numbers.sum(axis=1)
            df['pares'] = (numbers % 2 == 0).sum(axis=1)
            df['impares'] = 15 - df['pares']
            
        return df
        
    except Exception as e:
        st.error(f"Error retrieving contests: {str(e)}")
        return pd.DataFrame()

def get_statistics() -> Dict:
    """Calculate various statistics from the contests data."""
    try:
        with db.connect() as conn:
            # Get all numbers from all contests
            numbers = []
            for i in range(1, 16):
                col = f'd{i}'
                query = f"SELECT {col} FROM concursos"
                nums = pd.read_sql(query, conn)[col].values
                numbers.extend(nums)
            
            # Frequency of each number (1-25)
            unique, counts = np.unique(numbers, return_counts=True)
            frequency = dict(zip(unique, counts))
            
            # Fill in missing numbers with 0 frequency
            for num in range(1, 26):
                if num not in frequency:
                    frequency[num] = 0
            
            # Sort by number
            frequency = dict(sorted(frequency.items()))
            
            # Calculate delay for each number
            query = "SELECT * FROM concursos ORDER BY concurso DESC"
            df = pd.read_sql(query, conn)
            
            delays = {num: 0 for num in range(1, 26)}
            last_seen = {num: 0 for num in range(1, 26)}
            
            for _, row in df.iterrows():
                nums = [row[f'd{i}'] for i in range(1, 16)]
                for num in range(1, 26):
                    if num in nums:
                        last_seen[num] = 0
                    else:
                        last_seen[num] += 1
                    delays[num] = max(delays[num], last_seen[num])
            
            # Sum statistics
            sums = df[[f'd{i}' for i in range(1, 16)]].sum(axis=1)
            sum_stats = {
                'min': int(sums.min()),
                'max': int(sums.max()),
                'mean': float(sums.mean()),
                'median': float(sums.median()),
                'std': float(sums.std())
            }
            
            # Even/odd statistics
            evens = (df[[f'd{i}' for i in range(1, 16)]] % 2 == 0).sum(axis=1)
            odd_stats = {
                'min': int(evens.min()),
                'max': int(evens.max()),
                'mean': float(evens.mean()),
                'median': float(evens.median())
            }
            
            return {
                'frequency': frequency,
                'delays': delays,
                'sum_stats': sum_stats,
                'odd_stats': odd_stats,
                'total_contests': len(df)
            }
            
    except Exception as e:
        st.error(f"Error calculating statistics: {str(e)}")
        return {}

def generate_games(filters: Dict, num_games: int = 5) -> List[List[int]]:
    """Generate games based on the specified filters."""
    try:
        # Get all contests for analysis
        df = get_contests()
        if df.empty:
            return []
        
        # Extract all numbers from all contests
        all_numbers = []
        for i in range(1, 16):
            all_numbers.extend(df[f'd{i}'].values)
        
        # Calculate number frequencies
        unique, counts = np.unique(all_numbers, return_counts=True)
        freq = dict(zip(unique, counts))
        
        # Calculate number weights (higher frequency = higher weight)
        max_freq = max(freq.values())
        weights = {num: (freq.get(num, 0) / max_freq) for num in range(1, 26)}
        
        # Generate games
        games = []
        for _ in range(num_games):
            # Start with fixed numbers
            selected = set(filters.get('fixed', []))
            
            # Add numbers based on filters
            while len(selected) < 15:
                # Get available numbers (1-25, not already selected, not in prohibited)
                available = [
                    num for num in range(1, 26)
                    if num not in selected and num not in filters.get('prohibited', [])
                ]
                
                if not available:
                    break
                
                # Calculate weights for available numbers
                available_weights = [weights[num] for num in available]
                
                # Adjust weights based on delay
                if 'min_delay' in filters and filters['min_delay'] > 0:
                    for i, num in enumerate(available):
                        delay = freq.get(num, 0)
                        if delay >= filters['min_delay']:
                            available_weights[i] *= 1.5  # Increase weight for delayed numbers
                
                # Normalize weights
                total_weight = sum(available_weights)
                if total_weight > 0:
                    available_weights = [w/total_weight for w in available_weights]
                else:
                    available_weights = None  # Will choose uniformly
                
                # Select a number based on weights
                selected_num = np.random.choice(available, p=available_weights)
                selected.add(selected_num)
                
                # Update weights to reduce chance of selecting similar numbers
                for num in available:
                    if abs(num - selected_num) <= 2:  # Reduce weight for nearby numbers
                        weights[num] *= 0.8
            
            # Convert to sorted list and add to games if valid
            game = sorted(selected)
            if len(game) == 15 and game not in games:
                games.append(game)
                
                # Stop if we have enough unique games
                if len(games) >= num_games:
                    break
        
        return games
        
    except Exception as e:
        st.error(f"Error generating games: {str(e)}")
        return []

# Main application
def main():
    st.sidebar.title("🎰 Lotofácil Analyzer")
    
    # Navigation
    menu = ["Importar Dados", "Ver Concursos", "Estatísticas", "Gerar Jogos"]
    choice = st.sidebar.radio("Menu", menu)
    
    if choice == "Importar Dados":
        st.header("📤 Importar Dados")
        
        tab1, tab2 = st.tabs(["Importar Concursos", "Importar Jogos"])
        
        with tab1:
            st.subheader("Importar Dados dos Concursos")
            st.info("Faça upload de um arquivo CSV com os dados dos concursos. O arquivo deve conter as colunas: 'concurso', 'data' e 'd1' a 'd15'.")
            
            uploaded_file = st.file_uploader("Escolha um arquivo CSV", type=["csv"], key="concursos_uploader")
            
            if uploaded_file is not None:
                st.success(f"Arquivo carregado: {uploaded_file.name}")
                
                # Parse the CSV file
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("Processando arquivo...")
                df, processed, ignored = parse_csv_file(uploaded_file, is_contest=True)
                
                if not df.empty:
                    progress_bar.progress(50)
                    status_text.text(f"Processado: {processed} registros | Ignorados: {ignored}")
                    
                    # Show a preview
                    st.subheader("Pré-visualização dos Dados")
                    st.dataframe(df.head())
                    
                    # Save to database
                    if st.button("Salvar no Banco de Dados", key="save_contests"):
                        success, message = save_to_database(df, 'concursos')
                        if success:
                            st.success(message)
                            progress_bar.progress(100)
                        else:
                            st.error(message)
                else:
                    st.error("Nenhum dado válido encontrado no arquivo.")
        
        with tab2:
            st.subheader("Importar Jogos")
            st.info("Faça upload de um arquivo CSV com os jogos. O arquivo deve conter as colunas 'jogo_id' (opcional) e 'd1' a 'd15' ou 'dezenas'.")
            
            uploaded_file = st.file_uploader("Escolha um arquivo CSV", type=["csv"], key="jogos_uploader")
            
            if uploaded_file is not None:
                st.warning("Funcionalidade de importação de jogos ainda não implementada.")
    
    elif choice == "Ver Concursos":
        st.header("📋 Ver Concursos")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            concurso_min = st.number_input("Concurso Mínimo", min_value=1, value=1, step=1)
            concurso_max = st.number_input("Concurso Máximo", min_value=1, value=1000, step=1)
        
        with col2:
            date_min = st.date_input("Data Mínima", value=pd.to_datetime("2003-01-01"))
            date_max = st.date_input("Data Máxima", value=pd.to_datetime("today"))
        
        with col3:
            search_number = st.number_input("Buscar por Dezena", min_value=1, max_value=25, value=None, step=1)
        
        # Apply filters
        filters = {
            'concurso_min': concurso_min,
            'concurso_max': concurso_max,
            'date_min': date_min.strftime('%Y-%m-%d'),
            'date_max': date_max.strftime('%Y-%m-%d')
        }
        
        if search_number:
            filters['number'] = search_number
        
        # Get filtered contests
        df = get_contests(filters)
        
        if not df.empty:
            # Display statistics
            st.subheader(f"Resultados: {len(df)} concursos encontrados")
            
            # Show data table
            st.dataframe(df.sort_values('concurso', ascending=False).reset_index(drop=True))
            
            # Export button
            csv = df.to_csv(index=False, sep=';', decimal=',', encoding='utf-8-sig')
            st.download_button(
                label="Exportar para CSV",
                data=csv,
                file_name=f"concursos_lotofacil_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime='text/csv'
            )
        else:
            st.warning("Nenhum concurso encontrado com os filtros selecionados.")
    
    elif choice == "Estatísticas":
        st.header("📊 Estatísticas")
        
        # Get statistics
        stats = get_statistics()
        
        if not stats:
            st.warning("Não há dados suficientes para exibir estatísticas.")
            return
        
        # Tabs for different statistics
        tab1, tab2, tab3, tab4 = st.tabs([
            "Frequência de Dezenas", 
            "Atraso das Dezenas", 
            "Soma das Dezenas", 
            "Pares/Ímpares"
        ])
        
        with tab1:
            st.subheader("Frequência de Dezenas")
            
            # Frequency bar chart
            freq_df = pd.DataFrame(
                list(stats['frequency'].items()),
                columns=['Dezena', 'Frequência']
            )
            
            fig = px.bar(
                freq_df, 
                x='Dezena', 
                y='Frequência',
                color='Frequência',
                color_continuous_scale='Viridis',
                labels={'Dezena': 'Dezena', 'Frequência': 'Frequência'}
            )
            
            fig.update_layout(
                xaxis=dict(tickmode='linear', dtick=1),
                coloraxis_showscale=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Frequency table
            st.subheader("Tabela de Frequência")
            freq_df = freq_df.sort_values('Frequência', ascending=False)
            st.dataframe(freq_df)
        
        with tab2:
            st.subheader("Atraso das Dezenas")
            st.info("Quantos concursos cada dezena está sem ser sorteada.")
            
            # Delay bar chart
            delay_df = pd.DataFrame(
                list(stats['delays'].items()),
                columns=['Dezena', 'Atraso']
            )
            
            fig = px.bar(
                delay_df, 
                x='Dezena', 
                y='Atraso',
                color='Atraso',
                color_continuous_scale='Viridis',
                labels={'Dezena': 'Dezena', 'Atraso': 'Atraso (concursos)'}
            )
            
            fig.update_layout(
                xaxis=dict(tickmode='linear', dtick=1),
                coloraxis_showscale=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Highlight numbers with high delay
            high_delay = delay_df[delay_df['Atraso'] >= delay_df['Atraso'].quantile(0.75)]
            if not high_delay.empty:
                st.subheader("Dezenas com Maior Atraso")
                st.dataframe(high_delay.sort_values('Atraso', ascending=False))
        
        with tab3:
            st.subheader("Soma das Dezenas")
            
            # Get all contests for sum distribution
            df = get_contests()
            sums = df[[f'd{i}' for i in range(1, 16)]].sum(axis=1)
            
            # Sum distribution
            fig = px.histogram(
                x=sums,
                nbins=30,
                labels={'x': 'Soma das Dezenas', 'y': 'Frequência'},
                title='Distribuição das Somas'
            )
            
            fig.update_layout(
                showlegend=False,
                xaxis=dict(tickmode='linear', dtick=5)
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Sum statistics
            st.subheader("Estatísticas das Somas")
            sum_stats = stats['sum_stats']
            
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                st.metric("Mínimo", int(sum_stats['min']))
            with col2:
                st.metric("Máximo", int(sum_stats['max']))
            with col3:
                st.metric("Média", f"{sum_stats['mean']:.2f}")
            with col4:
                st.metric("Mediana", int(sum_stats['median']))
            with col5:
                st.metric("Desvio Padrão", f"{sum_stats['std']:.2f}")
        
        with tab4:
            st.subheader("Distribuição de Pares e Ímpares")
            
            # Get all contests for even/odd analysis
            df = get_contests()
            
            # Calculate even/odd counts
            evens = (df[[f'd{i}' for i in range(1, 16)]] % 2 == 0).sum(axis=1)
            odds = 15 - evens
            
            # Create a DataFrame for plotting
            data = pd.DataFrame({
                'Concurso': np.tile(df['concurso'], 2),
                'Tipo': np.concatenate([['Pares']*len(evens), ['Ímpares']*len(odds)]),
                'Quantidade': np.concatenate([evens, odds])
            })
            
            # Even/odd distribution
            fig = px.histogram(
                data,
                x='Quantidade',
                color='Tipo',
                barmode='group',
                nbins=10,
                labels={'Quantidade': 'Quantidade de Números', 'count': 'Frequência'},
                title='Distribuição de Pares e Ímpares',
                color_discrete_map={'Pares': '#1f77b4', 'Ímpares': '#ff7f0e'}
            )
            
            fig.update_layout(
                xaxis=dict(tickmode='linear', dtick=1),
                legend_title_text='Tipo',
                showlegend=True
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Even/odd statistics
            st.subheader("Estatísticas de Pares")
            odd_stats = stats['odd_stats']
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Mínimo de Pares", int(odd_stats['min']))
            with col2:
                st.metric("Máximo de Pares", int(odd_stats['max']))
            with col3:
                st.metric("Média de Pares", f"{odd_stats['mean']:.2f}")
            with col4:
                st.metric("Mediana de Pares", f"{odd_stats['median']:.1f}")
    
    elif choice == "Gerar Jogos":
        st.header("🎲 Gerar Jogos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Filtros")
            
            # Fixed numbers
            fixed_input = st.text_input("Números Fixos (separados por vírgula)", "")
            fixed = [int(x.strip()) for x in fixed_input.split(",") if x.strip().isdigit()] if fixed_input else []
            
            # Prohibited numbers
            prohibited_input = st.text_input("Números Proibidos (separados por vírgula)", "")
            prohibited = [int(x.strip()) for x in prohibited_input.split(",") if x.strip().isdigit()] if prohibited_input else []
            
            # Even/odd ratio
            st.subheader("Pares/Ímpares")
            min_pares = st.slider("Mínimo de Pares", 0, 15, 5)
            max_pares = st.slider("Máximo de Pares", 0, 15, 10)
            
            # Sum range
            st.subheader("Soma das Dezenas")
            min_soma = st.slider("Soma Mínima", 150, 300, 190)
            max_soma = st.slider("Soma Máxima", 150, 300, 220)
            
            # Repetition from last contest
            st.subheader("Repetição do Último Concurso")
            min_repetition = st.slider("Mínimo de Repetições", 0, 15, 5)
            max_repetition = st.slider("Máximo de Repetições", 0, 15, 10)
            
            # Minimum delay
            st.subheader("Atraso Mínimo")
            min_delay = st.slider("Concursos sem sair", 0, 100, 0)
            
            # Number of games to generate
            num_games = st.number_input("Número de Jogos", min_value=1, max_value=100, value=5)
        
        with col2:
            st.subheader("Jogos Gerados")
            
            if st.button("Gerar Jogos"):
                # Prepare filters
                filters = {
                    'fixed': fixed,
                    'prohibited': prohibited,
                    'min_pares': min_pares,
                    'max_pares': max_pares,
                    'min_soma': min_soma,
                    'max_soma': max_soma,
                    'min_repetition': min_repetition,
                    'max_repetition': max_repetition,
                    'min_delay': min_delay
                }
                
                # Generate games
                with st.spinner("Gerando jogos..."):
                    games = generate_games(filters, num_games)
                
                if games:
                    # Display games
                    st.success(f"{len(games)} jogos gerados com sucesso!")
                    
                    # Create a DataFrame for display
                    games_df = pd.DataFrame(games, columns=[f'N{i+1}' for i in range(15)])
                    
                    # Add game number
                    games_df.insert(0, 'Jogo', range(1, len(games) + 1))
                    
                    # Display games in a table
                    st.dataframe(games_df)
                    
                    # Export to CSV
                    csv = games_df.to_csv(index=False, sep=';', decimal=',', encoding='utf-8-sig')
                    st.download_button(
                        label="Exportar para CSV",
                        data=csv,
                        file_name=f"jogos_gerados_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime='text/csv'
                    )
                else:
                    st.warning("Não foi possível gerar jogos com os filtros atuais. Tente ajustar os parâmetros.")
            
            # Show example of how to use filters
            with st.expander("Como usar os filtros", expanded=False):
                st.markdown("""
                - **Números Fixos**: Números que devem aparecer em todos os jogos gerados.
                - **Números Proibidos**: Números que não devem aparecer em nenhum jogo gerado.
                - **Pares/Ímpares**: Faixa de números pares desejados em cada jogo.
                - **Soma das Dezenas**: Intervalo de soma aceitável para os números sorteados.
                - **Repetição do Último Concurso**: Quantos números do último concurso devem se repetir.
                - **Atraso Mínimo**: Prioriza números que estão há mais tempo sem sair.
                """)

if __name__ == "__main__":
    main()
