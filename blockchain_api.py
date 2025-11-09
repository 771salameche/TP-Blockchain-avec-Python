from flask import Flask, jsonify, request
from blockchain import Blockchain, Block
import sys

app = Flask(__name__)

# Créer une instance de la blockchain
blockchain = Blockchain()

# Port du nœud (peut être modifié via la ligne de commande)
PORT = 5000


# ========== ROUTES PRINCIPALES ==========

@app.route('/', methods=['GET'])
def home():
    """Page d'accueil de l'API"""
    return jsonify({
        'message': 'Bienvenue sur l\'API Blockchain',
        'endpoints': {
            'GET /': 'Cette page',
            'GET /chain': 'Afficher la blockchain complète',
            'GET /validate': 'Valider la blockchain',
            'POST /transactions/new': 'Créer une nouvelle transaction',
            'POST /mine': 'Miner un nouveau bloc',
            'GET /balance/<address>': 'Obtenir le solde d\'une adresse',
            'POST /nodes/register': 'Enregistrer des nœuds',
            'GET /nodes/list': 'Lister tous les nœuds',
            'GET /nodes/resolve': 'Résoudre les conflits (consensus)'
        }
    }), 200


@app.route('/chain', methods=['GET'])
def get_chain():
    """Retourne la blockchain complète"""
    chain_data = []
    for block in blockchain.chain:
        chain_data.append({
            'index': block.index,
            'transactions': block.transactions,
            'timestamp': block.timestamp,
            'previous_hash': block.previous_hash,
            'hash': block.hash,
            'nonce': block.nonce
        })
    
    response = {
        'chain': chain_data,
        'length': len(blockchain.chain)
    }
    return jsonify(response), 200


@app.route('/validate', methods=['GET'])
def validate_chain():
    """Valide l'intégrité de la blockchain"""
    is_valid = blockchain.is_chain_valid()
    
    response = {
        'message': 'Blockchain valide ✓' if is_valid else 'Blockchain invalide ✗',
        'is_valid': is_valid,
        'length': len(blockchain.chain)
    }
    return jsonify(response), 200


# ========== GESTION DES TRANSACTIONS ==========

@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    """Crée une nouvelle transaction"""
    data = request.get_json()
    
    # Vérifier les champs requis
    required_fields = ['sender', 'recipient', 'amount']
    if not all(field in data for field in required_fields):
        return jsonify({
            'message': 'Données manquantes',
            'required': required_fields
        }), 400
    
    # Ajouter la transaction
    try:
        index = blockchain.add_transaction(
            data['sender'],
            data['recipient'],
            float(data['amount'])
        )
        
        response = {
            'message': f'Transaction ajoutée au bloc {index}',
            'transaction': {
                'from': data['sender'],
                'to': data['recipient'],
                'amount': data['amount']
            }
        }
        return jsonify(response), 201
    
    except Exception as e:
        return jsonify({
            'message': 'Erreur lors de l\'ajout de la transaction',
            'error': str(e)
        }), 500


@app.route('/transactions/pending', methods=['GET'])
def get_pending_transactions():
    """Retourne les transactions en attente"""
    response = {
        'pending_transactions': blockchain.pending_transactions,
        'count': len(blockchain.pending_transactions)
    }
    return jsonify(response), 200


# ========== MINAGE ==========

@app.route('/mine', methods=['POST'])
def mine():
    """Mine un nouveau bloc"""
    data = request.get_json()
    
    if not data or 'miner_address' not in data:
        return jsonify({
            'message': 'Adresse du mineur requise',
            'example': {'miner_address': 'votre_adresse'}
        }), 400
    
    miner_address = data['miner_address']
    
    # Vérifier s'il y a des transactions à miner
    if not blockchain.pending_transactions:
        return jsonify({
            'message': 'Aucune transaction à miner',
            'hint': 'Ajoutez des transactions avec POST /transactions/new'
        }), 400
    
    # Miner le bloc
    try:
        block = blockchain.mine_pending_transactions(miner_address)
        
        if block:
            response = {
                'message': '✓ Nouveau bloc miné avec succès!',
                'block': {
                    'index': block.index,
                    'hash': block.hash,
                    'previous_hash': block.previous_hash,
                    'transactions': block.transactions,
                    'nonce': block.nonce,
                    'timestamp': block.timestamp
                },
                'reward': blockchain.mining_reward
            }
            return jsonify(response), 200
        else:
            return jsonify({'message': 'Erreur lors du minage'}), 500
    
    except Exception as e:
        return jsonify({
            'message': 'Erreur lors du minage',
            'error': str(e)
        }), 500


# ========== GESTION DES SOLDES ==========

@app.route('/balance/<address>', methods=['GET'])
def get_balance(address):
    """Retourne le solde d'une adresse"""
    balance = blockchain.get_balance(address)
    
    response = {
        'address': address,
        'balance': balance
    }
    return jsonify(response), 200


@app.route('/balances', methods=['GET'])
def get_all_balances():
    """Retourne tous les soldes"""
    addresses = set()
    
    # Collecter toutes les adresses
    for block in blockchain.chain:
        for tx in block.transactions:
            if tx['from'] != 'network':
                addresses.add(tx['from'])
            addresses.add(tx['to'])
    
    # Calculer les soldes
    balances = {}
    for address in addresses:
        balances[address] = blockchain.get_balance(address)
    
    response = {
        'balances': balances,
        'count': len(balances)
    }
    return jsonify(response), 200


# ========== PARTIE II: GESTION DES NŒUDS ==========

@app.route('/nodes/register', methods=['POST'])
def register_nodes():
    """Enregistre de nouveaux nœuds dans le réseau"""
    data = request.get_json()
    
    nodes = data.get('nodes')
    if nodes is None:
        return jsonify({
            'message': 'Liste de nœuds invalide',
            'example': {'nodes': ['http://localhost:5001', 'http://localhost:5002']}
        }), 400
    
    # Enregistrer chaque nœud
    for node in nodes:
        try:
            blockchain.register_node(node)
        except ValueError:
            return jsonify({'message': f'URL invalide: {node}'}), 400
    
    response = {
        'message': f'{len(nodes)} nœud(s) ajouté(s) avec succès',
        'total_nodes': list(blockchain.nodes),
        'count': len(blockchain.nodes)
    }
    return jsonify(response), 201


@app.route('/nodes/list', methods=['GET'])
def list_nodes():
    """Liste tous les nœuds enregistrés"""
    response = {
        'nodes': list(blockchain.nodes),
        'count': len(blockchain.nodes)
    }
    return jsonify(response), 200


@app.route('/nodes/resolve', methods=['GET'])
def consensus():
    """
    Algorithme de consensus
    Synchronise avec le réseau en adoptant la chaîne la plus longue
    """
    replaced = blockchain.resolve_conflicts()
    
    if replaced:
        response = {
            'message': '✓ Notre chaîne a été remplacée',
            'new_length': len(blockchain.chain)
        }
    else:
        response = {
            'message': '✓ Notre chaîne est autoritaire',
            'length': len(blockchain.chain)
        }
    
    return jsonify(response), 200


# ========== STATISTIQUES ==========

@app.route('/stats', methods=['GET'])
def get_stats():
    """Retourne les statistiques de la blockchain"""
    total_transactions = sum(len(block.transactions) for block in blockchain.chain)
    
    response = {
        'blockchain_stats': {
            'total_blocks': len(blockchain.chain),
            'total_transactions': total_transactions,
            'pending_transactions': len(blockchain.pending_transactions),
            'difficulty': blockchain.difficulty,
            'mining_reward': blockchain.mining_reward,
            'total_nodes': len(blockchain.nodes)
        }
    }
    return jsonify(response), 200


# ========== LANCEMENT DU SERVEUR ==========

if __name__ == '__main__':
    # Permettre de spécifier le port via la ligne de commande
    if len(sys.argv) > 1:
        PORT = int(sys.argv[1])
    
    print("\n" + "="*70)
    print(f"🚀 SERVEUR API BLOCKCHAIN DÉMARRÉ")
    print("="*70)
    print(f"Port: {PORT}")
    print(f"URL: http://localhost:{PORT}")
    print(f"Documentation: http://localhost:{PORT}/")
    print("="*70 + "\n")
    
    print("💡 Exemples de commandes curl:\n")
    print(f"# Voir la blockchain:")
    print(f"curl http://localhost:{PORT}/chain\n")
    
    print(f"# Ajouter une transaction:")
    print(f'curl -X POST http://localhost:{PORT}/transactions/new \\')
    print(f'  -H "Content-Type: application/json" \\')
    print(f'  -d \'{{"sender":"Alice","recipient":"Bob","amount":50}}\'\n')
    
    print(f"# Miner un bloc:")
    print(f'curl -X POST http://localhost:{PORT}/mine \\')
    print(f'  -H "Content-Type: application/json" \\')
    print(f'  -d \'{{"miner_address":"Miner1"}}\'\n')
    
    print(f"# Enregistrer des nœuds:")
    print(f'curl -X POST http://localhost:{PORT}/nodes/register \\')
    print(f'  -H "Content-Type: application/json" \\')
    print(f'  -d \'{{"nodes":["http://localhost:5001","http://localhost:5002"]}}\'\n')
    
    print("="*70 + "\n")
    
    # Démarrer le serveur Flask
    app.run(host='0.0.0.0', port=PORT, debug=True)