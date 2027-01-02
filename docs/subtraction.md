# Subtract two unsigned bytes

Open **Subtraction**. Enter whole numbers from 0 to 255 in the amber cells **B6** (A) and **D6** (B). The adder computes A minus B. **J6** shows the eight bits interpreted as an unsigned byte and **N6** shows the exact difference, which can range from −255 to 255.

## 1. Follow 9 − 3

Start with the default inputs, 9 and 3. **F6** reads `00000110`, **J6** reads 6 and **L6** (borrow) reads 0.

![Nine minus three produces six with a final carry of one and no borrow](subtraction-positive.png)

Compare the **NOT B** column with B written in binary. The byte for 3 is `00000011`. Its inverted bits read `11111100` from bottom to top. The initial carry in **H12** supplies the extra 1 required for two’s complement. The gates add 9, 252 and 1. The total is 262, so a carry leaves bit 7 and the low byte is 6.

## 2. Swap the operands

Set **B6** to 3 and **D6** to 9. The low byte is now `11111010`, or 250. No final carry leaves bit 7, so the borrow flag becomes 1. The exact difference is 250 − 256 = −6.

![Three minus nine produces byte 250, borrow one and exact result minus six](subtraction-borrow.png)

The high bit alone cannot tell you whether the result is negative. For example, 255 − 0 and 0 − 1 both leave byte 255. The borrow flag distinguishes them.

## 3. Check equality and boundaries

Set both inputs to 9. The **ZERO** flag in **D20** lights up when all eight result bits are zero. The final carry is 1, so borrow is 0.

![Equal operands produce a zero byte and set the zero flag](subtraction-zero.png)

| A | B | Binary F6 | Byte J6 | Carry H20 | Borrow L6 | Zero D20 | Exact N6 |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 9 | 3 | `00000110` | 6 | 1 | 0 | 0 | 6 |
| 3 | 9 | `11111010` | 250 | 0 | 1 | 0 | −6 |
| 9 | 9 | `00000000` | 0 | 1 | 0 | 1 | 0 |
| 255 | 0 | `11111111` | 255 | 1 | 0 | 0 | 255 |
| 0 | 1 | `11111111` | 255 | 0 | 1 | 0 | −1 |
| 0 | 255 | `00000001` | 1 | 0 | 1 | 0 | −255 |

## 4. Recover from invalid input

Try typing 256. Cancel the validation warning if the editor blocks the entry. If an invalid value reaches either switch, **B8** shows INVALID and dashes replace every live value, including the flags. Restore B6 to 9 and D6 to 3.

![An invalid operand disables the subtraction circuit](subtraction-invalid.png)

## Inspect the formulas

Select any output to see its formula. The same [byte validation and half-adder wiring](bytes.md#how-the-formulas-work) apply here. Each expression is guarded by `IF($B$8="READY",expression,"-")`.

| Cells | Calculation |
| --- | --- |
| D12:D19 | Extract each bit of A with `MOD(INT(B6/weight),2)`, where weights run from 1 to 128. |
| F12:F19 | Extract each bit of B in the same way, then invert it by feeding it to both NAND inputs. For bit 0 the expression is `--NOT(AND(MOD(INT(D6/1),2),MOD(INT(D6/1),2)))`. |
| H12:H19 | Start with 1. Each following row reads the preceding carry in column L. |
| Rows 24–39 | Inspect the [two half-adders](manual.md#full-adder) for each bit. Each pair takes A and inverted B, then adds the incoming carry to the first sum. |
| J12:J19 and L12:L19 | Read the second sum and combine both half-adder carries with OR, using the same NAND gates as the byte adder. |
| F6 and J6 | Join J19 through J12 with `&` and decode the byte with `SUMPRODUCT(J12:J19,N12:N19)`. |
| H20 and L6 | H20 shows the final carry L19. L6 uses `--NOT(AND(L19,L19))` to invert it into a borrow. |
| D20 | `--NOT(OR(J12:J19))` returns 1 only when all eight result bits are zero. |
| N6 | `J6-256*L6` converts the computed byte and borrow into the exact difference for display. |
