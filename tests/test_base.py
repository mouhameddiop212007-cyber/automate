from automata_extensions.fa.dfa import ExtendedDFA


def test_extended_dfa_instantiation():
    """Vérifie que ExtendedDFA fonctionne comme un DFA normal (héritage OK)."""
    dfa = ExtendedDFA(
        states={'1', '2', '3'},
        input_symbols={'a', 'b'},
        transitions={
            '1': {'a': '2', 'b': '3'},
            '2': {'a': '2', 'b': '3'},
            '3': {'a': '3', 'b': '3'},
        },
        initial_state='1',
        final_states={'2'},
    )
    assert dfa.accepts_input('a')
    assert not dfa.accepts_input('b')


def test_wrap_native_result_type_inconnu_garde_le_type_de_self():
    # un objet qui n'est ni un DFA ni un NFA natif : on reconstruit
    # un automate du même type que self
    from types import SimpleNamespace

    dfa = ExtendedDFA(
        states={'p', 'q'},
        input_symbols={'a'},
        transitions={'p': {'a': 'q'}, 'q': {'a': 'q'}},
        initial_state='p',
        final_states={'q'},
    )
    natif = SimpleNamespace(
        states=dfa.states,
        input_symbols=dfa.input_symbols,
        transitions=dfa.transitions,
        initial_state=dfa.initial_state,
        final_states=dfa.final_states,
    )
    result = dfa._wrap_native_result(natif)
    assert type(result) is ExtendedDFA
    assert result.accepts_input('a')
    assert not result.accepts_input('')
