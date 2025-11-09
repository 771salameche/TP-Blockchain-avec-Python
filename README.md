# 🔗 Blockchain Python - TP Fondamentaux de la Blockchain

## 📋 Description

Implémentation complète d'une blockchain en Python avec:
- ✅ Proof of Work (PoW)
- ✅ Transactions et Mining
- ✅ API REST avec Flask
- ✅ Système décentralisé multi-nœuds
- ✅ Algorithme de consensus

## 📦 Installation

### 1. Cloner ou télécharger les fichiers

Vous devez avoir les fichiers suivants:
- `blockchain.py` - Core de la blockchain
- `blockchain_api.py` - API REST
- `test_nodes.py` - Tests multi-nœuds
- `requirements.txt` - Dépendances
- `README.md` - Ce fichier

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

Ou manuellement:
```bash
pip install flask requests
```

## 🚀 Utilisation

### Mode 1: Test Simple (sans API)

Pour tester la blockchain de base:

```bash
python blockchain.py
```

Cela va:
- Créer une blockchain
- Ajouter des transactions
- Miner des blocs
- Afficher la chaîne complète
- Valider l'intégrité

### Mode 2: API REST (un seul nœud)

Lancer le serveur API:

```bash
python blockchain_api.py
```

Le serveur démarre sur `http://localhost:5000`

### Mode 3: Multi-Nœuds (décentralisé)

**Terminal 1:**
```bash
python blockchain_api.py 5000
```

**Terminal 2:**
```bash
python blockchain_api.py 5001
```

**Terminal 3:**
```bash
python blockchain_api.py 5002
```

Puis dans un **Terminal 4**, lancer les tests:
```bash
python test_nodes.py
```

## 📡 Endpoints de l'API

### Informations Générales

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/` | Documentation de l'API |
| GET | `/chain` | Afficher la blockchain complète |
| GET | `/validate` | Valider l'intégrité de la chaîne |
| GET | `/stats` | Statistiques de la blockchain |

### Transactions

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/transactions/new` | Créer une transaction |
| GET | `/transactions/pending` | Voir les transactions en attente |

**Exemple:**
```bash
curl -X POST http://localhost:5000/transactions/new \
  -H "Content-Type: application/json" \
  -d '{"sender":"Alice","recipient":"Bob","amount":50}'
```

### Mining

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/mine` | Miner un nouveau bloc |

**Exemple:**
```bash
curl -X POST http://localhost:5000/mine \
  -H "Content-Type: application/json" \
  -d '{"miner_address":"Miner1"}'
```

### Soldes

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/balance/<address>` | Solde d'une adresse |
| GET | `/balances` | Tous les soldes |

**Exemple:**
```bash
curl http://localhost:5000/balance/Alice
```

### Nœuds (Partie II)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/nodes/register` | Enregistrer des nœuds |
| GET | `/nodes/list` | Lister les nœuds |
| GET | `/nodes/resolve` | Consensus (synchronisation) |

**Exemple:**
```bash
curl -X POST http://localhost:5000/nodes/register \
  -H "Content-Type: application/json" \
  -d '{"nodes":["http://localhost:5001","http://localhost:5002"]}'
```

## 🧪 Scénario de Test Complet

### 1. Lancer trois nœuds

```bash
# Terminal 1
python blockchain_api.py 5000

# Terminal 2
python blockchain_api.py 5001

# Terminal 3
python blockchain_api.py 5002
```

### 2. Créer des transactions sur le nœud 1

```bash
curl -X POST http://localhost:5000/transactions/new \
  -H "Content-Type: application/json" \
  -d '{"sender":"Alice","recipient":"Bob","amount":50}'

curl -X POST http://localhost:5000/transactions/new \
  -H "Content-Type: application/json" \
  -d '{"sender":"Bob","recipient":"Charlie","amount":25}'
```

### 3. Miner sur le nœud 1

```bash
curl -X POST http://localhost:5000/mine \
  -H "Content-Type: application/json" \
  -d '{"miner_address":"Miner1"}'
```

### 4. Vérifier la longueur des chaînes

```bash
# Nœud 1 (devrait avoir 2 blocs)
curl http://localhost:5000/chain | grep length

# Nœud 2 (devrait avoir 1 bloc - genesis)
curl http://localhost:5001/chain | grep length

# Nœud 3 (devrait avoir 1 bloc - genesis)
curl http://localhost:5002/chain | grep length
```

### 5. Enregistrer les nœuds

```bash
# Le nœud 2 enregistre le nœud 1
curl -X POST http://localhost:5001/nodes/register \
  -H "Content-Type: application/json" \
  -d '{"nodes":["http://localhost:5000"]}'

# Le nœud 3 enregistre le nœud 1
curl -X POST http://localhost:5002/nodes/register \
  -H "Content-Type: application/json" \
  -d '{"nodes":["http://localhost:5000"]}'
```

### 6. Synchroniser via consensus

```bash
# Le nœud 2 se synchronise
curl http://localhost:5001/nodes/resolve

# Le nœud 3 se synchronise
curl http://localhost:5002/nodes/resolve
```

### 7. Vérifier que tous les nœuds ont la même chaîne

```bash
curl http://localhost:5000/chain | grep length
curl http://localhost:5001/chain | grep length
curl http://localhost:5002/chain | grep length
```

Tous devraient maintenant afficher `"length": 2`

## 🔑 Concepts Clés

### Proof of Work (PoW)
- Difficulté: 4 zéros au début du hash
- Le mineur doit trouver un nonce valide
- Protection contre la falsification

### Récompense de Minage
- 1 unité par bloc miné
- Envoyée automatiquement au mineur

### Consensus
- Règle: la chaîne la plus longue gagne
- Synchronisation automatique entre nœuds
- Validation de l'intégrité avant adoption

### Validation
- Vérification des hash
- Vérification des liens entre blocs
- Vérification du PoW

## 📊 Structure d'un Bloc

```json
{
  "index": 1,
  "timestamp": 1699999999.999,
  "transactions": [
    {
      "from": "Alice",
      "to": "Bob",
      "amount": 50,
      "timestamp": 1699999999.999
    }
  ],
  "previous_hash": "0000abc...",
  "hash": "0000def...",
  "nonce": 123456
}
```

## 🛠️ Personnalisation

### Modifier la difficulté

Dans `blockchain.py`:
```python
self.difficulty = 4  # Changer ce nombre (2-6 recommandé)
```

### Modifier la récompense

Dans `blockchain.py`:
```python
self.mining_reward = 1  # Changer ce nombre
```

### Changer le port

```bash
python blockchain_api.py 8080  # Utilise le port 8080
```

## ⚠️ Notes Importantes

1. **Performance**: Plus la difficulté est élevée, plus le minage est lent
2. **Sécurité**: Dans un vrai système, ajouter l'authentification des transactions
3. **Scalabilité**: Pour une vraie blockchain, utiliser une base de données
4. **Réseau**: Les nœuds doivent être accessibles entre eux

## 📝 Points Clés pour le TP

### Partie I - Réalisée ✅
- [x] Classe Block avec hash SHA256
- [x] Classe Blockchain
- [x] Proof of Work avec difficulté
- [x] Système de mining avec récompense
- [x] Validation de la chaîne
- [x] API REST complète

### Partie II - Réalisée ✅
- [x] Gestion des nœuds
- [x] Enregistrement des nœuds voisins
- [x] Algorithme de consensus
- [x] Synchronisation automatique
- [x] Test multi-nœuds

## 🐛 Dépannage

### Erreur: "Address already in use"
Le port est déjà utilisé. Utilisez un port différent:
```bash
python blockchain_api.py 5003
```

### Les nœuds ne se synchronisent pas
- Vérifiez que tous les serveurs sont lancés
- Vérifiez les URLs d'enregistrement
- Vérifiez les pare-feu

### Le minage est trop lent
Réduisez la difficulté dans `blockchain.py`:
```python
self.difficulty = 2  # Au lieu de 4
```

## 📚 Ressources

- Documentation Python: https://docs.python.org
- Flask Documentation: https://flask.palletsprojects.com
- SHA256: https://en.wikipedia.org/wiki/SHA-2

## 👨‍🎓 Auteur

TP réalisé pour le module "Fondamentaux de la Blockchain (M356)"
- Filière: Sciences des Données, Big Data & IA
- École: ENSA Tétouan
- Année: 2025-2026

## 📄 Licence

Ce projet est à usage éducatif uniquement.