class CPU:
    def __init__(self, memory):
        self.registers = [0] * 16
        self.pc = 0
        self.ir = 0
        self.memory = memory
        self.running = True
        self.steps = 0

    def fetch(self):
        pass

    def decode(self):
        opcode = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        x = (self.ir >> 4) & 0xF
        y = self.ir & 0xF

        return opcode, r, x, y

    def execute(self):
        opcode, r, x, y = self.decode()

        if opcode == 4:
            self.registers[y] = self.registers[x]

        elif opcode == 5:
            result = self.registers[x] + self.registers[y]
            self.registers[r] = result & 0xFF
            self.registers[r] = self.registers[x] | self.registers[y]
            self.registers[r] = self.registers[x] & self.registers[y]
            self.registers[r] = self.registers[x] ^ self.registers[y]
        elif opcode == 10:
            value = self.registers[r]
            count = x % 8

            if count != 0:
                value = ((value >> count) | (value << (8 - count))) & 0xFF

            self.registers[r] = value    
        elif opcode == 11:
            if self.registers[r] == self.registers[0] or r == 0:
                self.pc = (x << 4) | y
        elif opcode == 12:
            self.running = False
        else:
            raise ValueError("INVALID INSTRUCTION")
        def step(self):
            self.fetch()
            self.steps += 1
        def run(self):
            while self.running:
             if self.steps >= 1000:
                self.running = False
                break

            self.step()
        def disassemble(self):
            opcode, r, x, y = self.decode()

        if opcode == 4:
            return f"MOVE R{x} <- R{y}"

        elif opcode == 5:
            return f"ADD R{r} <- R{x} + R{y}"
        elif opcode == 7:
            return f"OR R{r} <- R{x} OR R{y}"
        elif opcode == 7:
         return f"OR R{r} <- R{x} OR R{y}"

        elif opcode == 8:
         return f"AND R{r} <- R{x} AND R{y}"

        elif opcode == 9:
            return f"XOR R{r} <- R{x} XOR R{y}" 