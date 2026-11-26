---
title: "automata_extensions"
subtitle: "Documentation de référence — toutes les classes et fonctions, avec exemples"
author: "Mouhamed Diop — L2 Informatique, Université Grenoble Alpes"
date: "Décembre 2026"
lang: fr
documentclass: article
fontsize: 10pt
geometry: margin=2.2cm
mainfont: "STIX Two Text"
monofont: "Menlo"
monofontoptions: "Scale=0.85"
colorlinks: true
linkcolor: "blue"
header-includes:
  - \usepackage{fvextra}
  - \DefineVerbatimEnvironment{Highlighting}{Verbatim}{breaklines,commandchars=\\\{\}}
---

# Comment lire cette documentation

`automata_extensions` est une extension de la bibliothèque
[automata-lib](https://github.com/caleb531/automata) (Caleb Evans, licence
MIT), **version 9.2.0**. Elle ajoute des algorithmes de théorie des langages
**sans jamais modifier automata-lib** : tout passe par l'héritage et des
*mixins*.

**Installation** (Python 3.10 ou plus) :

```text
git clone https://github.com/mouhameddiop212007-cyber/automate.git
cd automate
python3 -m venv automate-env
source automate-env/bin/activate
pip install -r requirements.txt
pip install -e .
```

**Conventions utilisées dans tout le document :**

- Chaque fonction est présentée avec sa signature, ce qu'elle fait, sa
  complexité, puis un **exemple minimal autonome** : on peut le copier, le
  coller dans un fichier `.py` et l'exécuter tel quel.
- Le bloc *Sortie* sous chaque exemple n'a pas été écrit à la main : il est
  **produit automatiquement en exécutant l'exemple** (script
  `docs/build_pdf.py`). Le test `tests/test_documentation.py` ré-exécute
  tous les exemples à chaque lancement de la suite de tests.
- Les méthodes ne modifient jamais l'automate : elles renvoient un **nouvel**
  objet, ce qui permet de les enchaîner (`dfa.trim().minimize()`).
- Les ensembles sont affichés triés (`sorted(...)`) pour que la sortie soit
  toujours la même.
- Notations : $Q$ les états, $\Sigma$ l'alphabet, $E$ les transitions,
  $\varepsilon$ le mot vide (noté `""` dans les transitions).

**Organisation du paquet :**

| Module | Contenu |
|---|---|
| `fa.dfa`, `fa.nfa`, `fa.base` | `ExtendedDFA`, `ExtendedNFA`, `ExtendedFA` |
| `fa.mixins.analyse` | parcours, accessibilité, émondage, cycles |
| `fa.mixins.operations` | opérations sur les langages, minimisation |
| `fa.mixins.conversions` | epsilon, déterminisation, regex et automates |
| `fa.mixins.grammaire` | grammaires régulières, résiduels, morphismes |
| `fa.mixins.visualisation` | exports DOT, SVG, PDF, TikZ |
| `fa.gnfa` | `ExtendedGNFA` : élimination d'états pas à pas |
| `grammar` | `Grammar`, `RegularGrammar`, arbres `Node` / `Leaf` |
| `regex_ast` | AST des regex, dérivées, lemme d'Arden |
| `cfg` | grammaires hors-contexte : Chomsky, CYK, Earley |
| `pda` | automates à pile |
| `buchi` | automates de Büchi (mots infinis) |
| `learning` | apprentissage actif : L\* d'Angluin |

# Les classes d'automates

## `ExtendedDFA`

Automate fini **déterministe**. Hérite de `DFA` (automata-lib) et de
`ExtendedFA` : il a donc toutes les méthodes d'automata-lib **et** toutes
celles de ce document. Les paramètres sont ceux de `DFA` ; avec
`allow_partial=True`, des transitions peuvent manquer.

```python
from automata_extensions.fa.dfa import ExtendedDFA

# Mots sur {a, b} qui se terminent par "ab"
dfa = ExtendedDFA(
    states={"q0", "q1", "q2"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {"a": "q1", "b": "q0"},
        "q1": {"a": "q1", "b": "q2"},
        "q2": {"a": "q1", "b": "q0"},
    },
    initial_state="q0",
    final_states={"q2"},
)
print(dfa.accepts_input("aab"), dfa.accepts_input("aba"))
```

## `ExtendedNFA`

Automate fini **non déterministe**, éventuellement avec des transitions
$\varepsilon$ (symbole `""`). Hérite de `NFA` (automata-lib) et de
`ExtendedFA`.

```python
from automata_extensions.fa.nfa import ExtendedNFA

# Mots qui contiennent le facteur "ab"
nfa = ExtendedNFA(
    states={"p", "q", "r"},
    input_symbols={"a", "b"},
    transitions={
        "p": {"a": {"p", "q"}, "b": {"p"}},
        "q": {"b": {"r"}},
        "r": {"a": {"r"}, "b": {"r"}},
    },
    initial_state="p",
    final_states={"r"},
)
print(nfa.accepts_input("bbab"), nfa.accepts_input("bba"))
```

## `ExtendedFA`

Classe de base qui **assemble tous les mixins** (`AnalyseMixin`,
`OperationsMixin`, `ConversionsMixin`, `GrammaireMixin`,
`VisualisationMixin`). Elle ne s'utilise pas seule : on la combine par
héritage multiple avec une classe d'automata-lib, exactement comme le font
`ExtendedDFA` et `ExtendedNFA`.

```python
from automata.fa.dfa import DFA
from automata_extensions.fa.base import ExtendedFA
from automata_extensions.fa.dfa import ExtendedDFA

print(ExtendedDFA.__mro__[1].__name__, issubclass(ExtendedDFA, DFA))
print(issubclass(ExtendedDFA, ExtendedFA))
```

# Analyse structurelle (`AnalyseMixin`)

## `dfs(start=None)`

Parcours **en profondeur** (itératif, avec une pile) depuis `start`, ou
depuis l'état initial. Renvoie les états dans l'ordre de leur découverte.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2", "3"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "2"}, "1": {"a": "3", "b": "3"},
                 "2": {"a": "3", "b": "3"}, "3": {"a": "3", "b": "3"}},
    initial_state="0", final_states={"3"},
)
print(dfa.dfs())
print(dfa.dfs(start="2"))
```

## `bfs(start=None)`

Parcours **en largeur** (avec une file). Les états sont rendus par distance
croissante à l'état de départ. Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2", "3"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "2"}, "1": {"a": "3", "b": "3"},
                 "2": {"a": "3", "b": "3"}, "3": {"a": "3", "b": "3"}},
    initial_state="0", final_states={"3"},
)
print(dfa.bfs())
```

## `predecessor_states(state)`

Ensemble des états qui ont une transition **vers** `state`.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "2"}, "1": {"a": "2", "b": "0"},
                 "2": {"a": "2", "b": "2"}},
    initial_state="0", final_states={"2"},
)
print(sorted(dfa.predecessor_states("2")))
print(sorted(dfa.predecessor_states("0")))
```

## `accessible_states()`

États **accessibles** : atteignables depuis l'état initial.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2", "3"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"},
                 "2": {"a": "3"}, "3": {"a": "3"}},
    initial_state="0", final_states={"1"},
)
print(sorted(dfa.accessible_states()))   # 2 et 3 sont inaccessibles
```

## `is_accessible(state)`

`True` si `state` est accessible depuis l'état initial.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "1"}, "2": {"a": "1"}},
    initial_state="0", final_states={"1"},
)
print(dfa.is_accessible("1"), dfa.is_accessible("2"))
```

## `reachable_states_from(state)`

États atteignables depuis un état **quelconque** (lui compris).
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {"a": "2"}},
    initial_state="0", final_states={"2"},
)
print(sorted(dfa.reachable_states_from("1")))
```

## `coaccessible_states()`

États **coaccessibles** : ceux depuis lesquels on peut atteindre un état
final. Calculés comme les états accessibles de l'automate renversé.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "puits"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "puits"}, "1": {"a": "1", "b": "puits"},
                 "puits": {"a": "puits", "b": "puits"}},
    initial_state="0", final_states={"1"},
)
print(sorted(dfa.coaccessible_states()))   # le puits n'en fait pas partie
```

## `is_coaccessible(state)`

`True` si un état final est atteignable depuis `state`.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "puits"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "puits"}, "1": {"a": "1", "b": "puits"},
                 "puits": {"a": "puits", "b": "puits"}},
    initial_state="0", final_states={"1"},
)
print(dfa.is_coaccessible("0"), dfa.is_coaccessible("puits"))
```

## `useful_states()`

États **utiles** : à la fois accessibles et coaccessibles.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "puits", "isole"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "puits"}, "1": {"a": "1", "b": "puits"},
                 "puits": {"a": "puits", "b": "puits"},
                 "isole": {"a": "1", "b": "1"}},
    initial_state="0", final_states={"1"},
)
print(sorted(dfa.useful_states()))
```

## `induced_subautomaton(states_subset, initial_state=None)`

Nouvel automate restreint à `states_subset` : les transitions qui sortent
du sous-ensemble sont supprimées. `initial_state` permet de choisir un
autre état initial. Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "2"}, "1": {"a": "1", "b": "2"},
                 "2": {"a": "2", "b": "2"}},
    initial_state="0", final_states={"1"},
)
sous = dfa.induced_subautomaton({"0", "1"})
print(sorted(sous.states), dict(sous.transitions["0"]))
```

## `trim()`

Automate **émondé** : on ne garde que les états utiles. Le langage est
inchangé. (Si le langage est vide, on renvoie un automate à un seul état,
car un état initial est obligatoire.) Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "puits", "isole"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "puits"}, "1": {"a": "1", "b": "puits"},
                 "puits": {"a": "puits", "b": "puits"},
                 "isole": {"a": "1", "b": "1"}},
    initial_state="0", final_states={"1"},
)
emonde = dfa.trim()
print(sorted(emonde.states), emonde.accepts_input("aa"))
```

## `is_trim()`

`True` si tous les états sont utiles. Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "puits"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "puits"}, "1": {"a": "1", "b": "puits"},
                 "puits": {"a": "puits", "b": "puits"}},
    initial_state="0", final_states={"1"},
)
print(dfa.is_trim(), dfa.trim().is_trim())
```

## `strongly_connected_components()`

Composantes **fortement connexes** (algorithme de Tarjan) : ensembles
maximaux d'états mutuellement atteignables. Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2", "3"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"},
                 "2": {"a": "3"}, "3": {"a": "2"}},
    initial_state="0", final_states={"1"},
)
print(sorted(sorted(c) for c in dfa.strongly_connected_components()))
```

## `has_cycle()`

`True` si l'automate contient un cycle (une composante fortement connexe
de plusieurs états, ou une boucle sur un état). Complexité :
$O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

chemin = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {}},
    initial_state="0", final_states={"2"}, allow_partial=True,
)
boucle = ExtendedDFA(
    states={"0"}, input_symbols={"a"}, transitions={"0": {"a": "0"}},
    initial_state="0", final_states={"0"},
)
print(chemin.has_cycle(), boucle.has_cycle())
```

## `has_cycle_from(state)`

`True` s'il existe un cycle **atteignable depuis `state`**.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "2"}, "1": {}, "2": {"a": "2"}},
    initial_state="0", final_states={"1"}, allow_partial=True,
)
print(dfa.has_cycle_from("1"), dfa.has_cycle_from("0"))
```

## `is_language_empty()`

`True` si l'automate ne reconnaît **aucun** mot (aucun état final
accessible). Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "0"}, "1": {"a": "1"}},
    initial_state="0", final_states={"1"},   # 1 est inaccessible
)
print(dfa.is_language_empty())
```

## `is_language_infinite()`

`True` si le langage est **infini** : il existe un cycle qui est à la fois
accessible et coaccessible (on peut « pomper » un mot). Complexité :
$O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

fini = ExtendedDFA(                  # {a, aa}
    states={"0", "1", "2"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {}},
    initial_state="0", final_states={"1", "2"}, allow_partial=True,
)
infini = ExtendedDFA(                # a*
    states={"0"}, input_symbols={"a"}, transitions={"0": {"a": "0"}},
    initial_state="0", final_states={"0"},
)
print(fini.is_language_infinite(), infini.is_language_infinite())
```

## `accepts_word(word)`

`True` si le mot est reconnu. Simple synonyme de `accepts_input` d'automata-lib,
pour garder un vocabulaire homogène. Complexité : $O(|w| \cdot |Q|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(                   # nombre pair de a
    states={"pair", "impair"}, input_symbols={"a"},
    transitions={"pair": {"a": "impair"}, "impair": {"a": "pair"}},
    initial_state="pair", final_states={"pair"},
)
print(dfa.accepts_word("aaaa"), dfa.accepts_word("aaa"))
```

## `execution_trace(word)`

Trace d'exécution : la suite des états (ou ensembles d'états, pour un NFA)
visités pendant la lecture du mot, état initial compris.
Complexité : $O(|w| \cdot |Q|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"pair", "impair"}, input_symbols={"a"},
    transitions={"pair": {"a": "impair"}, "impair": {"a": "pair"}},
    initial_state="pair", final_states={"pair"},
)
print(dfa.execution_trace("aaa"))
```

# Opérations et relations (`OperationsMixin`)

## `is_complete()`

`True` si chaque état a une transition pour chaque symbole (DFA).
Complexité : $O(|Q| \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1"}, "1": {"a": "1", "b": "0"}},
    initial_state="0", final_states={"1"}, allow_partial=True,
)
print(dfa.is_complete())
```

## `complete()`

DFA **complet** équivalent : ajoute un état puits et les transitions
manquantes. Complexité : $O(|Q| \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1"}, "1": {"a": "1", "b": "0"}},
    initial_state="0", final_states={"1"}, allow_partial=True,
)
complet = dfa.complete()
print(complet.is_complete(), len(complet.states))
```

## `complement(**kwargs)`

Automate du **complémentaire** du langage ($\Sigma^* \setminus L$). Enveloppe
la méthode native d'automata-lib pour que le résultat reste un
`ExtendedDFA` (et donc chaînable).

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(                   # nombre pair de a
    states={"pair", "impair"}, input_symbols={"a"},
    transitions={"pair": {"a": "impair"}, "impair": {"a": "pair"}},
    initial_state="pair", final_states={"pair"},
)
comp = dfa.complement()
print(type(comp).__name__, comp.accepts_input("aaa"))
```

## `cartesian_product(other, final_predicate=None)`

**Produit synchronisé** de deux automates (seuls les couples accessibles
sont construits). Par défaut, un couple $(p, q)$ est final si $p$ **et**
$q$ le sont (intersection) ; `final_predicate(p, q)` permet de choisir une
autre règle. Complexité : $O(|Q_1| \cdot |Q_2| \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

pair_a = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "0"}, "1": {"a": "0", "b": "1"}},
    initial_state="0", final_states={"0"},
)
fin_b = ExtendedDFA(
    states={"x", "y"}, input_symbols={"a", "b"},
    transitions={"x": {"a": "x", "b": "y"}, "y": {"a": "x", "b": "y"}},
    initial_state="x", final_states={"y"},
)
prod = pair_a.cartesian_product(fin_b)
print(len(prod.states), prod.accepts_input("aab"), prod.accepts_input("ab"))
```

## `language_subset(other)`

Teste l'**inclusion** $L(\text{self}) \subseteq L(\text{other})$, via :
$L_1 \subseteq L_2 \iff L_1 \cap \overline{L_2} = \emptyset$.
Complexité : $O(|Q_1| \cdot |Q_2|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

a_plus = ExtendedDFA(                # a+
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "1"}},
    initial_state="0", final_states={"1"},
)
a_etoile = ExtendedDFA(              # a*
    states={"0"}, input_symbols={"a"}, transitions={"0": {"a": "0"}},
    initial_state="0", final_states={"0"},
)
print(a_plus.language_subset(a_etoile), a_etoile.language_subset(a_plus))
```

## `language_equals(other)`

**Égalité** de langages, par double inclusion. Deux automates de structures
différentes peuvent reconnaître le même langage.
Complexité : $O(|Q_1| \cdot |Q_2|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

un_etat = ExtendedDFA(
    states={"0"}, input_symbols={"a"}, transitions={"0": {"a": "0"}},
    initial_state="0", final_states={"0"},
)
deux_etats = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"}},
    initial_state="0", final_states={"0", "1"},
)
print(un_etat.language_equals(deux_etats))
```

## `is_isomorphic(other)`

`True` s'il existe une **bijection** entre les états qui préserve
exactement les transitions, l'état initial et les états finaux (seuls les
noms changent). Plus fort que l'égalité de langages. Rigoureux pour les DFA.

```python
from automata_extensions.fa.dfa import ExtendedDFA

d1 = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"}},
    initial_state="0", final_states={"0"},
)
d2 = ExtendedDFA(
    states={"x", "y"}, input_symbols={"a"},
    transitions={"x": {"a": "y"}, "y": {"a": "x"}},
    initial_state="x", final_states={"x"},
)
print(d1.is_isomorphic(d2))
```

## `is_prefix_closed()`

`True` si le langage est **préfixe-clos** (tout préfixe d'un mot accepté
est accepté) : c'est le cas si et seulement si tous les états utiles sont
finaux. Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(                   # a*b* : préfixe-clos
    states={"A", "B", "puits"}, input_symbols={"a", "b"},
    transitions={"A": {"a": "A", "b": "B"}, "B": {"a": "puits", "b": "B"},
                 "puits": {"a": "puits", "b": "puits"}},
    initial_state="A", final_states={"A", "B"},
)
print(dfa.is_prefix_closed())
```

## `prefix_closed_sublanguage()`

Automate du **plus grand sous-langage préfixe-clos** de $L$ : les mots de
$L$ dont tous les préfixes sont aussi dans $L$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(                   # nombre pair de a
    states={"pair", "impair"}, input_symbols={"a"},
    transitions={"pair": {"a": "impair"}, "impair": {"a": "pair"}},
    initial_state="pair", final_states={"pair"},
)
sous = dfa.prefix_closed_sublanguage()
print(sous.accepts_input(""), sous.accepts_input("aa"))
print(sous.is_prefix_closed())
```

## `distinguishable_states()`

Paires d'états **distinguables** (algorithme de remplissage de table) :
$p$ et $q$ le sont s'il existe un mot qui mène l'un à un état final et
l'autre non. Complexité : $O(|Q|^2 \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(                   # 1 et 2 jouent le même rôle
    states={"0", "1", "2"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {"a": "1"}},
    initial_state="0", final_states={"1", "2"},
)
print(sorted(sorted(p) for p in dfa.distinguishable_states()))
```

## `myhill_nerode_partition()`

Classes d'équivalence de **Myhill-Nerode** sur les états : les états qui ne
sont pas distinguables deux à deux sont regroupés.
Complexité : $O(|Q|^2 \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {"a": "1"}},
    initial_state="0", final_states={"1", "2"},
)
print(sorted(sorted(c) for c in dfa.myhill_nerode_partition()))
```

## `is_minimal()`

`True` si l'automate est **minimal** : tous ses états sont accessibles et
deux à deux distinguables. Complexité : $O(|Q|^2 \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {"a": "1"}},
    initial_state="0", final_states={"1", "2"},
)
print(dfa.is_minimal(), dfa.minimize().is_minimal())
```

## `minimize()`

**DFA minimal** équivalent, construit à partir des classes de
Myhill-Nerode (méthode « classique » vue en cours).
Complexité : $O(|Q|^2 \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "2"}, "2": {"a": "1"}},
    initial_state="0", final_states={"1", "2"},
)
mini = dfa.minimize()
print(len(dfa.states), "->", len(mini.states), mini.language_equals(dfa))
```

## `minimize_hopcroft()`

Même résultat que `minimize()`, par l'**algorithme de Hopcroft** (1971) :
raffinement de partition, en $O(|Q| \log |Q| \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2", "3"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "1", "b": "2"}, "1": {"a": "3", "b": "3"},
                 "2": {"a": "3", "b": "3"}, "3": {"a": "3", "b": "3"}},
    initial_state="0", final_states={"3"},
)
h = dfa.minimize_hopcroft()
print(len(h.states), h.is_isomorphic(dfa.minimize()))
```

## `is_deterministic()`

`True` si la fonction de transition est déterministe : au plus un
successeur par symbole, et aucune transition $\varepsilon$.
Complexité : $O(|Q| \cdot |\Sigma|)$.

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA(
    states={"p", "q"}, input_symbols={"a"},
    transitions={"p": {"a": {"p", "q"}}, "q": {}},
    initial_state="p", final_states={"q"},
)
print(nfa.is_deterministic(), nfa.determinize().is_deterministic())
```

## `union(other, **kwargs)`

Automate de l'**union** $L_1 \cup L_2$ (enveloppe la méthode native
d'automata-lib ; le résultat reste un automate étendu).

```python
from automata_extensions.fa.nfa import ExtendedNFA

que_a = ExtendedNFA.regex_to_nfa("a*", {"a", "b"})
que_b = ExtendedNFA.regex_to_nfa("b*", {"a", "b"})
u = que_a.union(que_b)
print(u.accepts_input("aaa"), u.accepts_input("bb"), u.accepts_input("ab"))
```

## `intersection(other, **kwargs)`

Automate de l'**intersection** $L_1 \cap L_2$.

```python
from automata_extensions.fa.nfa import ExtendedNFA

finit_par_a = ExtendedNFA.regex_to_nfa("(a|b)*a", {"a", "b"})
commence_par_b = ExtendedNFA.regex_to_nfa("b(a|b)*", {"a", "b"})
i = finit_par_a.intersection(commence_par_b)
print(i.accepts_input("bba"), i.accepts_input("aba"))
```

## `difference(other, **kwargs)`

Automate de la **différence** $L_1 \setminus L_2$. Si l'un des automates
est un NFA, il est d'abord déterminisé (la méthode native n'existe que
sur les DFA).

```python
from automata_extensions.fa.nfa import ExtendedNFA

tout = ExtendedNFA.regex_to_nfa("(a|b)*", {"a", "b"})
avec_b = ExtendedNFA.regex_to_nfa("(a|b)*b(a|b)*", {"a", "b"})
d = tout.difference(avec_b)          # mots sans aucun b
print(d.accepts_input("aaa"), d.accepts_input("aba"))
```

## `concatenate(other)`

Automate de la **concaténation** $L_1 \cdot L_2$. Un DFA est d'abord vu
comme un NFA (sans perte).

```python
from automata_extensions.fa.nfa import ExtendedNFA

a_s = ExtendedNFA.regex_to_nfa("a*", {"a", "b"})
b_s = ExtendedNFA.regex_to_nfa("bb", {"a", "b"})
c = a_s.concatenate(b_s)             # a*bb
print(c.accepts_input("aabb"), c.accepts_input("abab"))
```

## `kleene_star()`

Automate de l'**étoile de Kleene** $L^*$.

```python
from automata_extensions.fa.nfa import ExtendedNFA

ab = ExtendedNFA.regex_to_nfa("ab", {"a", "b"})
etoile = ab.kleene_star()            # (ab)*
print(etoile.accepts_input(""), etoile.accepts_input("abab"),
      etoile.accepts_input("aba"))
```

## `left_quotient_word(word)`

**Quotient à gauche** par un mot : $w^{-1}L = \{u \mid wu \in L\}$.
(Le suffixe `_word` évite le conflit avec `left_quotient` d'automata-lib,
qui prend un automate et non un mot.)

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA.regex_to_nfa("abc|abd", {"a", "b", "c", "d"})
q = nfa.left_quotient_word("ab")     # {c, d}
print(q.accepts_input("c"), q.accepts_input("d"), q.accepts_input("abc"))
```

## `right_quotient_word(word)`

**Quotient à droite** par un mot : $Lw^{-1} = \{u \mid uw \in L\}$. Calculé
avec le renversement : on réutilise le quotient à gauche.

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA.regex_to_nfa("abc|dbc", {"a", "b", "c", "d"})
q = nfa.right_quotient_word("bc")    # {a, d}
print(q.accepts_input("a"), q.accepts_input("d"), q.accepts_input("abc"))
```

## `syntactic_monoid()`

**Monoïde syntaxique** (monoïde de transitions) : l'ensemble des
transformations d'états induites par les mots. Chaque transformation est
un tuple (l'image de chaque état, états triés). Peut être de taille
exponentielle en $|Q|$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(                   # nombre pair de a
    states={"pair", "impair"}, input_symbols={"a"},
    transitions={"pair": {"a": "impair"}, "impair": {"a": "pair"}},
    initial_state="pair", final_states={"pair"},
)
print(sorted(dfa.syntactic_monoid()))   # identité et échange : Z/2Z
```

# Conversions (`ConversionsMixin`)

## `reverse()`

Automate **renversé** (reconnaît les mots écrits à l'envers) : transitions
inversées, un nouvel état initial relié par $\varepsilon$ aux anciens états
finaux. Le résultat est un NFA.

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA.regex_to_nfa("abc", {"a", "b", "c"})
r = nfa.reverse()
print(type(r).__name__, r.accepts_input("cba"), r.accepts_input("abc"))
```

## `epsilon_closure(states)`

**$\varepsilon$-fermeture** d'un état ou d'un ensemble d'états : tous les
états atteignables en ne suivant que des transitions $\varepsilon$.
Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA(
    states={"0", "1", "2", "3"}, input_symbols={"a"},
    transitions={"0": {"": {"1"}}, "1": {"": {"2"}, "a": {"3"}},
                 "2": {}, "3": {}},
    initial_state="0", final_states={"3"},
)
print(sorted(nfa.epsilon_closure("0")))
print(sorted(nfa.epsilon_closure({"1", "3"})))
```

## `determinize()`

**Déterminisation** par la construction des sous-ensembles. Seuls les
sous-ensembles accessibles sont construits (et non les $2^{|Q|}$).

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA(                   # avant-dernière lettre = a
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"a": {"0", "1"}, "b": {"0"}},
                 "1": {"a": {"2"}, "b": {"2"}}, "2": {}},
    initial_state="0", final_states={"2"},
)
dfa = nfa.determinize()
print(type(dfa).__name__, len(dfa.states), dfa.language_equals(nfa))
```

## `remove_epsilon_transitions()`

NFA équivalent **sans transitions $\varepsilon$** (enveloppe
`eliminate_lambda` d'automata-lib).

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA(
    states={"0", "1"}, input_symbols={"a", "b"},
    transitions={"0": {"a": {"0"}, "": {"1"}}, "1": {"b": {"1"}}},
    initial_state="0", final_states={"1"},
)
sans = nfa.remove_epsilon_transitions()
has_eps = any("" in t for t in sans.transitions.values())
print(has_eps, sans.accepts_input("aabb"), sans.language_equals(nfa))
```

## `eliminate_epsilon_states_normalized()`

Autre méthode d'élimination des $\varepsilon$-transitions (vue en TD) :
une transition $p \xrightarrow{\varepsilon} q$ n'est supprimée que lorsque
$q$ n'a plus elle-même de transition $\varepsilon$ sortante ; $p$ reçoit
alors les transitions de $q$ (et devient final si $q$ l'est).

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA(
    states={"0", "1", "2"}, input_symbols={"a", "b"},
    transitions={"0": {"": {"1"}}, "1": {"": {"2"}, "a": {"1"}},
                 "2": {"b": {"2"}}},
    initial_state="0", final_states={"2"},
)
sans = nfa.eliminate_epsilon_states_normalized()
has_eps = any("" in t for t in sans.transitions.values())
print(has_eps, sans.language_equals(nfa))
```

## `is_universal_language()`

`True` si le langage est $\Sigma^*$ tout entier (son complémentaire est
vide). Complexité : $O(|Q| \cdot |\Sigma|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

tout = ExtendedDFA(
    states={"0"}, input_symbols={"a", "b"},
    transitions={"0": {"a": "0", "b": "0"}},
    initial_state="0", final_states={"0"},
)
print(tout.is_universal_language(), tout.complement().is_universal_language())
```

## `regex_to_nfa(regex, input_symbols)` (méthode de classe)

NFA reconnaissant une **expression régulière** (construction de Thompson,
via automata-lib). Syntaxe : `|` union, `*` étoile, `()` groupement ; le
mot vide s'écrit `ε` (ou `()`), comme dans les expressions produites par
`to_regex_arden` : elles peuvent donc être relues.

```python
from automata_extensions.fa.nfa import ExtendedNFA

nfa = ExtendedNFA.regex_to_nfa("(a|b)*abb", {"a", "b"})
print(nfa.accepts_input("babb"), nfa.accepts_input("abab"))
opt = ExtendedNFA.regex_to_nfa("a(b|ε)", {"a", "b"})   # ab ou a
print(opt.accepts_input("a"), opt.accepts_input("ab"))
```

## `to_gnfa()`

Convertit l'automate en `ExtendedGNFA` (automate généralisé dont les
transitions portent des expressions régulières), première étape de
l'élimination d'états. Voir la section *ExtendedGNFA*.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"p", "q"}, input_symbols={"a", "b"},
    transitions={"p": {"a": "q", "b": "p"}, "q": {"a": "p", "b": "q"}},
    initial_state="p", final_states={"q"},
)
g = dfa.to_gnfa()
print(type(g).__name__, len(g.states), g.eliminable_states())
```

## `to_regex_state_elimination()`

Expression régulière équivalente, par **élimination d'états** (via le GNFA
natif d'automata-lib).

```python
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA

dfa = ExtendedDFA(                   # nombre impair de a
    states={"pair", "impair"}, input_symbols={"a"},
    transitions={"pair": {"a": "impair"}, "impair": {"a": "pair"}},
    initial_state="pair", final_states={"impair"},
)
regex = dfa.to_regex_state_elimination()
print(regex)
print(ExtendedNFA.regex_to_nfa(regex, {"a"}).language_equals(dfa))
```

## `to_regex_arden()`

Expression régulière équivalente, par résolution du **système d'équations**
de langages (lemme d'Arden) : chaque état est une inconnue $X_q$.

```python
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA

dfa = ExtendedDFA(                   # nombre impair de a
    states={"pair", "impair"}, input_symbols={"a"},
    transitions={"pair": {"a": "impair"}, "impair": {"a": "pair"}},
    initial_state="pair", final_states={"impair"},
)
regex = dfa.to_regex_arden()
print(regex)
print(ExtendedNFA.regex_to_nfa(regex, {"a"}).language_equals(dfa))
```

## `brzozowski_derivative(regex, symbol)` (méthode statique)

**Dérivée de Brzozowski** d'une expression régulière par un symbole :
$a^{-1}L = \{w \mid aw \in L\}$, calculée directement sur l'expression.

```python
from automata_extensions.fa.dfa import ExtendedDFA

print(ExtendedDFA.brzozowski_derivative("ab", "a"))
print(ExtendedDFA.brzozowski_derivative("(ab)*", "a"))
print(ExtendedDFA.brzozowski_derivative("ab", "b"))   # langage vide
```

## `brzozowski_automaton(regex, input_symbols)` (méthode de classe)

**Automate de Brzozowski** : un DFA dont les états sont les dérivées
successives (distinctes) de l'expression de départ.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA.brzozowski_automaton("(a|b)*ab", {"a", "b"})
print(len(dfa.states), dfa.accepts_input("aab"), dfa.accepts_input("aba"))
```

## `antimirov_automaton(regex, input_symbols)` (méthode de classe)

**Automate d'Antimirov** : un NFA dont les états sont les dérivées
*partielles* de l'expression. Il a au plus $n + 1$ états ($n$ = nombre de
lettres de l'expression), souvent bien moins que l'automate de Brzozowski.

```python
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA

regex = "(a|b)*a(a|b)(a|b)"
anti = ExtendedNFA.antimirov_automaton(regex, {"a", "b"})
brzo = ExtendedDFA.brzozowski_automaton(regex, {"a", "b"})
print(len(anti.states), "états contre", len(brzo.states))
print(anti.language_equals(brzo))
```

# Élimination d'états pas à pas (`ExtendedGNFA`)

Un GNFA (automate fini non déterministe généralisé) porte des expressions
régulières sur ses transitions. `ExtendedGNFA` hérite du `GNFA`
d'automata-lib et rend l'élimination d'états **pilotable** : on choisit
l'ordre, et on peut voir chaque étape. On l'obtient avec `to_gnfa()`.

## `eliminable_states()`

États qu'on peut éliminer : tous sauf l'état initial et l'état final
ajoutés par la construction. Triés par nom.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"p", "q"}, input_symbols={"a", "b"},
    transitions={"p": {"a": "q", "b": "p"}, "q": {"a": "p", "b": "q"}},
    initial_state="p", final_states={"q"},
)
print(dfa.to_gnfa().eliminable_states())
```

## `eliminate_state(state)`

Élimine **un** état et renvoie un nouveau GNFA équivalent : pour chaque
paire $(p, q)$, l'étiquette devient $r_4 \mid r_1 r_2^* r_3$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"p", "q"}, input_symbols={"a", "b"},
    transitions={"p": {"a": "q", "b": "p"}, "q": {"a": "p", "b": "q"}},
    initial_state="p", final_states={"q"},
)
g = dfa.to_gnfa().eliminate_state("p")
print(g.eliminable_states(), len(g.states))
```

## `elimination_steps(order=None)`

Liste de **tous les GNFA intermédiaires** : celui de départ, puis un après
chaque élimination, dans l'ordre `order` (par défaut, l'ordre de
`eliminable_states()`). Le dernier n'a plus que deux états.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"p", "q"}, input_symbols={"a", "b"},
    transitions={"p": {"a": "q", "b": "p"}, "q": {"a": "p", "b": "q"}},
    initial_state="p", final_states={"q"},
)
etapes = dfa.to_gnfa().elimination_steps(order=["q", "p"])
print([len(g.states) for g in etapes])
```

## `to_regex_with_order(order=None)`

Expression régulière obtenue en éliminant les états **dans l'ordre
donné**. Le langage est toujours le même, mais pas l'écriture : l'ordre
change la taille de l'expression. Renvoie `None` si le langage est vide.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"p", "q"}, input_symbols={"a", "b"},
    transitions={"p": {"a": "q", "b": "p"}, "q": {"a": "p", "b": "q"}},
    initial_state="p", final_states={"q"},
)
g = dfa.to_gnfa()
print(g.to_regex_with_order(["p", "q"]))
print(g.to_regex_with_order(["q", "p"]))
```

# Grammaires régulières

## `Grammar(variables, terminals, rules, start_variable)`

Classe de base d'une grammaire formelle. `rules` associe à chaque variable
une liste de productions ; une production est un tuple de symboles
(`()` est le mot vide $\varepsilon$).

```python
from automata_extensions.grammar.grammar import Grammar

g = Grammar(
    variables={"S"}, terminals={"a", "b"},
    rules={"S": [("a", "S", "b"), ()]},
    start_variable="S",
)
print(g)
```

## `RegularGrammar(variables, terminals, rules, start_variable)`

Grammaire **linéaire à droite** : chaque règle est $A \to aB$, $A \to a$ ou
$A \to \varepsilon$. Le constructeur vérifie cette forme et lève
`ValueError` sinon.

```python
from automata_extensions.grammar.grammar import RegularGrammar

g = RegularGrammar(
    variables={"S", "T"}, terminals={"a", "b"},
    rules={"S": [("a", "T")], "T": [("b", "S"), ()]},
    start_variable="S",
)
print(g)
try:
    RegularGrammar({"S"}, {"a"}, {"S": [("S", "a")]}, "S")
except ValueError as e:
    print("refusée :", e)
```

## `to_grammar()`

Grammaire régulière **équivalente à l'automate** : une variable par état,
une règle $p \to a\,q$ par transition, et $p \to \varepsilon$ pour chaque
état final. Complexité : $O(|Q| + |E|)$.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"S", "T"}, input_symbols={"a", "b"},
    transitions={"S": {"a": "T", "b": "S"}, "T": {"a": "T", "b": "S"}},
    initial_state="S", final_states={"T"},
)
print(dfa.to_grammar())
```

## `grammar_to_automaton(grammar)` (méthode de classe)

Construction inverse : **automate équivalent à une grammaire régulière**.
Un état par variable, plus un état acceptant pour les règles $A \to a$.

```python
from automata_extensions.fa.nfa import ExtendedNFA
from automata_extensions.grammar.grammar import RegularGrammar

g = RegularGrammar(                  # (ab)*a
    variables={"S", "T"}, terminals={"a", "b"},
    rules={"S": [("a", "T"), ("a",)], "T": [("b", "S")]},
    start_variable="S",
)
nfa = ExtendedNFA.grammar_to_automaton(g)
print(nfa.accepts_input("aba"), nfa.accepts_input("ab"))
```

## `derivation_tree(word)`

**Arbre de dérivation** d'un mot dans la grammaire de l'automate (pour une
grammaire linéaire à droite, c'est une chaîne). L'automate doit être un
DFA. Renvoie un `Node`.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"S", "T"}, input_symbols={"a", "b"},
    transitions={"S": {"a": "T", "b": "S"}, "T": {"a": "T", "b": "S"}},
    initial_state="S", final_states={"T"},
)
arbre = dfa.derivation_tree("ba")
print(arbre.sequence())
print(arbre.word())
```

## `Node(variable, leaf=None, child=None)` et `Leaf(symbol)`

Les nœuds de l'arbre de dérivation. Un `Node` contient la variable
courante, la feuille `Leaf` lue (le terminal) et le nœud suivant.
`word()` reconstruit le mot ; `sequence()` affiche les étapes.

```python
from automata_extensions.grammar.parse_tree import Leaf, Node

# Dérivation S => aT => ab
arbre = Node("S", Leaf("a"), Node("T", Leaf("b"), Node("U")))
print(arbre.word())
print(arbre.sequence())
```

## `myhill_nerode_language_classes()`

**Classes de résiduels** du langage (quotients à gauche distincts). Par le
théorème de Myhill-Nerode, il y en a autant que d'états dans le DFA
minimal. Renvoie un dictionnaire : mot représentatif (le plus court)
$\mapsto$ automate du résiduel.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(                   # mots qui finissent par "ab"
    states={"q0", "q1", "q2"}, input_symbols={"a", "b"},
    transitions={"q0": {"a": "q1", "b": "q0"}, "q1": {"a": "q1", "b": "q2"},
                 "q2": {"a": "q1", "b": "q0"}},
    initial_state="q0", final_states={"q2"},
)
classes = dfa.myhill_nerode_language_classes()
for mot, residuel in sorted(classes.items()):
    print(repr(mot), "-> accepte 'b' :", residuel.accepts_input("b"))
```

## `residual_automaton()`

**Automate des résiduels** : un état par résiduel distinct du langage, nommé
par son mot représentatif. C'est le DFA minimal, avec des noms d'états
parlants.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"q0", "q1", "q2"}, input_symbols={"a", "b"},
    transitions={"q0": {"a": "q1", "b": "q0"}, "q1": {"a": "q1", "b": "q2"},
                 "q2": {"a": "q1", "b": "q0"}},
    initial_state="q0", final_states={"q2"},
)
res = dfa.residual_automaton()
print(sorted(res.states), res.language_equals(dfa))
```

## `automaton_morphism(other, mapping)`

Vérifie que `mapping` (dictionnaire état $\mapsto$ état) est un
**morphisme d'automates** de `self` vers `other` : il envoie l'état initial
sur l'état initial, préserve les transitions et les états finaux.

```python
from automata_extensions.fa.dfa import ExtendedDFA

mod4 = ExtendedDFA(
    states={0, 1, 2, 3}, input_symbols={"a"},
    transitions={0: {"a": 1}, 1: {"a": 2}, 2: {"a": 3}, 3: {"a": 0}},
    initial_state=0, final_states={0, 2},
)
mod2 = ExtendedDFA(
    states={0, 1}, input_symbols={"a"},
    transitions={0: {"a": 1}, 1: {"a": 0}},
    initial_state=0, final_states={0},
)
print(mod4.automaton_morphism(mod2, {0: 0, 1: 1, 2: 0, 3: 1}))
print(mod4.automaton_morphism(mod2, {0: 0, 1: 0, 2: 0, 3: 0}))
```

# Expressions régulières (`regex_ast`)

Ce module représente une expression régulière par un **arbre de syntaxe
abstraite** (AST). Syntaxe acceptée : lettres et chiffres, `|`, `*`,
parenthèses.

## Les nœuds : `Empty`, `Epsilon`, `Symbol`, `Union`, `Concat`, `Star`

`Empty()` est le langage vide $\emptyset$, `Epsilon()` le mot vide,
`Symbol(c)` une lettre. `Union` et `Concat` prennent une liste de
sous-expressions ; `Star` une seule. Tous héritent de `RegexNode`.

```python
from automata_extensions.regex_ast import (
    Concat, Empty, Epsilon, Star, Symbol, Union)

e = Concat([Star(Union([Symbol("a"), Symbol("b")])), Symbol("c")])
print(e)
print(Empty(), Epsilon())
```

## `mk_union(nodes)`, `mk_concat(nodes)`, `mk_star(node)`

Constructeurs **simplifiants** : ils appliquent les règles algébriques
($\emptyset \mid r = r$, $\varepsilon \cdot r = r$, $\emptyset \cdot r =
\emptyset$, $(r^*)^* = r^*$, $r \mid r = r$...). À préférer aux
constructeurs bruts.

```python
from automata_extensions.regex_ast import (
    Empty, Epsilon, Symbol, mk_concat, mk_star, mk_union)

a = Symbol("a")
print(mk_union([a, Empty(), a]))
print(mk_concat([Epsilon(), a, Epsilon()]))
print(mk_concat([a, Empty()]))
print(mk_star(mk_star(a)))
```

## `parse_regex(text)`

Analyse une chaîne et renvoie l'AST. Priorités : `|` < concaténation <
`*`. Lève `ValueError` si l'expression est mal formée.

```python
from automata_extensions.regex_ast import parse_regex

ast = parse_regex("a(b|c)*")
print(type(ast).__name__, ast)
try:
    parse_regex("a(b")
except ValueError as e:
    print("erreur :", e)
```

## `to_string(node)`

Écrit un AST sous forme de chaîne.

```python
from automata_extensions.regex_ast import Star, Symbol, Union, to_string

print(to_string(Star(Union([Symbol("a"), Symbol("b")]))))
```

## `is_nullable(node)`

`True` si le mot vide appartient au langage de l'expression.

```python
from automata_extensions.regex_ast import is_nullable, parse_regex

print(is_nullable(parse_regex("a*b*")), is_nullable(parse_regex("a*b")))
```

## `derivative(node, symbol)`

**Dérivée de Brzozowski** sur l'AST (version « bas niveau » de
`brzozowski_derivative`).

```python
from automata_extensions.regex_ast import derivative, parse_regex

e = parse_regex("(ab|ac)*")
print(derivative(e, "a"))
print(derivative(derivative(e, "a"), "c"))
```

## `partial_derivatives(node, symbol)`

**Dérivées partielles d'Antimirov** : un *ensemble* d'expressions dont
l'union est la dérivée. Base de `antimirov_automaton`.

```python
from automata_extensions.regex_ast import parse_regex, partial_derivatives

e = parse_regex("ab|ac")
print(sorted(map(str, partial_derivatives(e, "a"))))
```

## `arden_lemma(coef_regex, const_regex)`

**Lemme d'Arden** : la solution de l'équation $X = A\,X \mid B$ (avec
$\varepsilon \notin A$) est $X = A^* B$.

```python
from automata_extensions.regex_ast import arden_lemma

print(arden_lemma("a", "b"))        # X = aX | b
```

## `solve_equation_system(equations, start_variable)`

Résout un **système d'équations rationnelles** par substitutions
successives puis lemme d'Arden. Format : `variable -> (coefficients,
constante)`, où `coefficients` associe une variable à une expression et
`None` signifie « pas de constante ». Complexité : $O(n^3)$.

```python
from automata_extensions.regex_ast import solve_equation_system

# X = aX | bY      Y = bY | ε  (le mot vide s'écrit "")
systeme = {
    "X": ({"X": "a", "Y": "b"}, None),
    "Y": ({"Y": "b"}, ""),
}
print(solve_equation_system(systeme, "X"))
```

# Visualisation (`VisualisationMixin`)

Ces méthodes demandent les dépendances facultatives : Graphviz (le
logiciel) et `pip install -e ".[visual]"`, sauf `export_tikz` qui n'a
besoin de rien.

## `export_dot()`

Code source **DOT** (Graphviz) de l'automate, sous forme de texte.

```python
# requiert : pygraphviz
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"}},
    initial_state="0", final_states={"1"},
)
dot = dfa.export_dot()
print(dot.splitlines()[0], "...", len(dot.splitlines()), "lignes")
```

## `export_svg(filename)`

Dessine l'automate dans une image **SVG**. Renvoie le nom du fichier.

```python
# requiert : pygraphviz
import os
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"}},
    initial_state="0", final_states={"1"},
)
fichier = dfa.export_svg("automate.svg")
print(fichier, os.path.getsize(fichier) > 0)
```

## `export_pdf(filename)`

Dessine l'automate dans un fichier **PDF**. Renvoie le nom du fichier.

```python
# requiert : pygraphviz
import os
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"}},
    initial_state="0", final_states={"1"},
)
fichier = dfa.export_pdf("automate.pdf")
print(fichier, os.path.getsize(fichier) > 0)
```

## `export_tikz(filename=None, standalone=False)`

Code **TikZ** (bibliothèque `automata` de LaTeX), prêt à coller dans un
rapport. Avec `filename`, le code est aussi écrit dans un fichier ; avec
`standalone=True`, c'est un document LaTeX complet, compilable seul.

```python
from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"}},
    initial_state="0", final_states={"1"},
)
print(dfa.export_tikz())
```

# Grammaires hors-contexte (`cfg`)

## `ContextFreeGrammar(variables, terminals, productions, start)`

Grammaire **hors-contexte**, immuable. `productions` est une liste de
couples `(variable, membre droit)`, le membre droit étant une suite de
symboles (vide pour $\varepsilon$).

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar(
    variables={"S"}, terminals={"a", "b"},
    productions=[("S", ["a", "S", "b"]), ("S", [])],
    start="S",
)
print(g)
```

## `from_text(text, start=None)` (méthode de classe)

Construit une grammaire depuis un **texte** : une règle par ligne,
`A -> ... | ...`, symboles séparés par des espaces, `ε` (ou `eps`) pour le
mot vide. L'axiome est par défaut le membre gauche de la première ligne.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("""
E -> E + T | T
T -> T * F | F
F -> ( E ) | x
""")
print(g.start, sorted(g.variables), sorted(g.terminals))
```

## `rules(variable)`

Membres droits des règles d'une variable, triés.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("S -> a S b | ε")
print(g.rules("S"))
```

## `nullable_variables()`

Variables **annulables** : celles qui dérivent le mot vide (point fixe).

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("""
S -> A B | a
A -> ε | b
B -> A A
""")
print(sorted(g.nullable_variables()))
```

## `generating_variables()`

Variables **productives** : celles qui dérivent au moins un mot de
terminaux.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("""
S -> a | B
B -> b B
""")
print(sorted(g.generating_variables()))   # B ne termine jamais
```

## `reachable_symbols()`

Symboles (variables et terminaux) **accessibles** depuis l'axiome.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("""
S -> a S | b
C -> c
""")
print(sorted(g.reachable_symbols()))
```

## `is_empty_language()`

`True` si la grammaire n'engendre **aucun** mot (l'axiome n'est pas
productif).

```python
from automata_extensions.cfg import ContextFreeGrammar

vide = ContextFreeGrammar.from_text("S -> a S")
print(vide.is_empty_language())
```

## `remove_useless()`

Supprime les symboles **inutiles** : d'abord les variables non productives,
puis les symboles inaccessibles. Le langage est inchangé.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("""
S -> a | B
B -> b B
C -> c
""")
print(g.remove_useless())
```

## `remove_epsilon()`

Supprime les **$\varepsilon$-productions**. Si le mot vide est dans le
langage, un nouvel axiome `S0 -> S | ε` est ajouté (seule
$\varepsilon$-production restante).

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("S -> a S b | ε")
print(g.remove_epsilon())
```

## `remove_unit_productions()`

Supprime les **règles unitaires** $A \to B$ : $A$ reçoit directement les
règles non unitaires des variables atteintes. Complexité :
$O(|V|^2 |P|)$.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("""
S -> A | a
A -> B
B -> b
""")
print(g.remove_unit_productions())
```

## `to_cnf()`

Grammaire équivalente en **forme normale de Chomsky** : toutes les règles
sont $A \to a$ ou $A \to BC$ (et éventuellement $S_0 \to \varepsilon$).
Étapes : START, TERM, BIN, DEL, UNIT, puis nettoyage.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("S -> a S b | ε")
cnf = g.to_cnf()
print(cnf)
print("Chomsky :", cnf.is_cnf())
```

## `is_cnf()`

`True` si la grammaire est déjà en forme normale de Chomsky.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("S -> a S b | ε")
print(g.is_cnf(), g.to_cnf().is_cnf())
```

## `cyk(word)` et `accepts(word)`

Le mot est-il engendré ? **Algorithme CYK** (Cocke, Younger, Kasami), sur
la forme normale de Chomsky. `accepts` est un synonyme. Le mot est une
chaîne (une lettre par terminal) ou une liste de terminaux.
Complexité : $O(n^3 |G|)$.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("S -> a S b | ε")
print(g.cyk("aabb"), g.cyk("aab"), g.accepts(""))
```

## `cyk_table(word)`

La **table CYK** : `table[l - 1][i]` est l'ensemble des variables qui
dérivent le facteur de longueur `l` qui commence en position `i`.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("S -> S S | ( S ) | ( )")
table = g.cyk_table("(())")
for longueur, ligne in enumerate(table, start=1):
    print(longueur, [sorted(case) for case in ligne])
```

## `cyk_parse(word)` et `tree_yield(tree)`

`cyk_parse` renvoie un **arbre de dérivation** du mot (dans la forme de
Chomsky), ou `None`. Un nœud est `(variable, fils_gauche, fils_droit)`,
une feuille `(variable, terminal)`. `tree_yield` relit le mot sur les
feuilles de l'arbre.

```python
from automata_extensions.cfg import ContextFreeGrammar, tree_yield

g = ContextFreeGrammar.from_text("S -> a S b | a b")
arbre = g.cyk_parse("aabb")
print(arbre)
print(tree_yield(arbre), g.cyk_parse("abb"))
```

## `earley_accepts(word)`

Même question que `cyk`, mais avec l'**algorithme d'Earley**, directement
sur la grammaire d'origine (sans conversion). Sert d'oracle indépendant
pour vérifier CYK. Complexité : $O(n^3 |G|)$ au pire.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("""
E -> E + T | T
T -> T * F | F
F -> ( E ) | x
""")
print(g.earley_accepts("x+x*x"), g.earley_accepts("x+*x"))
print(g.earley_accepts("(x+x)*x") == g.cyk("(x+x)*x"))
```

## `enumerate_words(max_length)`

Tous les mots engendrés de longueur au plus `max_length`, triés par
longueur puis alphabétiquement (terminaux d'un caractère).

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("S -> a S b | ε")
print(g.enumerate_words(6))
```

## `to_pda()`

**Automate à pile** équivalent (acceptation par pile vide). Raccourci de
`cfg_to_pda(grammar)`, voir la section suivante.

```python
from automata_extensions.cfg import ContextFreeGrammar

g = ContextFreeGrammar.from_text("S -> a S b | ε")
pda = g.to_pda()
print(pda, pda.accepts("aabb"), pda.accepts("abb"))
```

# Automates à pile (`pda`)

## `PDA(states, input_symbols, stack_symbols, transitions, initial_state, initial_stack_symbol, final_states=(), acceptance="final_state")`

Automate à pile **non déterministe**. `transitions` associe
`(état, lettre ou "", sommet de pile)` à un ensemble de
`(état d'arrivée, symboles empilés)` : le premier symbole empilé devient le
sommet, `""` dépile. `acceptance` vaut `"final_state"` ou `"empty_stack"`.

```python
from automata_extensions.pda import PDA

# { a^n b^n | n >= 1 }, acceptation par état final
pda = PDA(
    states={"q", "r", "f"}, input_symbols={"a", "b"},
    stack_symbols={"Z", "A"},
    transitions={
        ("q", "a", "Z"): {("q", "AZ")},
        ("q", "a", "A"): {("q", "AA")},
        ("q", "b", "A"): {("r", "")},
        ("r", "b", "A"): {("r", "")},
        ("r", "", "Z"): {("f", "Z")},
    },
    initial_state="q", initial_stack_symbol="Z", final_states={"f"},
)
print(pda)
```

## `initial_config()`

Configuration de départ : `(état initial, position 0, pile initiale)`. La
pile est un tuple dont le sommet est en tête.

```python
from automata_extensions.pda import PDA

pda = PDA(
    states={"q"}, input_symbols={"a"}, stack_symbols={"Z"},
    transitions={("q", "a", "Z"): {("q", "Z")}},
    initial_state="q", initial_stack_symbol="Z", final_states={"q"},
)
print(pda.initial_config())
```

## `accepts(word, max_stack_height=None)`

`True` si le mot est accepté (recherche en largeur parmi les calculs
possibles). `max_stack_height` borne la hauteur de pile, pour garantir que
la recherche termine sur les automates qui empilent sans lire.

```python
from automata_extensions.pda import PDA

pda = PDA(
    states={"q", "r", "f"}, input_symbols={"a", "b"},
    stack_symbols={"Z", "A"},
    transitions={
        ("q", "a", "Z"): {("q", "AZ")}, ("q", "a", "A"): {("q", "AA")},
        ("q", "b", "A"): {("r", "")}, ("r", "b", "A"): {("r", "")},
        ("r", "", "Z"): {("f", "Z")},
    },
    initial_state="q", initial_stack_symbol="Z", final_states={"f"},
)
print(pda.accepts("aaabbb"), pda.accepts("aabbb"))
```

## `find_run(word, max_stack_height=None)`

Un **calcul acceptant** : la liste des configurations
`(état, position, pile)` de la configuration initiale à une configuration
acceptante, ou `None` si le mot est refusé.

```python
from automata_extensions.pda import PDA

pda = PDA(
    states={"q", "r", "f"}, input_symbols={"a", "b"},
    stack_symbols={"Z", "A"},
    transitions={
        ("q", "a", "Z"): {("q", "AZ")}, ("q", "a", "A"): {("q", "AA")},
        ("q", "b", "A"): {("r", "")}, ("r", "b", "A"): {("r", "")},
        ("r", "", "Z"): {("f", "Z")},
    },
    initial_state="q", initial_stack_symbol="Z", final_states={"f"},
)
for config in pda.find_run("aabb"):
    print(config)
```

## `is_deterministic()`

`True` si l'automate est **déterministe** : au plus un choix dans chaque
situation, et pas de conflit entre une $\varepsilon$-transition et une
transition qui lit une lettre.

```python
from automata_extensions.cfg import ContextFreeGrammar
from automata_extensions.pda import PDA

det = PDA(
    states={"q"}, input_symbols={"a"}, stack_symbols={"Z"},
    transitions={("q", "a", "Z"): {("q", "Z")}},
    initial_state="q", initial_stack_symbol="Z", final_states={"q"},
)
non_det = ContextFreeGrammar.from_text("S -> a S | a").to_pda()
print(det.is_deterministic(), non_det.is_deterministic())
```

## `cfg_to_pda(grammar)`

Automate à pile (pile vide, un seul état `q`) **équivalent à une grammaire
hors-contexte**. La pile contient la partie de la forme sententielle qui
reste à dériver.

```python
from automata_extensions.cfg import ContextFreeGrammar
from automata_extensions.pda import cfg_to_pda

g = ContextFreeGrammar.from_text("S -> ( S ) S | ε")
pda = cfg_to_pda(g)
print(pda.acceptance, pda.accepts("(()())"), pda.accepts("(()"))
```

# Automates de Büchi (`buchi`)

Un automate de Büchi lit des **mots infinis**. Il accepte un mot si un
calcul passe **infiniment souvent** par un état acceptant. On manipule des
mots *ultimement périodiques* $u\,v^\omega$, donnés par un préfixe $u$ et
une boucle $v$.

## `BuchiAutomaton(states, input_symbols, transitions, initial_state, accepting_states)`

`transitions` associe un couple `(état, lettre)` à un ensemble d'états
d'arrivée (l'automate peut être non déterministe).

```python
from automata_extensions.buchi import BuchiAutomaton

# Mots infinis sur {a, b} qui contiennent une infinité de a
inf_a = BuchiAutomaton(
    states={0, 1}, input_symbols={"a", "b"},
    transitions={(0, "a"): {1}, (0, "b"): {0},
                 (1, "a"): {1}, (1, "b"): {0}},
    initial_state=0, accepting_states={1},
)
print(inf_a)
```

## `accepts_lasso(prefix, loop)`

`True` si le mot infini $\text{prefix}\cdot\text{loop}^\omega$ est accepté.

```python
from automata_extensions.buchi import BuchiAutomaton

inf_a = BuchiAutomaton(
    {0, 1}, {"a", "b"},
    {(0, "a"): {1}, (0, "b"): {0}, (1, "a"): {1}, (1, "b"): {0}},
    0, {1},
)
print(inf_a.accepts_lasso("b", "ab"))   # b(ab)^ω : infinité de a
print(inf_a.accepts_lasso("aaa", "b"))  # aaab^ω : un nombre fini de a
```

## `successors(state, letter)`

États atteignables depuis `state` en lisant `letter`.

```python
from automata_extensions.buchi import BuchiAutomaton

nd = BuchiAutomaton(
    {0, 1}, {"a", "b"},
    {(0, "a"): {0, 1}, (0, "b"): {0}, (1, "a"): {1}},
    0, {1},
)
print(sorted(nd.successors(0, "a")), sorted(nd.successors(1, "b")))
```

## `reachable_states()`

États atteignables depuis l'état initial.

```python
from automata_extensions.buchi import BuchiAutomaton

b = BuchiAutomaton(
    {0, 1, 2}, {"a"}, {(0, "a"): {1}, (1, "a"): {0}, (2, "a"): {2}},
    0, {2},
)
print(sorted(b.reachable_states()))
```

## `find_accepted_lasso()`

Un **mot infini accepté**, sous la forme `(prefix, loop)`, ou `None` si le
langage est vide : on cherche un état acceptant atteignable qui est sur un
cycle.

```python
from automata_extensions.buchi import BuchiAutomaton

b = BuchiAutomaton(
    {0, 1}, {"a", "b"},
    {(0, "b"): {1}, (1, "a"): {1}},
    0, {1},
)
print(b.find_accepted_lasso())          # le mot b a^ω
```

## `is_empty()`

`True` si l'automate n'accepte **aucun** mot infini.

```python
from automata_extensions.buchi import BuchiAutomaton

sans_cycle = BuchiAutomaton(
    {0, 1}, {"a"}, {(0, "a"): {1}}, 0, {1},   # 1 n'est sur aucun cycle
)
print(sans_cycle.is_empty())
```

## `intersection(other)`

Automate de Büchi de l'**intersection** des langages (construction de
Choueka : les états sont des triplets $(p, q, i)$, $i$ indiquant quel
automate doit passer par un état acceptant).

```python
from automata_extensions.buchi import BuchiAutomaton

inf_a = BuchiAutomaton(
    {0, 1}, {"a", "b"},
    {(0, "a"): {1}, (0, "b"): {0}, (1, "a"): {1}, (1, "b"): {0}}, 0, {1},
)
inf_b = BuchiAutomaton(
    {0, 1}, {"a", "b"},
    {(0, "b"): {1}, (0, "a"): {0}, (1, "b"): {1}, (1, "a"): {0}}, 0, {1},
)
les_deux = inf_a.intersection(inf_b)
print(les_deux.accepts_lasso("", "ab"), les_deux.accepts_lasso("", "a"))
```

## `union(other)`

Automate de Büchi de l'**union** des langages (union disjointe, plus un
nouvel état initial).

```python
from automata_extensions.buchi import BuchiAutomaton

inf_a = BuchiAutomaton(
    {0, 1}, {"a", "b"},
    {(0, "a"): {1}, (0, "b"): {0}, (1, "a"): {1}, (1, "b"): {0}}, 0, {1},
)
inf_b = BuchiAutomaton(
    {0, 1}, {"a", "b"},
    {(0, "b"): {1}, (0, "a"): {0}, (1, "b"): {1}, (1, "a"): {0}}, 0, {1},
)
l_un = inf_a.union(inf_b)
print(l_un.accepts_lasso("", "a"), l_un.accepts_lasso("", "b"))
```

## `from_dfa(dfa)` (méthode de classe)

Lit un DFA comme un automate de Büchi (ses états finaux deviennent
acceptants) : il accepte les mots infinis dont une infinité de préfixes
sont dans le langage du DFA.

```python
from automata_extensions.buchi import BuchiAutomaton
from automata_extensions.fa.dfa import ExtendedDFA

finit_par_a = ExtendedDFA(
    states={"x", "y"}, input_symbols={"a", "b"},
    transitions={"x": {"a": "y", "b": "x"}, "y": {"a": "y", "b": "x"}},
    initial_state="x", final_states={"y"},
)
b = BuchiAutomaton.from_dfa(finit_par_a)
print(b.accepts_lasso("", "ba"), b.accepts_lasso("a", "b"))
```

# Apprentissage d'automates : L\* d'Angluin (`learning`)

L'algorithme L\* **apprend le DFA minimal** d'un langage inconnu en posant
deux types de questions à un *enseignant* : « ce mot est-il dans le
langage ? » (appartenance) et « mon automate est-il le bon ? »
(équivalence, avec un contre-exemple sinon).

## `Teacher(alphabet)`

Classe **abstraite** de l'enseignant. Une sous-classe définit
`_is_member(mot)` et `_find_counterexample(hypothese)`. Les méthodes
publiques `membership` et `equivalence` comptent les questions posées
(`membership_queries`, `equivalence_queries`).

```python
from automata_extensions.learning import Teacher, angluin_lstar

class FinitParB(Teacher):
    """Mots qui se terminent par b (équivalence testée jusqu'à 6 lettres)."""

    def _is_member(self, mot):
        return mot.endswith("b")

    def _find_counterexample(self, hypothese):
        from itertools import product
        for n in range(7):
            for lettres in product(sorted(self.alphabet), repeat=n):
                mot = "".join(lettres)
                if hypothese.accepts_input(mot) != self._is_member(mot):
                    return mot
        return None

prof = FinitParB({"a", "b"})
dfa = angluin_lstar(prof)
print(len(dfa.states), "états ;", prof.membership_queries, "questions")
```

## `membership(word)` et `equivalence(hypothesis)`

Les deux questions de L\*. `equivalence` renvoie `None` si l'hypothèse est
correcte, sinon un contre-exemple.

```python
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.learning import DFATeacher

pair_a = ExtendedDFA(
    states={"0", "1"}, input_symbols={"a"},
    transitions={"0": {"a": "1"}, "1": {"a": "0"}},
    initial_state="0", final_states={"0"},
)
tout = ExtendedDFA(
    states={"0"}, input_symbols={"a"}, transitions={"0": {"a": "0"}},
    initial_state="0", final_states={"0"},
)
prof = DFATeacher(pair_a)
print(prof.membership("aa"), prof.membership("a"))
print(repr(prof.equivalence(tout)), prof.equivalence(pair_a))
```

## `DFATeacher(target)`

Enseignant dont le langage cible est celui d'un **DFA**. L'équivalence est
**exacte** et renvoie un contre-exemple de longueur minimale.

```python
from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.learning import DFATeacher, angluin_lstar

cible = ExtendedDFA(                 # mots qui finissent par "ab"
    states={"q0", "q1", "q2", "q3"}, input_symbols={"a", "b"},
    transitions={"q0": {"a": "q1", "b": "q0"}, "q1": {"a": "q1", "b": "q2"},
                 "q2": {"a": "q1", "b": "q0"}, "q3": {"a": "q3", "b": "q3"}},
    initial_state="q0", final_states={"q2"},
)
appris = angluin_lstar(DFATeacher(cible))
print(len(cible.states), "->", len(appris.states), appris.language_equals(cible))
```

## `PredicateTeacher(alphabet, predicate, max_length=8)`

Enseignant dont le langage est défini par une simple **fonction Python**.
L'équivalence est **approchée** : elle compare sur tous les mots de
longueur au plus `max_length`.

```python
from automata_extensions.learning import PredicateTeacher, angluin_lstar

prof = PredicateTeacher(
    {"a", "b"}, lambda mot: mot.count("a") % 3 == 0, max_length=7,
)
dfa = angluin_lstar(prof)
print(len(dfa.states), dfa.accepts_input("abaa"), dfa.accepts_input("ab"))
```

## `angluin_lstar(teacher)`

L'algorithme **L\*** (Angluin, 1987) : renvoie un DFA complet, minimal si
les réponses d'équivalence de l'enseignant sont exactes. Le nombre de
questions est polynomial en la taille du DFA minimal et la longueur des
contre-exemples.

```python
from automata_extensions.learning import PredicateTeacher, angluin_lstar

prof = PredicateTeacher({"0", "1"}, lambda m: m != "" and int(m, 2) % 3 == 0)
dfa = angluin_lstar(prof)
print(len(dfa.states), "états")
print(prof.membership_queries, "questions d'appartenance,",
      prof.equivalence_queries, "d'équivalence")
print(dfa.accepts_input("110"), dfa.accepts_input("111"))   # 6 et 7
```
