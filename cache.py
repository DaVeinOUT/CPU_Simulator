"""
cache.py
========
Simule une mémoire cache placée entre le CPU et la mémoire principale.

Le cache stocke des copies de données pour un accès plus rapide. On implémente :
  - les concepts de cache HIT et cache MISS
  - une politique de remplacement FIFO (First In, First Out)
  - une politique d'écriture write-through (écriture simultanée cache + mémoire)
  - la possibilité d'activer / désactiver / vider le cache (instruction CACHE)
"""


class Cache:
    """Cache à correspondance complète (fully associative) avec politique FIFO."""

    # Le cache est beaucoup plus rapide que la mémoire principale
    ACCESS_TIME = 1.0
    # Nombre de blocs disponibles dans le cache
    NUM_BLOCKS = 4

    def __init__(self, memory_bus):
        # Référence vers la mémoire principale (pour les cache miss et write-through)
        self.memory_bus = memory_bus
        # Chaque bloc contient un tag (adresse mémoire) et une donnée
        self.blocks = [{"tag": None, "data": None} for _ in range(self.NUM_BLOCKS)]
        # Index FIFO : pointe sur le prochain bloc à remplacer
        self.fifo_index = 0
        # État du cache : activé ou non
        self.enabled = False
        # Statistiques
        self.hits = 0
        self.misses = 0
        self.exec_time = 0.0

    def set_status(self, code):
        """
        Gère l'instruction CACHE selon le code reçu :
          - 0 : désactive le cache
          - 1 : active le cache
          - 2 : vide (flush) le cache
        """
        if code == 0:
            self.enabled = False
            print("[Cache] Cache DÉSACTIVÉ")
        elif code == 1:
            self.enabled = True
            print("[Cache] Cache ACTIVÉ")
        elif code == 2:
            self.flush()
            print("[Cache] Cache VIDÉ (flush)")
        else:
            print(f"[Cache] Code CACHE invalide : {code}")

    def flush(self):
        """Réinitialise tous les blocs du cache."""
        self.blocks = [{"tag": None, "data": None} for _ in range(self.NUM_BLOCKS)]
        self.fifo_index = 0

    def get_entry(self, address):
        """Cherche une adresse dans le cache. Retourne le bloc si trouvé, sinon None."""
        for block in self.blocks:
            if block["tag"] == address:
                return block
        return None

    def replace_entry(self, address, value):
        """Remplace un bloc selon la politique FIFO."""
        self.blocks[self.fifo_index] = {"tag": address, "data": value}
        self.fifo_index = (self.fifo_index + 1) % self.NUM_BLOCKS

    def read(self, address):
        """
        Lit une valeur à une adresse donnée.
        Si le cache est désactivé, on lit directement en mémoire.
        Sinon, on tente un cache hit, et en cas de miss on charge depuis la mémoire.
        """
        # Si le cache est désactivé, accès direct à la mémoire principale
        if not self.enabled:
            return self.memory_bus.read(address)

        self.exec_time += self.ACCESS_TIME
        entry = self.get_entry(address)

        if entry is not None:
            # Cache HIT : la donnée est déjà dans le cache
            self.hits += 1
            print(f"[Cache] HIT à l'adresse {address} -> {entry['data']}")
            return entry["data"]
        else:
            # Cache MISS : on doit aller chercher en mémoire principale
            self.misses += 1
            print(f"[Cache] MISS à l'adresse {address}")
            value = self.memory_bus.read(address)
            self.replace_entry(address, value)
            return value

    def write(self, address, value):
        """
        Écrit une valeur à une adresse donnée (politique write-through).
        La donnée est écrite dans le cache ET dans la mémoire principale.
        """
        if not self.enabled:
            self.memory_bus.write(address, value)
            return

        self.exec_time += self.ACCESS_TIME
        entry = self.get_entry(address)
        if entry is not None:
            # L'adresse est déjà dans le cache : on met à jour
            entry["data"] = value
        else:
            # Sinon, on insère via la politique de remplacement
            self.replace_entry(address, value)

        # Write-through : on écrit aussi en mémoire principale
        self.memory_bus.write(address, value)

    def get_exec_time(self):
        """Retourne le temps total (cache + mémoire principale)."""
        return self.exec_time + self.memory_bus.get_exec_time()

    def print_stats(self):
        """Affiche les statistiques du cache."""
        total = self.hits + self.misses
        ratio = (self.hits / total * 100) if total > 0 else 0
        print("\n--- Statistiques du Cache ---")
        print(f"Cache hits   : {self.hits}")
        print(f"Cache misses : {self.misses}")
        print(f"Taux de hit  : {ratio:.1f}%")
