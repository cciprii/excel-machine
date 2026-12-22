# Logic worksheet manual

## 1. Set the switches

Open **Logic**. The two amber cells are editable. Select **B6** for input A or **D6** for B, choose 0 or 1 from the list or type the number and press Enter. The green READY label means both switches contain valid bits. A mint output is 1 and a navy output is 0. The numbers also convey the state without color.

![A equals 1 and B equals 0. The third reference row is highlighted.](excel-machine.png)

## 2. Follow the circuit

With A = 1 and B = 0, select **F6**. In the formula bar, find `--NOT(AND(B6,D6))`. AND is true only when both inputs are 1. NOT reverses it. The double minus converts the logical result to a number. This is NAND, which produces 1 in this example. The extra `IF` around the expression disables the circuit on bad input.

Now read the four probes in row 12, from left to right. P is 1. Combining A with P gives Q = 0. Combining B with P gives R = 1. The last gate receives 0 and 1 and returns 1. That is the XOR output in N6.

## 3. Change B and compare

Keep A at 1 and set D6 to 1. With both inputs high, P falls to 0, both Q and R rise to 1 and XOR falls to 0. OR still reads 1 because at least one input is high. This difference is what lets XOR represent the low bit of a sum.

![Both switches are high. AND and OR are high while XOR is low.](both.png)

Try 0 and 0, then 0 and 1. For each pair, compare the live values against the highlighted row in B16:N19. The reference values are fixed, so a wiring error in a live formula cannot change the expected result.

## 4. Recover from a bad input

Typing 2 normally triggers a validation message. Cancel the entry and choose a bit. If a paste or deletion bypasses validation, B8 reads INVALID, the probes and outputs show dashes, and the reference highlight disappears. Replace the bad value with a literal 0 or 1. To restore the original state, set B6 to 1 and D6 to 0.

![A value of 2 in D6 disables the circuit.](invalid.png)

## Cell formulas

The sheet protects formulas against accidental edits without a password. Select a result to inspect it. The examples below use English Excel names and commas. Calc or a localized Excel installation may display different separators.

B8 evaluates the following expression. `ISNUMBER` rejects blanks and text, `ISFORMULA` excludes calculated values, and `OR` restricts each number to a bit. `IFERROR` catches spreadsheet errors. The file stores `ISFORMULA` with the Excel compatibility prefix `_xlfn.`.

```excel
=IFERROR(IF(AND(AND(ISNUMBER(B6),NOT(ISFORMULA(B6)),OR(B6=0,B6=1)),AND(ISNUMBER(D6),NOT(ISFORMULA(D6)),OR(D6=0,D6=1))),"READY","INVALID"),"INVALID")
```

Each live cell uses `=IF($B$8="READY",expression,"-")`. The absolute reference keeps the guard fixed. Substitute the corresponding expression from this table.

| Cell | Expression | Purpose |
| --- | --- | --- |
| F6 | `--NOT(AND(B6,D6))` | NAND of the two switches |
| H6 | `--NOT(AND(B6,B6))` | NOT A by tying both NAND inputs to A |
| J6 | `--NOT(AND(F6,F6))` | AND by inverting NAND |
| L6 | `--NOT(AND(H6,--NOT(AND(D6,D6))))` | OR by applying NAND to inverted A and B |
| B12 | `F6` | P reuses the first NAND result |
| F12 | `--NOT(AND(B6,B12))` | Q combines A and P |
| J12 | `--NOT(AND(D6,B12))` | R combines B and P |
| N12 | `--NOT(AND(F12,J12))` | The fourth NAND gives XOR |
| N6 | `N12` | Show the XOR result alongside the other outputs |

Conditional formatting highlights live results equal to 1. For the reference table, `=AND($B$8="READY",$B16=$B$6,$D16=$D$6)` compares the two inputs with each row. The row number in `$B16` and `$D16` advances from 16 to 19 while the switch addresses stay fixed.
