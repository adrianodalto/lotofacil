from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import sqlite3
from pathlib import Path
import pandas as pd
import logging
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Database configuration
BASE_DIR = Path(__file__).parent
DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'concursos.db')

# Import the analyzer after the database is initialized
from .lotofacil_analyzer import LotofacilAnalyzer

# Create the analyzer instance
analyzer = LotofacilAnalyzer(DATABASE_PATH)

# API Routes
@app.route('/api/concursos', methods=['GET'])
def get_concursos():
    """Get a list of concursos with pagination."""
    try:
        limit = int(request.args.get('limit', 10))
        offset = int(request.args.get('offset', 0))
        concurso_min = request.args.get('concurso_min', type=int)
        concurso_max = request.args.get('concurso_max', type=int)
        date_min = request.args.get('date_min')
        date_max = request.args.get('date_max')
        dezena = request.args.get('dezena', type=int)
        
        concursos = analyzer.get_concursos(
            limit=limit,
            offset=offset,
            concurso_min=concurso_min,
            concurso_max=concurso_max,
            date_min=date_min,
            date_max=date_max,
            dezena=dezena
        )
        return jsonify({
            'success': True,
            'data': concursos,
            'count': len(concursos)
        })
    except Exception as e:
        logger.error(f"Error getting concursos: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/concursos/<int:concurso_id>', methods=['GET'])
def get_concurso(concurso_id):
    """Get a single concurso by ID."""
    try:
        concurso = analyzer.get_concurso(concurso_id)
        if not concurso:
            return jsonify({
                'success': False,
                'error': f'Concurso {concurso_id} not found'
            }), 404
            
        return jsonify({
            'success': True,
            'data': concurso
        })
    except Exception as e:
        logger.error(f"Error getting concurso {concurso_id}: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/frequencia_numeros', methods=['GET'])
def get_frequencia_numeros():
    """Get frequency statistics for all numbers."""
    try:
        frequencias = analyzer.get_number_frequencies()
        return jsonify({
            'success': True,
            'data': frequencias
        })
    except Exception as e:
        logger.error(f"Error getting number frequencies: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/numeros_mais_sorteados', methods=['GET'])
def get_numeros_mais_sorteados():
    """Get the most frequently drawn numbers."""
    try:
        limit = int(request.args.get('limit', 15))
        numeros = analyzer.get_most_drawn_numbers(limit=limit)
        return jsonify({
            'success': True,
            'data': numeros
        })
    except Exception as e:
        logger.error(f"Error getting most drawn numbers: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/numeros_menos_sorteados', methods=['GET'])
def get_numeros_menos_sorteados():
    """Get the least frequently drawn numbers."""
    try:
        limit = int(request.args.get('limit', 15))
        numeros = analyzer.get_least_drawn_numbers(limit=limit)
        return jsonify({
            'success': True,
            'data': numeros
        })
    except Exception as e:
        logger.error(f"Error getting least drawn numbers: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/pares_impares', methods=['GET'])
def get_pares_impares():
    """Get even/odd statistics."""
    try:
        stats = analyzer.get_even_odd_stats()
        return jsonify({
            'success': True,
            'data': stats
        })
    except Exception as e:
        logger.error(f"Error getting even/odd stats: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/soma_numeros', methods=['GET'])
def get_soma_numeros():
    """Get number sum statistics."""
    try:
        stats = analyzer.get_number_sums()
        return jsonify({
            'success': True,
            'data': stats
        })
    except Exception as e:
        logger.error(f"Error getting number sums: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/padroes_repeticao', methods=['GET'])
def get_padroes_repeticao():
    """Get repetition patterns from previous games."""
    try:
        previous = int(request.args.get('concursos_anteriores', 1))
        patterns = analyzer.get_repetition_patterns(previous_games=previous)
        return jsonify({
            'success': True,
            'data': patterns
        })
    except Exception as e:
        logger.error(f"Error getting repetition patterns: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/atraso_por_dezena', methods=['GET'])
def get_atraso_por_dezena():
    """Get current delay statistics for each number."""
    try:
        delays = analyzer.get_current_delay_per_number()
        return jsonify({
            'success': True,
            'data': delays
        })
    except Exception as e:
        logger.error(f"Error getting delay per number: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/todas_somas', methods=['GET'])
def get_todas_somas():
    """Get all sums of numbers for histogram."""
    try:
        sums = analyzer.get_all_sums()
        return jsonify({
            'success': True,
            'data': sums
        })
    except Exception as e:
        logger.error(f"Error getting all sums: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estatisticas/distribuicao_linhas_colunas', methods=['GET'])
def get_distribuicao_linhas_colunas():
    """Get distribution of numbers by rows and columns."""
    try:
        distribution = analyzer.get_row_column_distribution()
        return jsonify({
            'success': True,
            'data': distribution
        })
    except Exception as e:
        logger.error(f"Error getting row/column distribution: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/gerar_jogos', methods=['POST'])
def gerar_jogos():
    """Generate games based on filters."""
    try:
        data = request.get_json() or {}
        count = int(data.get('quantidade', 1))
        
        # Get filters
        filters = {
            'min_even': data.get('min_pares'),
            'max_even': data.get('max_pares'),
            'min_sum': data.get('soma_minima'),
            'max_sum': data.get('soma_maxima'),
            'exclude': data.get('excluir_numeros', []),
            'include': data.get('incluir_numeros', [])
        }
        
        # Remove None values
        filters = {k: v for k, v in filters.items() if v is not None}
        
        # Generate games
        jogos = analyzer.generate_games(count=count, **filters)
        
        return jsonify({
            'success': True,
            'data': {
                'jogos': jogos,
                'quantidade': len(jogos),
                'filtros': filters
            }
        })
    except Exception as e:
        logger.error(f"Error generating games: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/importar_concursos', methods=['POST'])
def importar_concursos():
    """Import concursos from a CSV file."""
    try:
        if 'arquivo' not in request.files:
            return jsonify({
                'success': False,
                'error': 'Nenhum arquivo enviado'
            }), 400
            
        file = request.files['arquivo']
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'Nenhum arquivo selecionado'
            }), 400
            
        # Save the file temporarily
        import tempfile
        import os
        
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as temp_file:
            file.save(temp_file.name)
            
            try:
                # Import the concursos
                count = analyzer.import_concursos_from_csv(temp_file.name)
                
                return jsonify({
                    'success': True,
                    'data': {
                        'concursos_importados': count
                    }
                })
            finally:
                # Clean up the temporary file
                try:
                    os.unlink(temp_file.name)
                except Exception as e:
                    logger.warning(f"Error removing temporary file: {e}")
                    
    except Exception as e:
        logger.error(f"Error importing concursos: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Health check endpoint
@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat()
    })

# Root endpoint
@app.route('/')
def index():
    """Root endpoint with API information."""
    return jsonify({
        'name': 'Lotofácil API',
        'version': '0.9.0',
        'endpoints': [
            {'path': '/api/concursos', 'methods': ['GET']},
            {'path': '/api/concursos/<int:id>', 'methods': ['GET']},
            {'path': '/api/estatisticas/frequencia_numeros', 'methods': ['GET']},
            {'path': '/api/estatisticas/numeros_mais_sorteados', 'methods': ['GET']},
            {'path': '/api/estatisticas/numeros_menos_sorteados', 'methods': ['GET']},
            {'path': '/api/estatisticas/pares_impares', 'methods': ['GET']},
            {'path': '/api/estatisticas/soma_numeros', 'methods': ['GET']},
            {'path': '/api/estatisticas/padroes_repeticao', 'methods': ['GET']},
            {'path': '/api/estatisticas/atraso_por_dezena', 'methods': ['GET']},
            {'path': '/api/estatisticas/todas_somas', 'methods': ['GET']},
            {'path': '/api/estatisticas/distribuicao_linhas_colunas', 'methods': ['GET']},
            {'path': '/api/gerar_jogos', 'methods': ['POST']},
            {'path': '/api/importar_concursos', 'methods': ['POST']},
            {'path': '/health', 'methods': ['GET']}
        ]
    })

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(os.path.join(BASE_DIR, 'data'), exist_ok=True)
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
