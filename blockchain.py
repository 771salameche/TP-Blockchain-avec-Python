import hashlib
import json
from time import time
from urllib.parse import urlparse
import requests


class Block:
    """Classe représentant un bloc dans la blockchain"""
    
    def __init__(self, index, transactions, timestamp, previous_hash, nonce=0):
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()
    
    def calculate_hash(self):
        """Calcule le hash SHA256 du bloc"""
        block_string = json.dumps({
            "index": self.index,
            "transactions": self.transactions,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def __dict__(self):
        """Retourne le bloc sous forme de dictionnaire"""
        return {
            'index': self.index,
            'transactions': self.transactions,
            'timestamp': self.timestamp,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce,
            'hash': self.hash
        }


class Blockchain:
    """Classe principale de la blockchain"""
    
    def __init__(self):
        self.chain = []
        self.pending_transactions = []
        self.mining_reward = 1
        self.difficulty = 4  # Nombre de zéros au début du hash
        self.nodes = set()  # Ensemble des nœuds du réseau
        
        # Créer le bloc genesis
        self.create_genesis_block()
    
    def create_genesis_block(self):
        """Crée le premier bloc de la chaîne"""
        genesis_block = Block(0, [], time(), "0")
        genesis_block.hash = genesis_block.calculate_hash()
        self.chain.append(genesis_block)
        print("Bloc Genesis créé!")
    
    def get_latest_block(self):
        """Retourne le dernier bloc de la chaîne"""
        return self.chain[-1]
    
    def add_transaction(self, sender, recipient, amount):
        """Ajoute une nouvelle transaction à la liste des transactions en attente"""
        transaction = {
            'from': sender,
            'to': recipient,
            'amount': amount,
            'timestamp': time()
        }
        self.pending_transactions.append(transaction)
        print(f"Transaction ajoutée: {sender} -> {recipient}: {amount}")
        return self.get_latest_block().index + 1
    
    def proof_of_work(self, block):
        """
        Algorithme de Proof of Work
        Trouve un nonce tel que le hash du bloc commence par 'difficulty' zéros
        """
        block.nonce = 0
        computed_hash = block.calculate_hash()
        
        print(f"Minage en cours... Difficulté: {self.difficulty}")
        
        while not computed_hash.startswith('0' * self.difficulty):
            block.nonce += 1
            computed_hash = block.calculate_hash()
            
            # Afficher la progression tous les 10000 tentatives
            if block.nonce % 10000 == 0:
                print(f"Tentative {block.nonce}... Hash: {computed_hash[:10]}...")
        
        print(f"Nonce trouvé: {block.nonce}")
        return computed_hash
    
    def mine_pending_transactions(self, miner_address):
        """
        Mine les transactions en attente et récompense le mineur
        """
        if not self.pending_transactions:
            print("Aucune transaction à miner!")
            return None
        
        # Ajouter la transaction de récompense
        reward_transaction = {
            'from': 'network',
            'to': miner_address,
            'amount': self.mining_reward
        }
        self.pending_transactions.append(reward_transaction)
        
        # Créer le nouveau bloc
        block = Block(
            index=len(self.chain),
            transactions=self.pending_transactions.copy(),
            timestamp=time(),
            previous_hash=self.get_latest_block().hash
        )
        
        # Effectuer le proof of work
        block.hash = self.proof_of_work(block)
        
        # Ajouter le bloc à la chaîne
        self.chain.append(block)
        
        # Réinitialiser les transactions en attente
        self.pending_transactions = []
        
        print(f"\n✓ Bloc {block.index} miné avec succès!")
        print(f"  Hash: {block.hash}")
        print(f"  Transactions: {len(block.transactions)}")
        print(f"  Récompense envoyée à: {miner_address}\n")
        
        return block
    
    def is_chain_valid(self):
        """Vérifie l'intégrité de la blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Vérifier le hash du bloc actuel
            if current_block.hash != current_block.calculate_hash():
                print(f"❌ Bloc {i} a été modifié! Hash invalide.")
                return False
            
            # Vérifier le lien avec le bloc précédent
            if current_block.previous_hash != previous_block.hash:
                print(f"❌ Bloc {i} n'est pas lié correctement!")
                return False
            
            # Vérifier la difficulté du PoW
            if not current_block.hash.startswith('0' * self.difficulty):
                print(f"❌ Bloc {i} n'a pas un PoW valide!")
                return False
        
        print("✓ Blockchain valide!")
        return True
    
    def display_chain(self):
        """Affiche tous les blocs de la chaîne"""
        print("\n" + "="*70)
        print("BLOCKCHAIN COMPLÈTE")
        print("="*70)
        
        for block in self.chain:
            print(f"\n{'─'*70}")
            print(f"📦 BLOC {block.index}")
            print(f"{'─'*70}")
            print(f"⏰ Timestamp    : {block.timestamp}")
            print(f"🔗 Hash         : {block.hash}")
            print(f"🔗 Hash Précédent: {block.previous_hash}")
            print(f"🎲 Nonce        : {block.nonce}")
            print(f"📋 Transactions : {len(block.transactions)}")
            
            if block.transactions:
                print(f"\n   Détails des transactions:")
                for i, tx in enumerate(block.transactions, 1):
                    print(f"   {i}. {tx['from']} -> {tx['to']}: {tx['amount']}")
        
        print(f"\n{'='*70}")
        print(f"Nombre total de blocs: {len(self.chain)}")
        print(f"{'='*70}\n")
    
    def get_balance(self, address):
        """Calcule le solde d'une adresse"""
        balance = 0
        
        for block in self.chain:
            for transaction in block.transactions:
                if transaction['from'] == address:
                    balance -= transaction['amount']
                if transaction['to'] == address:
                    balance += transaction['amount']
        
        return balance
    
    # ========== PARTIE II: GESTION DES NŒUDS ==========
    
    def register_node(self, address):
        """Ajoute un nouveau nœud à la liste des nœuds"""
        parsed_url = urlparse(address)
        if parsed_url.netloc:
            self.nodes.add(parsed_url.netloc)
        elif parsed_url.path:
            self.nodes.add(parsed_url.path)
        else:
            raise ValueError('URL invalide')
        
        print(f"✓ Nœud ajouté: {parsed_url.netloc or parsed_url.path}")
    
    def is_valid_chain(self, chain):
        """Vérifie si une chaîne donnée est valide"""
        for i in range(1, len(chain)):
            current_block = chain[i]
            previous_block = chain[i-1]
            
            if current_block.hash != current_block.calculate_hash():
                return False
            
            if current_block.previous_hash != previous_block.hash:
                return False
            
            if not current_block.hash.startswith('0' * self.difficulty):
                return False
        
        return True
    
    def resolve_conflicts(self):
        """
        Algorithme de consensus
        Remplace la chaîne par la plus longue trouvée dans le réseau
        """
        neighbors = self.nodes
        new_chain = None
        max_length = len(self.chain)
        
        print(f"\n🔄 Résolution de conflits...")
        print(f"   Longueur actuelle: {max_length}")
        print(f"   Vérification de {len(neighbors)} nœud(s)...")
        
        # Vérifier toutes les chaînes des nœuds du réseau
        for node in neighbors:
            try:
                response = requests.get(f'http://{node}/chain', timeout=5)
                
                if response.status_code == 200:
                    length = response.json()['length']
                    chain_data = response.json()['chain']
                    
                    print(f"   Nœud {node}: longueur {length}")
                    
                    # Reconstruire la chaîne
                    chain = []
                    for block_data in chain_data:
                        block = Block(
                            block_data['index'],
                            block_data['transactions'],
                            block_data['timestamp'],
                            block_data['previous_hash'],
                            block_data['nonce']
                        )
                        block.hash = block_data['hash']
                        chain.append(block)
                    
                    # Vérifier si la chaîne est plus longue et valide
                    if length > max_length and self.is_valid_chain(chain):
                        max_length = length
                        new_chain = chain
                        print(f"   ✓ Chaîne plus longue et valide trouvée!")
            except Exception as e:
                print(f"   ✗ Erreur avec le nœud {node}: {str(e)}")
                continue
        
        # Remplacer la chaîne si une plus longue est trouvée
        if new_chain:
            self.chain = new_chain
            print(f"\n✓ Chaîne remplacée! Nouvelle longueur: {len(self.chain)}")
            return True
        
        print(f"\n✓ Notre chaîne est autoritaire")
        return False


# ========== TESTS DE LA BLOCKCHAIN ==========

def test_blockchain():
    """Fonction de test pour la blockchain"""
    print("\n" + "="*70)
    print("TEST DE LA BLOCKCHAIN")
    print("="*70 + "\n")
    
    # Créer la blockchain
    my_blockchain = Blockchain()
    
    # Ajouter des transactions
    print("\n--- Ajout de transactions ---")
    my_blockchain.add_transaction("Alice", "Bob", 50)
    my_blockchain.add_transaction("Bob", "Charlie", 25)
    my_blockchain.add_transaction("Charlie", "Alice", 10)
    
    # Miner le premier bloc
    print("\n--- Minage du Bloc 1 ---")
    my_blockchain.mine_pending_transactions("Miner1")
    
    # Ajouter plus de transactions
    print("\n--- Ajout de nouvelles transactions ---")
    my_blockchain.add_transaction("Alice", "Bob", 30)
    my_blockchain.add_transaction("Bob", "Charlie", 15)
    
    # Miner le deuxième bloc
    print("\n--- Minage du Bloc 2 ---")
    my_blockchain.mine_pending_transactions("Miner2")
    
    # Afficher la blockchain complète
    my_blockchain.display_chain()
    
    # Vérifier la validité
    print("\n--- Validation de la Blockchain ---")
    is_valid = my_blockchain.is_chain_valid()
    
    # Afficher les soldes
    print("\n--- Soldes des Comptes ---")
    for address in ["Alice", "Bob", "Charlie", "Miner1", "Miner2"]:
        balance = my_blockchain.get_balance(address)
        print(f"{address}: {balance} unités")
    
    # Test de falsification
    print("\n--- Test de Falsification ---")
    print("Tentative de modification du bloc 1...")
    my_blockchain.chain[1].transactions[0]['amount'] = 1000
    my_blockchain.is_chain_valid()
    
    return my_blockchain


if __name__ == '__main__':
    # Lancer les tests
    blockchain = test_blockchain()
    
    print("\n✓ Tests terminés!")
    print("Pour utiliser l'API REST, exécutez 'blockchain_api.py'\n")