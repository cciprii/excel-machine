# LibreOffice Calc integration tests

**Passed**

Regenerate this report with `python3 report.py --calc` on Ubuntu.
The suite builds a temporary workbook and checks the recalculated cells in Calc.
Each exhaustive test iterates over all 256 × 256 unsigned input pairs.

```text
test_all_byte_differences (tests.calc.CalcTest.test_all_byte_differences)
Check byte, binary, borrow, exact difference, zero and carry for 65,536 pairs. ... ok
test_all_byte_sums (tests.calc.CalcTest.test_all_byte_sums)
Recalculate all 65,536 operand pairs and check every result field. ... ok
test_all_switch_pairs_and_probes (tests.calc.CalcTest.test_all_switch_pairs_and_probes)
Compare displayed outputs and all four XOR stages with bitwise results. ... ok
test_bad_values_and_recovery (tests.calc.CalcTest.test_bad_values_and_recovery)
Check that bad input disables all live values and recovery restores them. ... ok
test_byte_carries_and_stages (tests.calc.CalcTest.test_byte_carries_and_stages)
Follow both half-adders and the outgoing carry across byte boundaries. ... ok
test_full_adder (tests.calc.CalcTest.test_full_adder)
Check all gate probes, both carry paths and both displays for eight triples. ... ok
test_half_adder (tests.calc.CalcTest.test_half_adder)
Exercise all four input pairs and verify carry, sum, both displays and probes. ... ok
test_invalid_byte_inputs (tests.calc.CalcTest.test_invalid_byte_inputs)
A bypassed input rule must disable the entire ripple chain until repaired. ... ok
test_register_trace_and_recovery (tests.calc.CalcTest.test_register_trace_and_recovery)
Verify the example program, history edits and invalid-row propagation. ... ok
test_register_transitions (tests.calc.CalcTest.test_register_transitions)
Test all control combinations and each bit of both registers after every tick. ... ok
test_subtraction_trace (tests.calc.CalcTest.test_subtraction_trace)
Inspect the inverted byte and the carry through each of the eight stages. ... ok
test_switches_are_independent (tests.calc.CalcTest.test_switches_are_independent)
Keep the three sheets independent when changing their switches. ... ok

----------------------------------------------------------------------
Ran 12 tests in 14.778s

OK
```
