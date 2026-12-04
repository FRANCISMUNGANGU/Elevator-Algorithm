class DFA:
    """
    Define a Deterministic Finite Automaton (DFA) with states, alphabet, transition function, start state, and accept states.
    Created a current_state attribute to keep track of the current state of the DFA during processing.
    Added an accepts method to determine if a given input string is accepted by the DFA, updating the current_state accordingly.
    """
    def __init__(self, states, alphabet, transition_function, start_state, accept_states):
        self.states = states
        self.alphabet = alphabet
        self.transition_function = transition_function
        self.start_state = start_state
        self.accept_states = accept_states
        self.current_state = start_state

    def accepts(self, input_string):
        self.current_state = self.start_state
        for symbol in input_string:
            if symbol not in self.alphabet:
                raise ValueError(f"Symbol '{symbol}' not in alphabet")
            self.current_state = self.transition_function[self.current_state][symbol]
        return self.current_state in self.accept_states