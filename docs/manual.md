# Excel Machine user manual

Use **Logic** to inspect gates, **[Adders](#5-add-two-bits)** to add two bits or **[Full Adder](#7-follow-the-carry)** to include an incoming carry. Each tab has independent switches. See the [byte adder and register guide](bytes.md) for the eight-bit circuits.

## 1. Set the switches

Open **Logic**. The two amber cells are editable. Select **B6** for input A or **D6** for B, choose 0 or 1 from the list or type the number and press Enter. The green READY label means both switches contain valid bits. A mint output is 1 and a navy output is 0. The numbers also convey the state without color.

![A equals 1 and B equals 0. The third reference row is highlighted.](excel-machine.png)

## 2. Follow the circuit

With A = 1 and B = 0, select **B12**. In the formula bar, find `--NOT(AND(B6,D6))`. AND is true only when both inputs are 1. NOT reverses it. The double minus converts the logical result to a number. This is NAND, which produces 1 in this example. The extra `IF` around the expression disables the circuit on bad input.

Now read the four probes in row 12, from left to right. P is 1. Combining A with P gives Q = 0. Combining B with P gives R = 1. The last gate receives 0 and 1 and returns 1. That is the XOR output in N6.

## 3. Change B and compare

Keep A at 1 and set D6 to 1. With both inputs high, P falls to 0, both Q and R rise to 1 and XOR falls to 0. OR still reads 1 because at least one input is high. This difference is what lets XOR represent the low bit of a sum.

![Both switches are high. AND and OR are high while XOR is low.](both.png)

Try 0 and 0, then 0 and 1. For each pair, compare the live values against the highlighted row in B16:N19. The reference values are fixed, so a wiring error in a live formula cannot change the expected result.

## 4. Recover from a bad input

Typing 2 normally triggers a validation message. Cancel the entry and choose a bit. If a paste or deletion bypasses validation, B8 reads INVALID, the probes and outputs show dashes, and the reference highlight disappears. Replace the bad value with a literal 0 or 1. To restore the original state, set B6 to 1 and D6 to 0.

![A value of 2 in D6 disables the circuit.](invalid.png)

## 5. Add two bits

Open **Adders**. A half-adder accepts two bits and has no carry input. The first amber cell, B6, starts at 1. The second, D6, starts at 0. Read **F6** as the carry (twos place) and **H6** as the sum (ones place). Together they give `01`. J6 keeps the leading zero so that you can see both positions. N6 shows the decimal value.

![The half-adder starts at one plus zero, producing binary 01.](half-adder-start.png)

Change D6 to 1. The switches now agree, so XOR produces 0. Both inputs are high, so AND produces 1. The result is one two and zero ones, written `10` in binary. Select B12 to see the shared NAND result P. The carry gate in F6 inverts P, while the other three gates in row 12 finish the XOR calculation.

![The half-adder shows carry 1 and sum 0 when both switches are high.](half-adder.png)

Set B6 to 0 and check that the result returns to `01`. Then set D6 to 0 to see `00`. Compare each pair with the highlighted row in the reference table. Switch back to **Logic** to confirm that its inputs stayed unchanged.

## 6. Check invalid input on Adders

Clear an input or paste an invalid value. If the editor blocks the change, cancel it. If the invalid value reaches the sheet, all four results and the probes show dashes. Enter 0 or 1 to restore the circuit.

![An invalid switch disables both bits and both number displays.](half-adder-invalid.png)

## 7. Follow the carry

Open **Full Adder**. The first two switches are A (**B6**) and B (**D6**). The third switch, **F6**, represents the carry arriving from the previous binary column. With carry in set to 0, the result matches the half-adder for the same A and B.

1. Set **B6**, **D6**, **F6** to **1, 1, 0**. Stage 1 adds A and B, producing sum 0 in L12 and carry 1 in N12. Stage 2 adds that sum to the incoming 0. Its carry N13 stays at 0. The output is binary `10`.

![Stage 1 produces the carry when both A and B are high.](full-adder-first.png)

2. Change **D6** to 0 and **F6** to 1. Stage 1 now produces sum 1 and carry 0. Stage 2 receives two ones, so its carry N13 lights up. The result is still `10`. Either stage can set the final carry in H6.

![Stage 2 produces the carry when the first sum and carry in are both high.](full-adder-second.png)

3. Set all three inputs to 1. Stage 1 produces a carry and a sum of 0. Stage 2 adds the incoming 1 to that 0. Both **H6** (carry out) and **J6** (sum) read 1. **L6** displays `11` and **N6** displays 3.
4. Try the remaining input combinations. The highlighted row in B17:N24 must match all three switches. To return to the initial state, enter **1, 0, 0**.

## 8. Check the incoming carry

Try typing 2 into F6. Cancel the validation warning if the editor blocks the entry. If a paste or deletion bypasses validation, B8 reads INVALID, both stages and all four outputs show dashes, and the truth table loses its highlight. Enter a literal 0 or 1 to resume.

![An invalid carry in disables both stages and the result.](full-adder-invalid.png)

## Cell formulas

Each sheet protects formulas against accidental edits without a password. Select a result to inspect it. The examples below use English Excel names and commas. Calc or a localized Excel installation may display different separators.

On Logic and Adders, B8 evaluates the following expression. `ISNUMBER` rejects blanks and text, `ISFORMULA` excludes calculated values, and `OR` restricts each number to a bit. `IFERROR` catches spreadsheet errors. The file stores `ISFORMULA` with the Excel compatibility prefix `_xlfn.`.

```excel
=IFERROR(IF(AND(AND(ISNUMBER(B6),NOT(ISFORMULA(B6)),OR(B6=0,B6=1)),AND(ISNUMBER(D6),NOT(ISFORMULA(D6)),OR(D6=0,D6=1))),"READY","INVALID"),"INVALID")
```

On Full Adder, the outer `AND` in B8 also checks `AND(ISNUMBER(F6),NOT(ISFORMULA(F6)),OR(F6=0,F6=1))` for the incoming carry.

On all three sheets, each live output uses `=IF($B$8="READY",expression,"-")`. The absolute reference keeps the guard fixed. Substitute the corresponding expression from this table.

### Logic

| Cell | Expression | Purpose |
| --- | --- | --- |
| F6 | `B12` | Display the first NAND result |
| H6 | `--NOT(AND(B6,B6))` | NOT A by tying both NAND inputs to A |
| J6 | `--NOT(AND(B12,B12))` | AND by inverting NAND |
| L6 | `--NOT(AND(H6,--NOT(AND(D6,D6))))` | OR by applying NAND to inverted A and B |
| B12 | `--NOT(AND(B6,D6))` | P is the NAND of the two switches |
| F12 | `--NOT(AND(B6,B12))` | Q combines A and P |
| J12 | `--NOT(AND(D6,B12))` | R combines B and P |
| N12 | `--NOT(AND(F12,J12))` | The fourth NAND gives XOR |
| N6 | `N12` | Show the XOR result alongside the other outputs |

### Adders

The four probes in row 12 use the same formulas as Logic, with references local to Adders. A fifth NAND in F6 inverts P to produce AND. The two display cells read the computed bits.

| Cell | Expression | Purpose |
| --- | --- | --- |
| F6 | `--NOT(AND(B12,B12))` | Carry is 1 only when both inputs are 1 |
| H6 | `N12` | Sum is 1 only when the inputs differ |
| J6 | `F6&H6` | Join carry and sum as two characters, preserving leading zeros |
| N6 | `IF(F6=1,2,H6)` | A carry implies a sum of 0 for a half-adder. Otherwise the value equals the sum bit |

### Full Adder

For each half-adder, **P** is the NAND of the two inputs. **Q** and **R** each combine one input with P. The NAND of Q and R gives XOR, the sum bit. Inverting P gives AND, the carry bit. In the table, `NAND(x,y)` is shorthand for the Excel expression `--NOT(AND(x,y))`.

| Signal | Stage 1 on row 12 | Stage 2 on row 13 |
| --- | --- | --- |
| P in F | `NAND(B6,D6)` | `NAND(L12,F6)` |
| Q in H | `NAND(B6,F12)` | `NAND(L12,F13)` |
| R in J | `NAND(D6,F12)` | `NAND(F6,F13)` |
| Sum in L | `NAND(H12,J12)` | `NAND(H13,J13)` |
| Carry in N | `NAND(F12,F12)` | `NAND(F13,F13)` |

The first carry C1 is **N12** and the second carry C2 is **N13**. The expression in H6 implements OR by inverting both carries and taking their NAND. Only the two display cells convert the result for reading.

| Cell | Expression | Purpose |
| --- | --- | --- |
| H6 | `NAND(NAND(N12,N12),NAND(N13,N13))` | Carry out is 1 if either stage produced a carry |
| J6 | `L13` | The second sum is the final low bit |
| L6 | `H6&J6` | Join carry out and sum in binary place order |
| N6 | `IF(H6=1,IF(J6=1,3,2),J6)` | Decode the four possible results as 0, 1, 2 or 3 |

### Highlighting

Conditional formatting highlights gate outputs, carry and sum equal to 1. On Logic and Adders, `=AND($B$8="READY",$B16=$B$6,$D16=$D$6)` compares the two inputs with each row. The row number in `$B16` and `$D16` advances from 16 to 19 while the switch addresses stay fixed.

Full Adder also highlights the active intermediate carry in N12 or N13. Its rule `=AND($B$8="READY",$B17=$B$6,$D17=$D$6,$F17=$F$6)` checks all three inputs for each reference row from 17 through 24.
