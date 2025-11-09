import requests
import json
import time

"""
Script de test pour la blockchain avec plusieurs nœuds
Assurez-vous de lancer plusieurs instances de blockchain_api.py sur différents ports:

Terminal 1: python blockchain_api.py 5000
Terminal 2: python blockchain_api.py 5001
Terminal 3: python blockchain_api.py 5002
"""

BASE_URLS = [
    'http://localhost:5000',
    'http://localhost:5001',
    'http://localhost:5002'
]


def print_section(title):
    """Affiche un titre de section"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def print_response(response):
    """Affiche une réponse formatée"""
    try:
        data = response.json()
        print(json.dumps(data, indent=2, ensure_ascii=False))
    except:
        print(response.text)
    print()


def test_basic_operations():
    """Test les opérations de base sur le nœud principal"""
    print_section("TEST 1: OPÉRATIONS DE BASE (Nœud 5000)")
    
    node = BASE_URLS[0]
    
    # 1. Ajouter des transactions
    print("📝 Ajout de transactions...")
    transactions = [
        {"sender": "Alice", "recipient": "Bob", "amount": 50},
        {"sender": "Bob", "recipient": "Charlie", "amount": 25},
        {"sender": "Charlie", "recipient": "Alice", "amount": 10}
    ]
    
    for tx in transactions:
        response = requests.post(f'{node}/transactions/new', json=tx)
        print(f"  ✓ Transaction: {tx['sender']} -> {tx['recipient']}: {tx['amount']}")
    
    # 2. Miner un bloc
    print("\n⛏️  Minage du bloc...")
    response = requests.post(f'{node}/mine', json={'miner_address': 'Miner1'})
    print_response(response)
    
    # 3. Afficher la chaîne
    print("🔗 Blockchain actuelle:")
    response = requests.get(f'{node}/chain')
    data = response.json()
    print(f"  Nombre de blocs: {data['length']}")
    
    # 4. Afficher les soldes
    print("\n💰 Soldes:")
    response = requests.get(f'{node}/balances')
    print_response(response)


def test_node_registration():
    """Test l'enregistrement des nœuds"""
    print_section("TEST 2: ENREGISTREMENT DES NŒUDS")
    
    # Enregistrer les nœuds entre eux
    print("📡 Enregistrement des nœuds...")
    
    # Nœud 0 connaît les nœuds 1 et 2
    print("\nNœud 5000 enregistre 5001 et 5002:")
    response = requests.post(
        f'{BASE_URLS[0]}/nodes/register',
        json={'nodes': [BASE_URLS[1], BASE_URLS[2]]}
    )
    print_response(response)
    
    # Nœud 1 connaît les nœuds 0 et 2
    print("Nœud 5001 enregistre 5000 et 5002:")
    response = requests.post(
        f'{BASE_URLS[1]}/nodes/register',
        json={'nodes': [BASE_URLS[0], BASE_URLS[2]]}
    )
    print_response(response)
    
    # Nœud 2 connaît les nœuds 0 et 1
    print("Nœud 5002 enregistre 5000 et 5001:")
    response = requests.post(
        f'{BASE_URLS[2]}/nodes/register',
        json={'nodes': [BASE_URLS[0], BASE_URLS[1]]}
    )
    print_response(response)


def test_consensus():
    """Test l'algorithme de consensus"""
    print_section("TEST 3: ALGORITHME DE CONSENSUS")
    
    # Ajouter des transactions et miner sur le nœud 0
    print("⛏️  Minage de blocs supplémentaires sur le nœud 5000...")
    
    for i in range(2):
        # Ajouter une transaction
        tx = {"sender": f"User{i}", "recipient": f"User{i+1}", "amount": 10 * (i+1)}
        requests.post(f'{BASE_URLS[0]}/transactions/new', json=tx)
        print(f"  Transaction ajoutée: {tx}")
        
        # Miner
        response = requests.post(
            f'{BASE_URLS[0]}/mine',
            json={'miner_address': f'Miner{i+2}'}
        )
        print(f"  ✓ Bloc {i+2} miné")
        time.sleep(1)
    
    # Vérifier les longueurs des chaînes
    print("\n📊 Longueurs des chaînes AVANT consensus:")
    for i, url in enumerate(BASE_URLS):
        try:
            response = requests.get(f'{url}/chain')
            length = response.json()['length']
            print(f"  Nœud {5000+i}: {length} blocs")
        except:
            print(f"  Nœud {5000+i}: Non disponible")
    
    # Résoudre les conflits sur les nœuds 1 et 2
    print("\n🔄 Résolution des conflits...")
    
    for i in [1, 2]:
        print(f"\n  Nœud {5000+i}:")
        try:
            response = requests.get(f'{BASE_URLS[i]}/nodes/resolve')
            print_response(response)
        except Exception as e:
            print(f"    Erreur: {e}")
    
    # Vérifier les longueurs après consensus
    print("📊 Longueurs des chaînes APRÈS consensus:")
    for i, url in enumerate(BASE_URLS):
        try:
            response = requests.get(f'{url}/chain')
            length = response.json()['length']
            print(f"  Nœud {5000+i}: {length} blocs")
        except:
            print(f"  Nœud {5000+i}: Non disponible")


def test_validation():
    """Test la validation de la blockchain"""
    print_section("TEST 4: VALIDATION DE LA BLOCKCHAIN")
    
    for i, url in enumerate(BASE_URLS):
        try:
            print(f"Nœud {5000+i}:")
            response = requests.get(f'{url}/validate')
            print_response(response)
        except Exception as e:
            print(f"  Erreur: {e}\n")


def test_statistics():
    """Affiche les statistiques de tous les nœuds"""
    print_section("TEST 5: STATISTIQUES")
    
    for i, url in enumerate(BASE_URLS):
        try:
            print(f"📊 Nœud {5000+i}:")
            response = requests.get(f'{url}/stats')
            print_response(response)
        except Exception as e:
            print(f"  Erreur: {e}\n")


def check_nodes_availability():
    """Vérifie que tous les nœuds sont disponibles"""
    print_section("VÉRIFICATION DE LA DISPONIBILITÉ DES NŒUDS")
    
    available_nodes = []
    
    for i, url in enumerate(BASE_URLS):
        try:
            response = requests.get(f'{url}/', timeout=2)
            if response.status_code == 200:
                print(f"✓ Nœud {5000+i} est disponible")
                available_nodes.append(url)
            else:
                print(f"✗ Nœud {5000+i} a répondu avec le code {response.status_code}")
        except Exception as e:
            print(f"✗ Nœud {5000+i} n'est pas disponible: {e}")
    
    print(f"\n{len(available_nodes)}/{len(BASE_URLS)} nœuds disponibles")
    
    if len(available_nodes) < len(BASE_URLS):
        print("\n⚠️  ATTENTION: Tous les nœuds ne sont pas disponibles!")
        print("   Assurez-vous de lancer les serveurs avec:")
        for i in range(len(BASE_URLS)):
            print(f"   Terminal {i+1}: python blockchain_api.py {5000+i}")
        return False
    
    return True


def run_all_tests():
    """Lance tous les tests"""
    print("\n" + "="*70)
    print("  🧪 SUITE DE TESTS COMPLÈTE - BLOCKCHAIN MULTI-NŒUDS")
    print("="*70)
    
    # Vérifier la disponibilité
    if not check_nodes_availability():
        print("\n❌ Tests annulés: tous les nœuds ne sont pas disponibles\n")
        return
    
    try:
        # Test 1: Opérations de base
        test_basic_operations()
        time.sleep(2)
        
        # Test 2: Enregistrement des nœuds
        test_node_registration()
        time.sleep(2)
        
        # Test 3: Consensus
        test_consensus()
        time.sleep(2)
        
        # Test 4: Validation
        test_validation()
        time.sleep(1)
        
        # Test 5: Statistiques
        test_statistics()
        
        print_section("✅ TOUS LES TESTS TERMINÉS AVEC SUCCÈS!")
        
    except Exception as e:
        print(f"\n❌ Erreur durant les tests: {e}\n")


if __name__ == '__main__':
    run_all_tests()