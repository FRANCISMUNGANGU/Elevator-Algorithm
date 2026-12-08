from DFA import DFA

class ElevatorDFA(DFA):
    """
    Inherit from the DFA class to create a specific DFA for an elevator system with three floors (0, 1, 2).
    The states represent the floors, the alphabet represents the possible inputs (floor numbers), 
    and the transition function defines how the elevator moves between floors.

    `A` represents floor 0, `B` represents floor 1, and `C` represents floor 2. The elevator can move to any floor from any other floor.
    """
    def __init__(self):
        states = {'A', 'B', 'C'}
        alphabet = {'0', '1', '2'}
        transition_function = {
            'A': {'0': 'A', '1': 'B', '2': 'C'},
            'B': {'0': 'A', '1': 'B', '2': 'C'},
            'C': {'0': 'A', '1': 'B', '2': 'C'},
        }
        start_state = 'A'
        accept_states = {'A', 'B', 'C'}
        self.current_state = start_state
        super().__init__(states, alphabet, transition_function, start_state, accept_states)

    def is_valid_floor_sequence(self, sequence):
        return self.accepts(sequence)


if __name__ == "__main__":
    elevator_dfa = ElevatorDFA()
    target_floor = input("Enter the target floor (0, 1, or 2): ")
    if target_floor not in elevator_dfa.alphabet:
        print("Invalid floor. Please enter 0, 1, or 2.")
    else:
        if elevator_dfa.is_valid_floor_sequence(target_floor):
            print(f"Elevator can go to floor {target_floor}.")
            print(f"Current state after moving to floor {target_floor}: {elevator_dfa.current_state}")
        else:
            print(f"Elevator cannot go to floor {target_floor}.")