
# ==========================================
# DFAMiner - Phase Two
# Incremental Construction of Minimal 3DFA
# Inspired by Section 4.2 of the research paper
# ==========================================


class State:
    def __init__(self, name):
        self.name = name
        self.transitions = {}
        self.label = "Unknown"


class DFAMiner:

    def __init__(self):
        self.states = {"q0": State("q0")}
        self.start_state = "q0"

        # Register stores representatives of equivalent states
        self.register = {}

        self.next_id = 1
        self.total_states_created = 1
        self.merge_count = 0

    def new_state(self):
        name = f"q{self.next_id}"
        self.next_id += 1

        self.states[name] = State(name)
        self.total_states_created += 1

        return name

    # Find the common prefix of two samples
    def common_prefix_length(self, first, second):

        limit = min(len(first), len(second))
        i = 0

        while i < limit and first[i] == second[i]:
            i += 1

        return i

    # Find the state reached after reading a word
    def get_state(self, word):

        current = self.start_state

        for symbol in word:
            current = self.states[current].transitions[symbol]

        return current

    # Create a unique signature for a state
    def get_signature(self, state_name):

        state = self.states[state_name]

        return (
            state.label,
            tuple(sorted(state.transitions.items()))
        )

    # Replace or register states from right to left
    def replace_or_register(self, parent_name):

        parent = self.states[parent_name]

        if not parent.transitions:
            return

        max_symbol = max(parent.transitions)
        child_name = parent.transitions[max_symbol]

        child = self.states[child_name]

        # Process children before their parent
        if child.transitions:
            self.replace_or_register(child_name)

        signature = self.get_signature(child_name)

        if signature in self.register:

            representative = self.register[signature]

            parent.transitions[max_symbol] = representative

            if child_name != representative:
                del self.states[child_name]
                self.merge_count += 1

        else:
            self.register[signature] = child_name

    # Incrementally construct the three-valued DFA
    def build_incrementally(
        self,
        positive_samples,
        negative_samples
    ):

        labels = {}

        # Check positive samples
        for sample in positive_samples:

            if sample in labels:
                if labels[sample] != "Positive":
                    raise ValueError(
                        f"Conflicting labels: {sample}"
                    )

            labels[sample] = "Positive"

        # Check negative samples
        for sample in negative_samples:

            if sample in labels:
                if labels[sample] != "Negative":
                    raise ValueError(
                        f"Conflicting labels: {sample}"
                    )

            labels[sample] = "Negative"

        # Sort all labelled samples
        ordered_samples = sorted(labels.items())

        previous_sample = ""

        print("\nIncremental Construction:")

        for sample, label in ordered_samples:

            print(f"\nProcessing {sample} -> {label}")

            # Find common prefix
            common_length = self.common_prefix_length(
                previous_sample,
                sample
            )

            common_prefix = sample[:common_length]
            suffix = sample[common_length:]

            print("Common prefix:", common_prefix)
            print("New suffix:", suffix)

            # Find the state at the end of common prefix
            prefix_state = self.get_state(common_prefix)

            # Merge completed states before adding new suffix
            if self.states[prefix_state].transitions:
                self.replace_or_register(prefix_state)

            # Add only the new suffix
            current = prefix_state

            for symbol in suffix:

                new_state = self.new_state()

                self.states[current].transitions[symbol] = new_state

                current = new_state

            # Label the final state
            self.states[current].label = label

            previous_sample = sample

        # Register the remaining states
        if ordered_samples:

            last_sample = ordered_samples[-1][0]

            if last_sample:

                parent = self.get_state(last_sample[:-1])

                self.replace_or_register(parent)

            elif len(ordered_samples) == 1:

                signature = self.get_signature(self.start_state)

                self.register[signature] = self.start_state

        return ordered_samples

    # Classify an input sample
    def classify(self, sample):

        current = self.start_state

        for symbol in sample:

            if symbol not in self.states[current].transitions:
                return "Unknown"

            current = self.states[current].transitions[symbol]

        return self.states[current].label

    # Display the final automaton
    def display(self):

        print("\nFinal Incremental 3DFA:")

        for name in sorted(
            self.states,
            key=lambda x: int(x[1:])
        ):

            state = self.states[name]

            print(f"\nState: {name}")
            print("Label:", state.label)
            print("Transitions:", state.transitions)

        print("\nStart State:", self.start_state)

        print("States Created:", self.total_states_created)
        print("Final States:", len(self.states))
        print("States Merged:", self.merge_count)


# ==========================================
# Main Program
# ==========================================

if __name__ == "__main__":

    miner = DFAMiner()

    positive_samples = ["000", "001"]
    negative_samples = ["10"]

    print("====================================")
    print(" DFAMiner - Phase Two")
    print(" Incremental 3DFA Construction")
    print("====================================")

    miner.build_incrementally(
        positive_samples,
        negative_samples
    )

    miner.display()

    print("\nSample Classification:")

    for sample in positive_samples:
        print(
            sample,
            "->",
            miner.classify(sample),
            "| Expected: Positive"
        )

    for sample in negative_samples:
        print(
            sample,
            "->",
            miner.classify(sample),
            "| Expected: Negative"
        )

    print(
        "11 ->",
        miner.classify("11"),
        "| Expected: Unknown"
    )

    print("\nDFAMiner finished successfully!")

