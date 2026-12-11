"""
DFAMiner - Phase Two
Incremental construction of a Three-Valued Deterministic Finite Automaton (3DFA)
with explicit transition tracking, self-loop detection, and backtracking search,
inspired by:
"DFAMiner: Mining Minimal Separating DFAs from Labelled Samples"
DOI: https://doi.org/10.1007/978-3-031-71177-0_4
"""

from typing import Dict, List, Tuple


class State:
    """Represents a state in a three-valued DFA with outgoing transitions and a label."""

    def __init__(self, name: str, label: str = "Unknown") -> None:
        self.name = name
        self.transitions: Dict[str, str] = {}
        self.label = label


class DFAMiner:
    """Incrementally constructs and classifies strings using a three-valued DFA."""

    def __init__(self) -> None:
        self.states: Dict[str, State] = {"q0": State("q0")}
        self.start_state: str = "q0"
        self.register: Dict[Tuple[str, Tuple[Tuple[str, str], ...]], str] = {}
        self.next_id: int = 1
        self.total_states_created: int = 1
        self.merge_count: int = 0
        self.trace_log: List[str] = []

    def new_state(self, label: str = "Unknown") -> str:
        """Create and register a new state with a unique identifier."""
        name = f"q{self.next_id}"
        self.next_id += 1
        self.states[name] = State(name, label=label)
        self.total_states_created += 1
        self.trace_log.append(f"[STATE] Created new state '{name}' with initial label '{label}'.")
        return name

    def common_prefix_length(self, first: str, second: str) -> int:
        """Return the length of the shared prefix between two strings."""
        limit = min(len(first), len(second))
        i = 0
        while i < limit and first[i] == second[i]:
            i += 1
        return i

    def get_state(self, word: str) -> str:
        """Follow transitions from the start state for each symbol in word and log transitions."""
        current = self.start_state
        for symbol in word:
            if symbol not in self.states[current].transitions:
                raise KeyError(f"Missing transition for symbol '{symbol}' from state '{current}'.")
            next_state = self.states[current].transitions[symbol]
            if next_state == current:
                self.trace_log.append(f"[SELF-LOOP] {current} --({symbol})--> {next_state}")
            else:
                self.trace_log.append(f"[TRANSITION] {current} --({symbol})--> {next_state}")
            current = next_state
        return current

    def get_self_loops(self) -> List[Tuple[str, str, str]]:
        """Return all (state, symbol, state) transitions that loop back onto the same state."""
        loops: List[Tuple[str, str, str]] = []
        for state_name, state_obj in sorted(self.states.items(), key=lambda x: int(x[0][1:])):
            for symbol, target in sorted(state_obj.transitions.items()):
                if target == state_name:
                    loops.append((state_name, symbol, target))
        return loops

    def get_all_transitions(self) -> List[Tuple[str, str, str, bool]]:
        """Return all transitions as (source, symbol, destination, is_self_loop)."""
        all_trans: List[Tuple[str, str, str, bool]] = []
        for state_name, state_obj in sorted(self.states.items(), key=lambda x: int(x[0][1:])):
            for symbol, target in sorted(state_obj.transitions.items()):
                is_loop = target == state_name
                all_trans.append((state_name, symbol, target, is_loop))
        return all_trans

    def get_signature(self, state_name: str) -> Tuple[str, Tuple[Tuple[str, str], ...]]:
        """Build a canonical signature from a state's label and sorted outgoing transitions."""
        state = self.states[state_name]
        return (
            state.label,
            tuple(sorted(state.transitions.items())),
        )

    def _redirect_incoming_transition(self, old_target: str, new_target: str) -> None:
        """Redirect all transitions pointing to old_target so they point to new_target."""
        if old_target == new_target:
            return
        for src_name, state in self.states.items():
            for symbol, dest in list(state.transitions.items()):
                if dest == old_target:
                    state.transitions[symbol] = new_target
                    is_loop = new_target == src_name
                    tag = " [SELF-LOOP]" if is_loop else " [TRANSITION]"
                    self.trace_log.append(f"[REDIRECT]{tag} {src_name} --({symbol})--> {new_target}")

    def replace_or_register(self, parent_name: str, depth: int = 0) -> None:
        """
        Recursively traverse child transitions, merge equivalent states using the
        register, and prevent infinite recursion when the graph contains cycles.
        """
        self._replace_or_register(parent_name, depth, active_states=set())

    def _replace_or_register(
        self, parent_name: str, depth: int, active_states: set
    ) -> None:
        """Internal recursive worker with a recursion-stack cycle guard."""
        if parent_name in active_states:
            self.trace_log.append(
                f"[BACKTRACK] Cycle detected at state '{parent_name}'; stopping recursive descent."
            )
            return

        if parent_name not in self.states:
            self.trace_log.append(
                f"[BACKTRACK] State '{parent_name}' not in active states; backtracking."
            )
            return

        active_states.add(parent_name)
        try:
            parent = self.states[parent_name]
            if not parent.transitions:
                self.trace_log.append(
                    f"[BACKTRACK] State '{parent_name}' has no outgoing transitions; backtracking."
                )
                return

            for symbol in sorted(list(parent.transitions.keys())):
                child_name = parent.transitions[symbol]
                if child_name not in self.states:
                    self.trace_log.append(
                        f"[BACKTRACK] Child '{child_name}' on '{symbol}' already merged; backtracking to next symbol."
                    )
                    continue

                is_loop = child_name == parent_name
                loop_tag = " [SELF-LOOP]" if is_loop else " [TRANSITION]"
                self.trace_log.append(
                    f"[VISIT]{loop_tag} {parent_name} --({symbol})--> {child_name} (depth {depth})"
                )

                child = self.states[child_name]
                if child.transitions:
                    self._replace_or_register(child_name, depth + 1, active_states)

                # Re-read the edge because recursive registration may have redirected it.
                if parent_name not in self.states:
                    break
                child_name = self.states[parent_name].transitions.get(symbol)
                if child_name not in self.states:
                    continue

                signature = self.get_signature(child_name)
                if signature in self.register:
                    representative = self.register[signature]
                    if representative not in self.states:
                        # Discard stale register entries defensively.
                        self.register.pop(signature, None)
                        self.register[signature] = child_name
                        self.trace_log.append(
                            f"[REGISTER] Refreshed stale signature for '{child_name}'."
                        )
                        continue

                    self.states[parent_name].transitions[symbol] = representative
                    if child_name != representative:
                        self.trace_log.append(
                            f"[MERGE] Merging '{child_name}' into '{representative}' via '{symbol}'."
                        )
                        self._redirect_incoming_transition(child_name, representative)
                        del self.states[child_name]
                        self.merge_count += 1
                        self.trace_log.append(
                            f"[BACKTRACK] Completed merge of '{child_name}'; backtracking to parent '{parent_name}'."
                        )
                    else:
                        self.trace_log.append(
                            f"[BACKTRACK] Self-representative '{representative}'; backtracking."
                        )
                else:
                    self.register[signature] = child_name
                    self.trace_log.append(
                        f"[REGISTER] Registered '{child_name}' under signature {signature}; backtracking."
                    )
        finally:
            active_states.remove(parent_name)

    def backtrack_search_paths(self, target_label: str = "Positive", max_depth: int = 4) -> List[List[Tuple[str, str, str]]]:
        """Explore transition paths using DFS with backtracking and self-loop cycle guard."""
        matched_paths: List[List[Tuple[str, str, str]]] = []
        path: List[Tuple[str, str, str]] = []
        visited_in_branch: set = set()

        def dfs(state_name: str, depth: int) -> None:
            state = self.states.get(state_name)
            if not state:
                self.trace_log.append(f"[BACKTRACK] Missing state '{state_name}'; backtracking.")
                return

            if state.label == target_label:
                matched_paths.append(list(path))
                self.trace_log.append(
                    f"[BACKTRACK-MATCH] Found '{target_label}' state '{state_name}' at depth {depth}; backtracking."
                )

            if depth >= max_depth:
                self.trace_log.append(
                    f"[BACKTRACK] Reached max_depth={max_depth} at '{state_name}'; backtracking."
                )
                return

            for symbol in sorted(state.transitions.keys()):
                next_state = state.transitions[symbol]
                edge = (state_name, symbol, next_state)
                is_loop = next_state == state_name
                loop_tag = " [SELF-LOOP]" if is_loop else " [TRANSITION]"

                if is_loop and edge in visited_in_branch:
                    self.trace_log.append(
                        f"[BACKTRACK] Repeated self-loop {state_name} --({symbol})--> {next_state}; backtracking."
                    )
                    continue

                path.append(edge)
                if is_loop:
                    visited_in_branch.add(edge)
                self.trace_log.append(f"[EXPLORE]{loop_tag} {state_name} --({symbol})--> {next_state} (depth {depth + 1})")

                dfs(next_state, depth + 1)

                popped = path.pop()
                if popped in visited_in_branch:
                    visited_in_branch.remove(popped)
                self.trace_log.append(
                    f"[BACKTRACK] Popped {popped[0]} --({popped[1]})--> {popped[2]} to try alternative paths."
                )

        self.trace_log.append(f"[BACKTRACK-START] Searching for '{target_label}' paths from '{self.start_state}'.")
        dfs(self.start_state, 0)
        return matched_paths

    def _collect_labelled_samples(
        self,
        positive_samples: List[str],
        negative_samples: List[str],
    ) -> List[Tuple[str, str]]:
        """Validate sample labels, detect conflicts, and return sorted (sample, label) pairs."""
        labels: Dict[str, str] = {}

        for sample in positive_samples:
            if sample in labels and labels[sample] != "Positive":
                raise ValueError(f"Conflicting labels for sample: '{sample}'")
            labels[sample] = "Positive"

        for sample in negative_samples:
            if sample in labels and labels[sample] != "Negative":
                raise ValueError(f"Conflicting labels for sample: '{sample}'")
            labels[sample] = "Negative"

        return sorted(labels.items())

    def _insert_sample_path(self, sample: str, label: str, previous_sample: str) -> None:
        """Insert a labelled sample using its shared prefix and new suffix transitions."""
        common_length = self.common_prefix_length(previous_sample, sample)
        common_prefix = sample[:common_length]
        suffix = sample[common_length:]

        print(f"\nProcessing '{sample}' -> {label}")
        print("Common prefix:", common_prefix if common_prefix else "(empty)")
        print("New suffix:", suffix if suffix else "(empty)")

        prefix_state = self.get_state(common_prefix)
        if self.states[prefix_state].transitions:
            self.replace_or_register(prefix_state)

        current = prefix_state
        for symbol in suffix:
            if symbol in self.states[current].transitions:
                next_s = self.states[current].transitions[symbol]
                loop_tag = " [SELF-LOOP]" if next_s == current else " [TRANSITION]"
                self.trace_log.append(f"[REUSE]{loop_tag} {current} --({symbol})--> {next_s}")
                current = next_s
            else:
                created = self.new_state()
                self.states[current].transitions[symbol] = created
                loop_tag = " [SELF-LOOP]" if created == current else " [TRANSITION]"
                self.trace_log.append(f"[ADD]{loop_tag} {current} --({symbol})--> {created}")
                current = created

        if self.states[current].label not in ("Unknown", label):
            raise ValueError(
                f"Conflicting state label at '{current}' for sample '{sample}': "
                f"existing '{self.states[current].label}' vs new '{label}'."
            )
        self.states[current].label = label

    def build_incrementally(
        self,
        positive_samples: List[str],
        negative_samples: List[str],
    ) -> List[Tuple[str, str]]:
        """Incrementally build a 3DFA from positive and negative samples."""
        ordered_samples = self._collect_labelled_samples(positive_samples, negative_samples)
        previous_sample = ""

        print("\nIncremental Construction:")
        for sample, label in ordered_samples:
            self._insert_sample_path(sample, label, previous_sample)
            previous_sample = sample

        if ordered_samples:
            last_sample = ordered_samples[-1][0]
            if last_sample:
                parent = self.get_state(last_sample[:-1])
                self.replace_or_register(parent)
            else:
                signature = self.get_signature(self.start_state)
                self.register[signature] = self.start_state

        self.backtrack_search_paths(target_label="Positive", max_depth=4)
        return ordered_samples

    def classify(self, sample: str) -> str:
        """Classify an input string as Positive, Negative, or Unknown."""
        current = self.start_state
        for symbol in sample:
            if symbol not in self.states[current].transitions:
                return "Unknown"
            next_state = self.states[current].transitions[symbol]
            if next_state == current:
                self.trace_log.append(f"[CLASSIFY-LOOP] [SELF-LOOP] {current} --({symbol})--> {next_state}")
            else:
                self.trace_log.append(f"[CLASSIFY-TRANS] [TRANSITION] {current} --({symbol})--> {next_state}")
            current = next_state
        return self.states[current].label

    def display(self) -> None:
        """Display states, labels, transitions, self-loops, and construction statistics."""
        print("\nFinal Incremental 3DFA:")
        for name in sorted(self.states, key=lambda x: int(x[1:])):
            state = self.states[name]
            print(f"\nState: {name}")
            print("Label:", state.label)
            print("Transitions:", state.transitions)

        print("\nAll Transitions (with Self-Loop check):")
        for src, sym, dst, is_loop in self.get_all_transitions():
            kind = "SELF-LOOP" if is_loop else "TRANSITION"
            print(f"  {src} --({sym})--> {dst} [{kind}]")

        print("\nSelf-Loops:", self.get_self_loops())
        print("Start State:", self.start_state)
        print("States Created:", self.total_states_created)
        print("Final States:", len(self.states))
        print("States Merged:", self.merge_count)


def run_demo() -> None:
    """Run a demonstration of incremental 3DFA construction and classification."""
    miner = DFAMiner()
    positive_samples = ["000", "001"]
    negative_samples = ["10"]

    print("====================================")
    print(" DFAMiner - Phase Two")
    print(" Incremental 3DFA Construction")
    print("====================================")

    miner.build_incrementally(positive_samples, negative_samples)
    miner.display()

    print("\nSample Classification:")
    for sample in positive_samples:
        print(sample, "->", miner.classify(sample), "| Expected: Positive")
    for sample in negative_samples:
        print(sample, "->", miner.classify(sample), "| Expected: Negative")
    print("11 ->", miner.classify("11"), "| Expected: Unknown")

    print("\nTrace Log (Transitions, Self-Loops & Backtracking):")
    for entry in miner.trace_log:
        print(" ", entry)

    print("\nDFAMiner finished successfully!")


if __name__ == "__main__":
    run_demo()