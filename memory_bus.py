"""
memory_bus.py
=============
Simule le bus mémoire (mémoire principale / RAM) de notre CPU.

La mémoire principale est l'endroit où les données sont stockées de façon
persistante pendant l'exécution du programme. Contrairement au cache, son
accès est plus lent (simulé ici par un temps d'accès plus élevé).
"""


class MemoryBus:
    """Représente la mémoire principale, indexée par adresse entière."""

    # Temps d'accès simulé en nanosecondes (la RAM est lente comparée au cache)
    ACCESS_TIME = 100.0

    def __init__(self):
        # La mémoire est un dictionnaire {adresse: valeur}
        self.data = {}
        # Temps total passé à accéder à la mémoire
        self.exec_time = 0.0

    def load_initial_data(self, filepath):
        """
        Charge les valeurs initiales depuis un fichier texte.
        Chaque ligne suit le format : <ADRESSE>,<VALEUR>
        """
        with open(filepath, "r") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                address, value = line.split(",")
                self.data[int(address)] = int(value)
        print(f"[MemoryBus] Données initiales chargées : {self.data}")

    def read(self, address):
        """Lit la valeur stockée à une adresse mémoire donnée."""
        self.exec_time += self.ACCESS_TIME
        value = self.data.get(address, 0)
        print(f"[MemoryBus] Lecture à l'adresse {address} -> {value}")
        return value

    def write(self, address, value):
        """Écrit une valeur à une adresse mémoire donnée."""
        self.exec_time += self.ACCESS_TIME
        self.data[address] = value
        print(f"[MemoryBus] Écriture de {value} à l'adresse {address}")

    def get_exec_time(self):
        """Retourne le temps total d'accès à la mémoire."""
        return self.exec_time
