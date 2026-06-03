from flask import Flask, request, jsonify
from flask_cors import CORS
import psycopg2
import os

app = Flask(__name__)


CORS(app)  


DATABASE_URL = os.environ.get('DATABASE_URL')

def init_db():
    """Cria a tabela no PostgreSQL se ela não existir."""
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedbacks (
                id SERIAL PRIMARY KEY,
                projeto TEXT NOT NULL,
                estrelas INTEGER NOT NULL,
                comentario TEXT NOT NULL,
                data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        cursor.close()
        conn.close()
        print("Banco de dados PostgreSQL inicializado com sucesso!")
    except Exception as e:
        print(print(f"Erro ao inicializar o banco de dados: {str(e)}"))


if DATABASE_URL:
    init_db()

@app.route('/api/avaliacao', methods=['POST'])
def salvar_avaliacao():
    data = request.get_json()
    projeto = data.get('projeto')
    estrelas = data.get('estrelas')
    comentario = data.get('comentario')
    
    if not projeto or not estrelas or not comentario:
        return jsonify({'status': 'erro', 'mensagem': 'Dados incompletos!'}), 400
    
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO feedbacks (projeto, estrelas, comentario) VALUES (%s, %s, %s)',
            (projeto, int(estrelas), comentario)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'status': 'sucesso', 'mensagem': 'Avaliação enviada com sucesso!'}), 201
    except Exception as e:
        return jsonify({'status': 'erro', 'mensagem': f'Erro interno: {str(e)}'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)