# Byte adder and registers

These worksheets run independently. You can experiment with clock signals without changing the two operands on **Byte Adder**. The [Subtraction worksheet](subtraction.md) reuses the same eight full-adders. All circuits run in cells. Python builds the workbook and tests it.

## 1. Follow a carry through eight bits

Open **Byte Adder**. Only the amber operands **B6** and **D6** are editable. Each takes a whole number from 0 to 255. The initial operands are 127 and 1.

![127 plus 1 produces binary 10000000 with no final carry](byte-adder.png)

Start at bit 0 in row 12. Both operand bits are 1, so the first sum bit is 0 and the carry is 1. Follow the mint cells from **L12** to **H13** and continue down the rows. Bit 7 receives the carry and produces a 1 with no further carry. Read **J19** through **J12** from bottom to top to get `10000000`.

## 2. Compare the low byte and the total

Change **B6** to 255 and leave **D6** at 1. All eight sum bits are zero. The carry out of bit 7 has weight 256, so you see a byte of 0, a carry of 1 and a total of 256. The carry indicates unsigned overflow.

![255 plus 1 carries beyond the byte](byte-carry.png)

Try these pairs to check the display.

| A | B | Binary F6 | Byte J6 | Carry L6 | Total N6 |
| ---: | ---: | --- | ---: | ---: | ---: |
| 0 | 0 | `00000000` | 0 | 0 | 0 |
| 127 | 1 | `10000000` | 128 | 0 | 128 |
| 85 | 170 | `11111111` | 255 | 0 | 255 |
| 255 | 1 | `00000000` | 0 | 1 | 256 |
| 255 | 255 | `11111110` | 254 | 1 | 510 |

## 3. Inspect the half-adders

Restore 127 and 1. Scroll to row 24. Each bit occupies two rows. The first stage adds the two operand bits, and the second adds the carry from the previous bit to that first sum. Compare rows 24 and 25 with rows 26 and 27. The first bit produces its carry in stage 1. The next bit produces its carry in stage 2.

![Two half-adders for each bit of 127 plus 1](byte-gates.png)

Try typing 256. If the editor blocks the input, cancel it. A pasted invalid byte or an empty input turns the status to INVALID and replaces live outputs with dashes. Enter a valid integer to restore the circuit.

![The adder disables the outputs when an operand is 256](byte-invalid.png)

## 4. Load, hold and reset the registers

Open **Registers**. R0 and R1 each store eight bits and start at zero. Rows 11 through 18 represent eight consecutive clock edges. Each row samples the amber inputs once. Editing an earlier row recalculates that tick and all later states. The top strip shows the state after tick 8.

![The sample trace loads R0 and R1 separately, holds, writes both and resets](registers.png)

1. Read the first two ticks. Tick 1 loads 127 into R0. Tick 2 loads 1 into R1 while R0 keeps 127.
2. At tick 3, DATA is 99 and both loads are 0. The outputs stay at 127 and 1. Change **F13** to 1 and watch **L13** become 99. R1 stays at 1. Set **F13** back to 0.
3. Tick 5 loads 255 into both registers. At tick 6, both loads are still 1 but reset is also 1, so both results are zero. Change **J16** to 0 to see both load 42. Restore **J16** to 1.
4. Tick 7 loads 13 into R1. Tick 8 loads 7 into R0. The final display reads R0 = `00000111` and R1 = `00001101`. Change **D18** to 255 and observe that only R0 changes. Restore **D18** to 7.
5. Scroll down to the bit tables. R0 is in rows 24–31 and R1 in rows 35–42. Each row reads from bit 7 at the left to bit 0 at the right. Select a bit to inspect its gate formula.

![The individual stored bits at each tick for both registers](register-bits.png)

**Input recovery.** DATA must be a whole byte. The two load controls and reset must be 0 or 1. If an invalid value reaches a cell, that tick and all later ticks become INVALID because their history is incomplete. Earlier results stay visible. Correct the first invalid row to resume. In this example, change **F13** back to 0.

![An invalid load at tick 3 preserves the first two tick results](register-invalid.png)

## How the formulas work

### Input conversion and validation

The byte check for B6 is `AND(ISNUMBER(B6),NOT(ISFORMULA(B6)),B6>=0,B6<=255,B6=INT(B6))`. The two operands must pass for B8 to read READY. On Registers, column P combines the DATA check, three [bit checks](manual.md#cell-formulas) and the preceding status starting at tick 2. `IFERROR` converts any input error into INVALID. Each live value uses `IF(status="READY",expression,"-")`.

`MOD(INT(input/weight),2)` extracts one input bit. The weight of bit i is 2 raised to i. This conversion lets the switches take decimal bytes while the full-adders and register gates work with individual bits.

### Ripple-carry addition

- **D12:D19 and F12:F19** decode the two operands. **H12** starts at zero and **H13:H19** each reference the preceding L cell.
- **Rows 24–39** repeat the [full-adder wiring](manual.md#full-adder) eight times. The P, Q, R, sum and carry columns are F, H, J, L and N. For bit 0, stage 1 takes D12 and F12, then stage 2 takes L24 and H12. The next pair of rows processes bit 1, and so on.
- **J12** reads L25. **L12** combines the two half-adder carries as `NAND(NAND(N24,N24),NAND(N25,N25))`. This is OR by De Morgan's law. The same wiring repeats to bit 7. Here `NAND(x,y)` abbreviates `--NOT(AND(x,y))`.
- **F6** joins J19 down to J12 with `&`. **J6** uses `SUMPRODUCT(J12:J19,N12:N19)` to decode those bits with weights 1 through 128. **L6** reads L19. **N6** displays `J6+256*L6`. These conversions use the gate outputs.

### Clocked storage

Each bit uses its own previous value Q, a data bit D, its register's load enable E and the common reset R. The first tick uses Q = 0. With `NOT(x) = NAND(x,x)`, the circuit implements the following expressions.

```text
selected = NAND(NAND(E,D), NAND(NOT(E),Q))
next     = NOT(NAND(selected,NOT(R)))
```

For example, R0 bit 0 at tick 2 is **R25**. It reads data from `MOD(INT(D12/1),2)`, the preceding bit from R24, load from F12 and reset from J12. R1 bit 0 at the same tick is **R36** and reads R35 and H12 instead. This dependency on an earlier row avoids circular references.

Each decimal result in L and N weights the eight stored bits by 128, 64, 32, 16, 8, 4, 2 and 1. The top strip joins the last bit rows with `&`, reads L18 and N18 for decimal values and P18 for overall status. The trace has eight editable ticks and no real-time clock.
