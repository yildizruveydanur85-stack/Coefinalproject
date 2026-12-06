from float8 import add_float8, decode_float8


class CPU:
    def __init__(self, memory, start_addr=0x00):
        self.memory = memory
        self.registers = [0] * 16
        self.pc = start_addr & 0xFF
        self.current_pc = self.pc
        self.ir = 0
        self.running = True
        self.steps = 0
        self.halt_reason = ""
        self.outputs = []
        self.trace_logs = []

    def reset(self, start_addr=0x00):
        self.registers = [0] * 16
        self.pc = start_addr & 0xFF
        self.current_pc = self.pc
        self.ir = 0
        self.running = True
        self.steps = 0
        self.halt_reason = ""
        self.outputs = []
        self.trace_logs = []

    def get_register(self, index):
        return self.registers[index & 0xF]

    def set_register(self, index, value):
        self.registers[index & 0xF] = value & 0xFF

    def fetch(self):
        self.current_pc = self.pc
        high_byte = self.memory.read(self.pc)
        low_byte = self.memory.read((self.pc + 1) & 0xFF)
        self.ir = (high_byte << 8) | low_byte
        self.pc = (self.pc + 2) & 0xFF

    def decode(self):
        opcode = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        x = (self.ir >> 4) & 0xF
        y = self.ir & 0xF
        return opcode, r, x, y

    @staticmethod
    def to_signed(byte_val):
        return byte_val - 256 if byte_val >= 128 else byte_val

    def disassemble(self):
        opcode, r, x, y = self.decode()
        xy = (x << 4) | y

        if opcode == 1:
            return f"LOAD R{r:X} <- [{xy:02X}]"
        elif opcode == 2:
            return f"LOAD R{r:X} <- {xy:02X}"
        elif opcode == 3:
            return f"STORE [{xy:02X}] <- R{r:X}"
        elif opcode == 4:
            return f"MOVE R{y:X} <- R{x:X}"
        elif opcode == 5:
            return f"ADD R{r:X} <- R{x:X} + R{y:X}"
        elif opcode == 6:
            return f"FADD R{r:X} <- R{x:X} + R{y:X}"
        elif opcode == 7:
            return f"OR R{r:X} <- R{x:X} OR R{y:X}"
        elif opcode == 8:
            return f"AND R{r:X} <- R{x:X} AND R{y:X}"
        elif opcode == 9:
            return f"XOR R{r:X} <- R{x:X} XOR R{y:X}"
        elif opcode == 10:
            return f"ROTATE R{r:X}, {y}"
        elif opcode == 11:
            return f"JUMP R{r:X} == R0 -> {xy:02X}"
        elif opcode == 12:
            return "HALT"
        elif opcode == 13:
            return f"LOAD R{r:X} <- [R{y:X}]"
        elif opcode == 14:
            return f"STORE [R{y:X}] <- R{r:X}"
        elif opcode == 15:
            if y in (0, 1, 2, 3):
                return f"OUTPUT R{r:X} (mode {y})"
            return "INVALID"
        return "INVALID"

    def execute(self):
        opcode, r, x, y = self.decode()
        xy = (x << 4) | y
        changes = []

        if opcode == 1:
            old_val = self.registers[r]
            self.registers[r] = self.memory.read(xy) & 0xFF
            changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")

        elif opcode == 2:
            old_val = self.registers[r]
            self.registers[r] = xy
            changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")

        elif opcode == 3:
            old_mem = self.memory.read(xy)
            self.memory.write(xy, self.registers[r])
            changes.append(f"[{xy:02X}]: {old_mem:02X} -> {self.registers[r]:02X}")

        elif opcode == 4:
            old_val = self.registers[y]
            self.registers[y] = self.registers[x]
            changes.append(f"R{y:X}: {old_val:02X} -> {self.registers[y]:02X}")

        elif opcode == 5:
            old_val = self.registers[r]
            s_val = self.to_signed(self.registers[x])
            t_val = self.to_signed(self.registers[y])
            signed_sum = s_val + t_val
            self.registers[r] = (self.registers[x] + self.registers[y]) & 0xFF
            changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")
            if signed_sum < -128 or signed_sum > 127:
                changes.append("OVERFLOW")

        elif opcode == 6:
            old_val = self.registers[r]
            try:
                self.registers[r] = add_float8(self.registers[x], self.registers[y]) & 0xFF
                changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")
            except OverflowError:
                self.running = False
                self.halt_reason = f"FLOAT OVERFLOW at PC={self.current_pc:02X}"
                changes.append("FLOAT OVERFLOW")

        elif opcode == 7:
            old_val = self.registers[r]
            self.registers[r] = self.registers[x] | self.registers[y]
            changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")

        elif opcode == 8:
            old_val = self.registers[r]
            self.registers[r] = self.registers[x] & self.registers[y]
            changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")

        elif opcode == 9:
            old_val = self.registers[r]
            self.registers[r] = self.registers[x] ^ self.registers[y]
            changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")

        elif opcode == 10:
            old_val = self.registers[r]
            count = y % 8
            if count != 0:
                self.registers[r] = ((old_val >> count) | (old_val << (8 - count))) & 0xFF
            changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")

        elif opcode == 11:
            if self.registers[r] == self.registers[0] or r == 0:
                self.pc = xy
                changes.append(f"PC -> {self.pc:02X}")
            else:
                changes.append("no jump")

        elif opcode == 12:
            self.running = False
            self.halt_reason = f"HALT at PC={self.current_pc:02X}"
            changes.append("HALT")

        elif opcode == 13:
            addr = self.registers[y]
            old_val = self.registers[r]
            self.registers[r] = self.memory.read(addr) & 0xFF
            changes.append(f"R{r:X}: {old_val:02X} -> {self.registers[r]:02X}")

        elif opcode == 14:
            addr = self.registers[y]
            old_mem = self.memory.read(addr)
            self.memory.write(addr, self.registers[r])
            changes.append(f"[{addr:02X}]: {old_mem:02X} -> {self.registers[r]:02X}")

        elif opcode == 15:
            val = self.registers[r]
            if y == 0:
                out = f"{val:02X}"
                self.outputs.append(out)
                changes.append(f"OUT: {out}")
            elif y == 1:
                out = str(self.to_signed(val))
                self.outputs.append(out)
                changes.append(f"OUT: {out}")
            elif y == 2:
                out = chr(val)
                self.outputs.append(out)
                changes.append(f"OUT: {out}")
            elif y == 3:
                out = str(decode_float8(val))
                self.outputs.append(out)
                changes.append(f"OUT: {out}")
            else:
                self.running = False
                self.halt_reason = f"INVALID INSTRUCTION at PC={self.current_pc:02X}"
                changes.append("INVALID")

        else:
            self.running = False
            self.halt_reason = f"INVALID INSTRUCTION at PC={self.current_pc:02X}"
            changes.append("INVALID")

        trace_line = (
            f"{self.steps}: PC={self.current_pc:02X} IR={self.ir:04X} "
            f"{self.disassemble()} | {', '.join(changes)}"
        )
        self.trace_logs.append(trace_line)

    def step(self):
        if not self.running:
            return
        if self.steps >= 1000:
            self.current_pc = self.pc
            self.running = False
            self.halt_reason = f"STEP LIMIT REACHED at PC={self.pc:02X}"
            return
        self.fetch()
        self.steps += 1
        self.execute()

    def run(self):
        while self.running:
            self.step()

    def format_registers(self):
        row1 = " ".join(f"R{i:X}:{self.registers[i]:02X}" for i in range(8))
        row2 = " ".join(f"R{i:X}:{self.registers[i]:02X}" for i in range(8, 16))
        return f"{row1}\n{row2}"

    def get_final_state(self):
        return {
            "reason": self.halt_reason,
            "pc": self.current_pc,
            "steps": self.steps,
            "registers": list(self.registers),
            "formatted_registers": self.format_registers(),
            "outputs": list(self.outputs),
            "trace": list(self.trace_logs),
        }