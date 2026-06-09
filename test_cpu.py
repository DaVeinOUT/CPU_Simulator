"""
test_cpu.py
===========
Tests unitaires pour le simulateur CPU.

On teste chaque composant (MemoryBus, Cache, CPU) ainsi que chaque
instruction MIPS individuellement, pour garantir la fiabilité du simulateur.

Lancer les tests avec :  python3 -m unittest test_cpu.py -v
"""

import unittest

from memory_bus import MemoryBus
from cache import Cache
from cpu import CPU


class TestMemoryBus(unittest.TestCase):
    """Tests de la mémoire principale."""

    def setUp(self):
        self.mem = MemoryBus()

    def test_write_then_read(self):
        self.mem.write(5, 42)
        self.assertEqual(self.mem.read(5), 42)

    def test_read_empty_address(self):
        # Une adresse non initialisée doit retourner 0
        self.assertEqual(self.mem.read(99), 0)

    def test_exec_time_increases(self):
        before = self.mem.get_exec_time()
        self.mem.read(0)
        self.assertGreater(self.mem.get_exec_time(), before)


class TestCache(unittest.TestCase):
    """Tests du cache (hit, miss, FIFO, write-through)."""

    def setUp(self):
        self.mem = MemoryBus()
        self.mem.write(0, 100)
        self.mem.write(1, 200)
        self.cache = Cache(self.mem)
        self.cache.set_status(1)  # On active le cache

    def test_cache_miss_then_hit(self):
        # Premier accès : MISS
        self.assertEqual(self.cache.read(0), 100)
        self.assertEqual(self.cache.misses, 1)
        # Deuxième accès : HIT
        self.assertEqual(self.cache.read(0), 100)
        self.assertEqual(self.cache.hits, 1)

    def test_cache_disabled_reads_memory(self):
        self.cache.set_status(0)  # Désactivé
        self.assertEqual(self.cache.read(1), 200)

    def test_flush_clears_cache(self):
        self.cache.read(0)  # Charge l'adresse 0
        self.cache.set_status(2)  # Flush
        # Après le flush, tous les blocs doivent être vides
        for block in self.cache.blocks:
            self.assertIsNone(block["tag"])

    def test_fifo_replacement(self):
        # On remplit le cache (4 blocs) puis on en ajoute un 5e
        for addr in range(5):
            self.mem.write(addr, addr * 10)
            self.cache.read(addr)
        # L'adresse 0 doit avoir été évincée (FIFO)
        self.assertIsNone(self.cache.get_entry(0))
        # L'adresse 4 doit être présente
        self.assertIsNotNone(self.cache.get_entry(4))

    def test_write_through(self):
        self.cache.write(2, 999)
        # La donnée doit être en mémoire principale aussi
        self.assertEqual(self.mem.read(2), 999)


class TestCPUInstructions(unittest.TestCase):
    """Tests de chaque instruction MIPS."""

    def setUp(self):
        self.mem = MemoryBus()
        self.mem.write(0, 10)
        self.mem.write(1, 20)
        self.cache = Cache(self.mem)
        self.cpu = CPU(self.cache)

    def test_add(self):
        self.cpu.set_register("R1", 5)
        self.cpu.set_register("R2", 7)
        self.cpu.execute("ADD", ["R3", "R1", "R2"])
        self.assertEqual(self.cpu.get_register("R3"), 12)

    def test_addi(self):
        self.cpu.set_register("R1", 5)
        self.cpu.execute("ADDI", ["R2", "R1", "10"])
        self.assertEqual(self.cpu.get_register("R2"), 15)

    def test_sub(self):
        self.cpu.set_register("R1", 20)
        self.cpu.set_register("R2", 8)
        self.cpu.execute("SUB", ["R3", "R1", "R2"])
        self.assertEqual(self.cpu.get_register("R3"), 12)

    def test_slt_true(self):
        self.cpu.set_register("R1", 3)
        self.cpu.set_register("R2", 9)
        self.cpu.execute("SLT", ["R3", "R1", "R2"])
        self.assertEqual(self.cpu.get_register("R3"), 1)

    def test_slt_false(self):
        self.cpu.set_register("R1", 9)
        self.cpu.set_register("R2", 3)
        self.cpu.execute("SLT", ["R3", "R1", "R2"])
        self.assertEqual(self.cpu.get_register("R3"), 0)

    def test_register_zero_is_protected(self):
        # R0 doit toujours rester à 0
        self.cpu.set_register("R0", 100)
        self.assertEqual(self.cpu.get_register("R0"), 0)

    def test_lw(self):
        self.cpu.execute("LW", ["R1", "0", "R0"])
        self.assertEqual(self.cpu.get_register("R1"), 10)

    def test_sw(self):
        self.cpu.set_register("R1", 77)
        self.cpu.execute("SW", ["R1", "5", "R0"])
        self.assertEqual(self.mem.read(5), 77)

    def test_bne_taken(self):
        # R1 != R2 -> le saut doit avoir lieu
        self.cpu.set_register("R1", 1)
        self.cpu.set_register("R2", 2)
        self.cpu.pc = 0
        self.cpu.execute("BNE", ["R1", "R2", "3"])
        # (PC + 1) + offset = (0 + 1) + 3 = 4
        self.assertEqual(self.cpu.pc, 4)

    def test_bne_not_taken(self):
        # R1 == R2 -> pas de saut, PC avance de 1
        self.cpu.set_register("R1", 5)
        self.cpu.set_register("R2", 5)
        self.cpu.pc = 0
        self.cpu.execute("BNE", ["R1", "R2", "3"])
        self.assertEqual(self.cpu.pc, 1)

    def test_jump(self):
        self.cpu.execute("J", ["10"])
        self.assertEqual(self.cpu.pc, 10)

    def test_jal(self):
        self.cpu.pc = 5
        self.cpu.execute("JAL", ["20"])
        self.assertEqual(self.cpu.get_register("R7"), 6)  # PC + 1
        self.assertEqual(self.cpu.pc, 20)

    def test_halt(self):
        self.cpu.execute("HALT", [])
        self.assertTrue(self.cpu.halted)


class TestFullProgram(unittest.TestCase):
    """Test d'intégration : un petit programme complet."""

    def test_simple_program(self):
        mem = MemoryBus()
        mem.write(0, 10)
        mem.write(1, 20)
        cache = Cache(mem)
        cpu = CPU(cache)

        # Programme : charge 10 et 20, les additionne dans R3
        cpu.instructions = [
            ["CACHE", "1"],
            ["LW", "R1", "0", "R0"],
            ["LW", "R2", "1", "R0"],
            ["ADD", "R3", "R1", "R2"],
            ["HALT"],
        ]
        cpu.run()

        self.assertEqual(cpu.get_register("R1"), 10)
        self.assertEqual(cpu.get_register("R2"), 20)
        self.assertEqual(cpu.get_register("R3"), 30)
        self.assertTrue(cpu.halted)


if __name__ == "__main__":
    unittest.main(verbosity=2)
