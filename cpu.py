"""
cpu.py
======
Le cœur du simulateur : la classe CPU.

Le CPU possède :
  - 32 registres (R0 à R31), R0 étant toujours constant à 0
  - un compteur de programme (PC) qui pointe sur l'instruction courante
  - un accès au cache (et donc indirectement à la mémoire principale)

Il exécute les instructions MIPS suivantes :
  ADD, ADDI, SUB, SLT, BNE, J, JAL, LW, SW, CACHE, HALT
"""


class CPU:
    """Simule un processeur exécutant un sous-ensemble du jeu d'instructions MIPS."""

    NUM_REGISTERS = 32

    def __init__(self, cache):
        # Accès au cache (et à la mémoire principale via le cache)
        self.cache = cache
        # 32 registres initialisés à 0. R0 reste toujours égal à 0.
        self.registers = [0] * self.NUM_REGISTERS
        # Compteur de programme : index de l'instruction courante
        self.pc = 0
        # Liste des instructions à exécuter (remplie par le chargeur)
        self.instructions = []
        # Drapeau d'arrêt (déclenché par HALT)
        self.halted = False

    # ------------------------------------------------------------------
    #  Gestion des registres
    # ------------------------------------------------------------------
    def _reg_index(self, reg_name):
        """Convertit un nom de registre ('R3') en index entier (3)."""
        return int(reg_name[1:])

    def get_register(self, reg_name):
        """Lit la valeur d'un registre."""
        return self.registers[self._reg_index(reg_name)]

    def set_register(self, reg_name, value):
        """
        Écrit une valeur dans un registre.
        Le registre R0 est protégé : il reste toujours égal à 0.
        """
        index = self._reg_index(reg_name)
        if index == 0:
            return  # R0 est en lecture seule (constante 0)
        self.registers[index] = value

    # ------------------------------------------------------------------
    #  Chargement du programme
    # ------------------------------------------------------------------
    def load_instructions(self, filepath):
        """
        Charge les instructions depuis un fichier texte.
        Chaque ligne suit le format : <INSTRUCTION>,<ARG_1>,...,<ARG_n>
        """
        with open(filepath, "r") as file:
            for line in file:
                line = line.strip()
                if not line:
                    continue
                parts = line.split(",")
                self.instructions.append(parts)
        print(f"[CPU] {len(self.instructions)} instructions chargées.\n")

    # ------------------------------------------------------------------
    #  Boucle d'exécution principale
    # ------------------------------------------------------------------
    def run(self):
        """Exécute les instructions une par une jusqu'à HALT ou la fin."""
        while self.pc < len(self.instructions) and not self.halted:
            instruction = self.instructions[self.pc]
            opcode = instruction[0]
            args = instruction[1:]
            print(f"[PC={self.pc}] {opcode} {','.join(args)}")
            # On exécute l'instruction et on récupère le prochain PC
            self.execute(opcode, args)

        print("\n[CPU] Exécution terminée.")

    def execute(self, opcode, args):
        """Aiguille vers la bonne méthode selon l'opcode."""
        # Dictionnaire associant chaque opcode à sa méthode
        handlers = {
            "ADD": self._add,
            "ADDI": self._addi,
            "SUB": self._sub,
            "SLT": self._slt,
            "BNE": self._bne,
            "J": self._jump,
            "JAL": self._jal,
            "LW": self._lw,
            "SW": self._sw,
            "CACHE": self._cache,
            "HALT": self._halt,
        }

        handler = handlers.get(opcode)
        if handler is None:
            print(f"[CPU] Opcode inconnu : {opcode}")
            self.pc += 1
            return

        handler(args)

    # ------------------------------------------------------------------
    #  Instructions arithmétiques et logiques
    # ------------------------------------------------------------------
    def _add(self, args):
        """ADD Rd, Rs, Rt  ->  Rd = Rs + Rt"""
        rd, rs, rt = args
        result = self.get_register(rs) + self.get_register(rt)
        self.set_register(rd, result)
        self.pc += 1

    def _addi(self, args):
        """ADDI Rt, Rs, immd  ->  Rt = Rs + immd"""
        rt, rs, immd = args
        result = self.get_register(rs) + int(immd)
        self.set_register(rt, result)
        self.pc += 1

    def _sub(self, args):
        """SUB Rd, Rs, Rt  ->  Rd = Rs - Rt"""
        rd, rs, rt = args
        result = self.get_register(rs) - self.get_register(rt)
        self.set_register(rd, result)
        self.pc += 1

    def _slt(self, args):
        """SLT Rd, Rs, Rt  ->  Rd = 1 si Rs < Rt, sinon 0"""
        rd, rs, rt = args
        result = 1 if self.get_register(rs) < self.get_register(rt) else 0
        self.set_register(rd, result)
        self.pc += 1

    # ------------------------------------------------------------------
    #  Instructions de contrôle de flux
    # ------------------------------------------------------------------
    def _bne(self, args):
        """
        BNE Rs, Rt, offset
        Si Rs != Rt, on saute : PC = (PC + 1) + offset
        (On utilise +1 au lieu de +4 car notre PC indexe une liste, pas des octets.)
        """
        rs, rt, offset = args
        if self.get_register(rs) != self.get_register(rt):
            self.pc = (self.pc + 1) + int(offset)
        else:
            self.pc += 1

    def _jump(self, args):
        """J target  ->  PC = target"""
        target = int(args[0])
        self.pc = target

    def _jal(self, args):
        """
        JAL target
        Sauvegarde l'adresse de retour dans R7 puis saute à target.
        R7 = PC + 1 ; PC = target
        """
        target = int(args[0])
        self.set_register("R7", self.pc + 1)
        self.pc = target

    # ------------------------------------------------------------------
    #  Instructions d'accès mémoire
    # ------------------------------------------------------------------
    def _lw(self, args):
        """
        LW Rt, offset, Rs  ->  Rt = MEM[Rs + offset]
        Charge un mot depuis la mémoire vers un registre.
        """
        rt, offset, rs = args
        address = self.get_register(rs) + int(offset)
        value = self.cache.read(address)
        self.set_register(rt, value)
        self.pc += 1

    def _sw(self, args):
        """
        SW Rt, offset, Rs  ->  MEM[Rs + offset] = Rt
        Stocke la valeur d'un registre en mémoire.
        """
        rt, offset, rs = args
        address = self.get_register(rs) + int(offset)
        value = self.get_register(rt)
        self.cache.write(address, value)
        self.pc += 1

    # ------------------------------------------------------------------
    #  Instructions système
    # ------------------------------------------------------------------
    def _cache(self, args):
        """CACHE code  ->  active (1), désactive (0) ou vide (2) le cache"""
        code = int(args[0])
        self.cache.set_status(code)
        self.pc += 1

    def _halt(self, args):
        """HALT  ->  arrête l'exécution du programme"""
        self.halted = True

    # ------------------------------------------------------------------
    #  Affichage de l'état
    # ------------------------------------------------------------------
    def print_registers(self):
        """Affiche le contenu des registres non nuls."""
        print("\n--- État des registres ---")
        for i, value in enumerate(self.registers):
            if value != 0:
                print(f"R{i} = {value}")
