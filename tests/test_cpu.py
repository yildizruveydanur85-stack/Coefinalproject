from memory import Memory
from cpu import CPU


def load_bytes(memory, program):
    for addr, high_byte, low_byte in program:
        memory.write(addr, high_byte)
        memory.write((addr + 1) & 0xFF, low_byte)


def test_loop_and_jump():
    mem = Memory()
    program = [
        (0x00, 0x20, 0x03),
        (0x02, 0x21, 0x01),
        (0x04, 0x22, 0x00),
        (0x06, 0x23, 0x00),
        (0x08, 0x52, 0x21),
        (0x0A, 0x53, 0x32),
        (0x0C, 0xB2, 0x10),
        (0x0E, 0xB0, 0x08),
        (0x10, 0x33, 0x20),
        (0x12, 0xF3, 0x01),
        (0x14, 0xC0, 0x00),
    ]
    load_bytes(mem, program)

    cpu = CPU(mem, start_addr=0x00)
    cpu.run()
    state = cpu.get_final_state()

    assert state["reason"] == "HALT at PC=14"
    assert state["steps"] == 18
    assert state["registers"][0] == 0x03
    assert state["registers"][2] == 0x03
    assert state["registers"][3] == 0x06
    assert mem.read(0x20) == 0x06
    assert state["outputs"] == ["6"]


def test_twos_complement_and_overflow():
    mem = Memory()
    program = [
        (0x00, 0x21, 0xFB),
        (0x02, 0x22, 0x08),
        (0x04, 0x53, 0x12),
        (0x06, 0xF3, 0x01),
        (0x08, 0x24, 0x7F),
        (0x0A, 0x25, 0x01),
        (0x0C, 0x56, 0x45),
        (0x0E, 0xF6, 0x01),
        (0x10, 0xC0, 0x00),
    ]
    load_bytes(mem, program)

    cpu = CPU(mem, start_addr=0x00)
    cpu.run()
    state = cpu.get_final_state()

    assert state["reason"] == "HALT at PC=10"
    assert state["registers"][3] == 0x03
    assert state["registers"][6] == 0x80
    assert state["outputs"] == ["3", "-128"]
    assert "OVERFLOW" in state["trace"][6]

def test_unconditional_jump_and_step_limit():
    mem = Memory()
    program = [
        (0x00, 0x20, 0x05),
        (0x02, 0xB0, 0x06),
        (0x04, 0x21, 0x99),
        (0x06, 0xC0, 0x00),
    ]   
    load_bytes(mem, program)

    cpu = CPU(mem, start_addr=0x00)
    cpu.run()
    state = cpu.get_final_state()

    assert state["reason"] == "HALT at PC=06"
    assert state["registers"][0] == 0x05
    assert state["registers"][1] == 0x00

    mem_loop = Memory()
    load_bytes(mem_loop, [(0x00, 0xB0, 0x00)])
    cpu_loop = CPU(mem_loop, start_addr=0x00)
    cpu_loop.run()
    loop_state = cpu_loop.get_final_state()

    assert loop_state["steps"] == 1000
    assert loop_state["reason"] == "STEP LIMIT REACHED at PC=00"