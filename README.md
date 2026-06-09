# 🖥️ Simulateur CPU MIPS

Un simulateur de processeur écrit en Python qui reproduit le fonctionnement d'un CPU : exécution d'instructions MIPS, hiérarchie mémoire (cache + mémoire principale), gestion des registres et mesure du temps d'exécution.

Ce projet a été réalisé dans le cadre du **Computer Science Career Path** (module Computer Architecture) pour illustrer concrètement le fonctionnement interne d'un processeur.

---

## 📋 Sommaire

- [Fonctionnalités](#-fonctionnalités)
- [Architecture](#-architecture)
- [Installation](#-installation)
- [Utilisation](#-utilisation)
- [Jeu d'instructions](#-jeu-dinstructions-mips)
- [Format des fichiers d'entrée](#-format-des-fichiers-dentrée)
- [Exemple de sortie](#-exemple-de-sortie)
- [Tests](#-tests)
- [Concepts illustrés](#-concepts-illustrés)

---

## ✨ Fonctionnalités

- **11 instructions MIPS** : arithmétique, logique, contrôle de flux et accès mémoire
- **Hiérarchie mémoire réaliste** : cache rapide devant une mémoire principale lente
- **Cache configurable** : politique de remplacement FIFO, write-through, activation/désactivation/flush
- **Statistiques** : taux de hit/miss du cache, temps d'exécution simulé en nanosecondes
- **CLI interactive** : exécution complète ou pas à pas, inspection des registres et de la mémoire
- **Suite de tests** : 22 tests unitaires couvrant chaque composant et chaque instruction

---

## 🏗️ Architecture

Le système est organisé en trois couches, du plus lent au plus rapide :

```
┌─────────────┐     ┌───────────┐     ┌──────────────┐
│     CPU     │ --> │   Cache   │ --> │  MemoryBus   │
│ (registres) │     │  (FIFO)   │     │ (mémoire RAM)│
└─────────────┘     └───────────┘     └──────────────┘
   exécute            ~1 ns              ~100 ns
```

| Fichier | Rôle |
|---------|------|
| `cpu.py` | Le processeur : registres, compteur de programme (PC), exécution des instructions |
| `cache.py` | Mémoire cache : hit/miss, remplacement FIFO, write-through |
| `memory_bus.py` | Mémoire principale : lecture/écriture par adresse |
| `main.py` | Point d'entrée : CLI et orchestration du système |
| `test_cpu.py` | Tests unitaires |

---

## 🚀 Installation

Aucune dépendance externe — uniquement la bibliothèque standard Python.

```bash
# Cloner le dépôt
git clone https://github.com/<votre-utilisateur>/cpu-simulator.git
cd cpu-simulator

# Vérifier la version de Python (3.8+ recommandé)
python3 --version
```

---

## 💻 Utilisation

### Exécution simple

Lance le programme par défaut (`instruction_input.txt` + `data_input.txt`) :

```bash
python3 main.py
```

### Avec des fichiers personnalisés

```bash
python3 main.py -i mon_programme.txt -d mes_donnees.txt
```

### Mode interactif

```bash
python3 main.py --interactive
```

Le menu interactif permet de :
1. Exécuter le programme complet
2. Avancer pas à pas (une instruction à la fois)
3. Afficher les registres
4. Afficher la mémoire
5. Afficher les statistiques du cache
6. Réinitialiser le système

---

## 📖 Jeu d'instructions MIPS

| Instruction | Format | Description |
|-------------|--------|-------------|
| `ADD`   | `ADD Rd, Rs, Rt`     | `Rd = Rs + Rt` |
| `ADDI`  | `ADDI Rt, Rs, immd`  | `Rt = Rs + immédiat` |
| `SUB`   | `SUB Rd, Rs, Rt`     | `Rd = Rs - Rt` |
| `SLT`   | `SLT Rd, Rs, Rt`     | `Rd = 1 si Rs < Rt, sinon 0` |
| `BNE`   | `BNE Rs, Rt, offset` | Saut si `Rs != Rt` |
| `J`     | `J target`           | Saut inconditionnel |
| `JAL`   | `JAL target`         | Saut avec sauvegarde de l'adresse de retour dans R7 |
| `LW`    | `LW Rt, offset, Rs`  | `Rt = MEM[Rs + offset]` |
| `SW`    | `SW Rt, offset, Rs`  | `MEM[Rs + offset] = Rt` |
| `CACHE` | `CACHE code`         | `0` = désactive, `1` = active, `2` = vide le cache |
| `HALT`  | `HALT`               | Arrête l'exécution |

> **Note :** le registre `R0` est constant et vaut toujours `0` (convention MIPS).

---

## 📄 Format des fichiers d'entrée

### `data_input.txt` — valeurs initiales de la mémoire

Format : `<ADRESSE>,<VALEUR>`

```
0,10
1,20
2,30
```

### `instruction_input.txt` — programme à exécuter

Format : `<INSTRUCTION>,<ARG_1>,...,<ARG_n>`

```
CACHE,1
LW,R1,0,R0
LW,R2,1,R0
ADD,R3,R1,R2
HALT
```

---

## 🖨️ Exemple de sortie

```
==================================================
   SIMULATEUR CPU - DÉMARRAGE
==================================================
[MemoryBus] Données initiales chargées : {0: 10, 1: 20, ...}
[CPU] 18 instructions chargées.

--- Exécution du programme ---
[PC=0] CACHE 1
[Cache] Cache ACTIVÉ
[PC=1] LW R1,0,R0
[Cache] MISS à l'adresse 0
[MemoryBus] Lecture à l'adresse 0 -> 10
...

--- État des registres ---
R1 = 10
R2 = 20
R3 = 30
R4 = 130
R5 = 120

--- Statistiques du Cache ---
Cache hits   : 1
Cache misses : 2
Taux de hit  : 33.3%

--- Temps d'exécution total ---
304.00 nanosecondes
==================================================
```

---

## 🧪 Tests

La suite de tests couvre les trois composants et chaque instruction individuellement.

```bash
python3 -m unittest test_cpu.py -v
```

Résultat attendu :

```
Ran 22 tests in 0.002s

OK
```

**Couverture des tests :**
- `TestMemoryBus` — lecture/écriture, adresses vides, temps d'accès
- `TestCache` — hit/miss, FIFO, flush, write-through, cache désactivé
- `TestCPUInstructions` — chaque instruction MIPS + protection de R0
- `TestFullProgram` — test d'intégration d'un programme complet

---

## 🎓 Concepts illustrés

Ce projet met en pratique des notions fondamentales d'architecture des ordinateurs :

- **Jeu d'instructions (ISA)** : décodage et exécution d'instructions MIPS
- **Hiérarchie mémoire** : compromis vitesse/coût entre cache et mémoire principale
- **Politiques de cache** : remplacement FIFO, écriture write-through
- **Cycle d'exécution** : fetch → decode → execute via le compteur de programme
- **Programmation orientée objet** : séparation claire des responsabilités entre classes

---

## 📝 Licence

Projet réalisé à des fins éducatives dans le cadre d'un portfolio.
