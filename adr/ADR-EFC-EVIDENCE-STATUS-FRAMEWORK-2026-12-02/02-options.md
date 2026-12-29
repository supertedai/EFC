# Options considered

## A — Keep one PASS label and add footnotes

Rejected. A footnote does not survive copying, and the label is what gets quoted downstream. The audit found exactly this failure: `PASS (structural)` travelled into the λCDM note and into growth-sector inputs while the scope stayed behind.

## B — One linear ladder: PROPOSED → NUMERICALLY VERIFIED → STRUCTURALLY DERIVED → PHYSICALLY VALIDATED → UNRESOLVED

Rejected. `UNRESOLVED` is not the top rung of an evidence ladder; it answers a different question. A quantity can be numerically verified *and* unresolved (1.16 is: verified as a generic-AQUAL calibration, unresolved as a physical EFC constant). A linear ladder forces a false choice and would push people to write `PHYSICALLY VALIDATED` when they mean "settled within a model".

## C — Two orthogonal dimensions plus four mandatory axes

Chosen. Evidence class answers *what kind of support exists*; resolution answers *whether the claim as posed is settled*. They vary independently, and the pair is short enough to write on one line: `NUMERICALLY VERIFIED / UNRESOLVED`.

## D — One ADR per paper or per subfield

Rejected. With four parallel research tracks this produces four ontologies that drift, which is the failure mode already observed in the ledger twins (`efc_ledger_speil.py` exists because one twin was translated and the other was not).

## E — Machine-enforced schema now

Deferred, not rejected. A schema needs a proven vocabulary first; writing one now would freeze guesses. This ADR defines the vocabulary and the admission criteria; a schema can follow once the pilot has been applied in practice.
