"""
main.py
=======
Point d'entrée du simulateur CPU.

Fournit une interface en ligne de commande (CLI) interactive permettant de :
  - lancer une simulation complète depuis les fichiers d'entrée
  - inspecter l'état des registres et de la mémoire
  - afficher les statistiques du cache et le temps d'exécution
"""

import argparse
import os

from memory_bus import MemoryBus
from cache import Cache
from cpu import CPU


def build_system(instruction_file, data_file):
    """Assemble le système complet : MemoryBus -> Cache -> CPU."""
    memory_bus = MemoryBus()
    memory_bus.load_initial_data(data_file)

    cache = Cache(memory_bus)

    cpu = CPU(cache)
    cpu.load_instructions(instruction_file)

    return cpu, cache, memory_bus


def run_simulation(instruction_file, data_file):
    """Exécute une simulation complète et affiche les résultats."""
    print("=" * 50)
    print("   SIMULATEUR CPU - DÉMARRAGE")
    print("=" * 50)

    cpu, cache, memory_bus = build_system(instruction_file, data_file)

    print("\n--- Exécution du programme ---")
    cpu.run()

    # Affichage des résultats finaux
    cpu.print_registers()
    cache.print_stats()

    print(f"\n--- Temps d'exécution total ---")
    print(f"{cache.get_exec_time():.2f} nanosecondes")
    print("=" * 50)


def interactive_menu(instruction_file, data_file):
    """Menu interactif pour explorer le simulateur."""
    cpu, cache, memory_bus = build_system(instruction_file, data_file)

    while True:
        print("\n" + "=" * 40)
        print("  MENU INTERACTIF - SIMULATEUR CPU")
        print("=" * 40)
        print("1. Exécuter le programme complet")
        print("2. Exécuter une instruction (pas à pas)")
        print("3. Afficher les registres")
        print("4. Afficher la mémoire")
        print("5. Afficher les stats du cache")
        print("6. Réinitialiser le système")
        print("0. Quitter")

        choice = input("\nVotre choix : ").strip()

        if choice == "1":
            cpu.run()
            cpu.print_registers()
            cache.print_stats()
        elif choice == "2":
            if cpu.pc < len(cpu.instructions) and not cpu.halted:
                instruction = cpu.instructions[cpu.pc]
                print(f"\n[PC={cpu.pc}] {','.join(instruction)}")
                cpu.execute(instruction[0], instruction[1:])
            else:
                print("Programme terminé ou arrêté (HALT).")
        elif choice == "3":
            cpu.print_registers()
        elif choice == "4":
            print(f"\nMémoire : {memory_bus.data}")
        elif choice == "5":
            cache.print_stats()
        elif choice == "6":
            cpu, cache, memory_bus = build_system(instruction_file, data_file)
            print("Système réinitialisé.")
        elif choice == "0":
            print("Au revoir !")
            break
        else:
            print("Choix invalide.")


def main():
    parser = argparse.ArgumentParser(description="Simulateur CPU MIPS en Python")
    parser.add_argument(
        "-i", "--instructions",
        default="instruction_input.txt",
        help="Fichier des instructions (défaut : instruction_input.txt)",
    )
    parser.add_argument(
        "-d", "--data",
        default="data_input.txt",
        help="Fichier des données mémoire (défaut : data_input.txt)",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Lance le menu interactif",
    )
    args = parser.parse_args()

    # On résout les chemins par rapport au dossier du script
    base_dir = os.path.dirname(os.path.abspath(__file__))
    instruction_file = os.path.join(base_dir, args.instructions)
    data_file = os.path.join(base_dir, args.data)

    if args.interactive:
        interactive_menu(instruction_file, data_file)
    else:
        run_simulation(instruction_file, data_file)


if __name__ == "__main__":
    main()
