import argparse
import json
import sys


MEMORY_SIZE = 2048

INSTRUCTION_SPECS = {
    53: {
        "name": "load_const",
        "size": 5,
        "fields": [("A", 0, 6), ("B", 6, 19), ("C", 25, 11)],
    },
    6: {
        "name": "read_mem",
        "size": 4,
        "fields": [("A", 0, 6), ("B", 6, 11), ("C", 17, 11)],
    },
    41: {
        "name": "write_mem",
        "size": 4,
        "fields": [("A", 0, 6), ("B", 6, 11), ("C", 17, 11)],
    },
    29: {
        "name": "gt",
        "size": 5,
        "fields": [("A", 0, 6), ("B", 6, 11), ("C", 17, 11), ("D", 28, 11)],
    },
}


def parse_range(range_str):
    parts = range_str.split(":", 1)
    if len(parts) != 2:
        raise ValueError(
            "Диапазон адресов должен иметь формат 'начало:конец', "
            "например '0:50'"
        )
    start = int(parts[0])
    end = int(parts[1])
    if start < 0 or end < start or end > MEMORY_SIZE:
        raise ValueError(
            f"Некорректный диапазон адресов '{range_str}' "
            f"для памяти размера {MEMORY_SIZE}"
        )
    return start, end


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Интерпретатор для УВМ (Этап 4: АЛУ и команда '>')"
    )
    parser.add_argument(
        "program_path",
        help="Путь к бинарному файлу с ассемблированной программой",
    )
    parser.add_argument(
        "dump_path",
        help="Путь к JSON-файлу для сохранения дампа памяти",
    )
    parser.add_argument(
        "memory_range",
        help="Диапазон адресов памяти для дампа в формате "
        "'start:end' (например, '0:64')",
    )
    return parser.parse_args(argv)


def decode_instruction(data, offset):
    if offset >= len(data):
        raise ValueError(
            f"Выход за пределы буфера программы по смещению {offset}"
        )

    first_byte = data[offset]
    opcode = first_byte & 0x3F

    if opcode not in INSTRUCTION_SPECS:
        raise ValueError(
            f"Неизвестный код операции {opcode} по смещению {offset}"
        )

    spec = INSTRUCTION_SPECS[opcode]
    size = spec["size"]

    if offset + size > len(data):
        raise ValueError(
            f"Недостаточно байт для команды {spec['name']} "
            f"(код {opcode}) по смещению {offset}"
        )

    raw_bytes = data[offset : offset + size]
    word = int.from_bytes(raw_bytes, byteorder="little")

    instr = {}
    for field_name, bit_offset, bit_width in spec["fields"]:
        mask = (1 << bit_width) - 1
        instr[field_name] = (word >> bit_offset) & mask

    return instr, offset + size


def check_addr(addr, memory_size):
    if addr < 0 or addr >= memory_size:
        raise ValueError(
            f"Адрес {addr} выходит за пределы памяти "
            f"(0..{memory_size - 1})"
        )


def execute_instruction(instr, memory):
    opcode = instr["A"]

    if opcode == 53:
        value = instr["B"]
        addr = instr["C"]
        check_addr(addr, len(memory))
        memory[addr] = value
        return

    if opcode == 6:
        addr_result = instr["B"]
        addr_ptr = instr["C"]
        check_addr(addr_ptr, len(memory))
        ptr_val = memory[addr_ptr]
        check_addr(ptr_val, len(memory))
        check_addr(addr_result, len(memory))
        memory[addr_result] = memory[ptr_val]
        return

    if opcode == 41:
        addr_operand = instr["B"]
        addr_ptr = instr["C"]
        check_addr(addr_operand, len(memory))
        check_addr(addr_ptr, len(memory))
        ptr_val = memory[addr_ptr]
        check_addr(ptr_val, len(memory))
        memory[ptr_val] = memory[addr_operand]
        return

    if opcode == 29:
        addr_left = instr["B"]
        addr_right = instr["C"]
        addr_result_ptr = instr["D"]
        check_addr(addr_left, len(memory))
        check_addr(addr_right, len(memory))
        check_addr(addr_result_ptr, len(memory))
        target_addr = memory[addr_result_ptr]
        check_addr(target_addr, len(memory))
        if memory[addr_left] > memory[addr_right]:
            memory[target_addr] = 1
        else:
            memory[target_addr] = 0
        return

    raise ValueError(f"Неподдерживаемый код операции {opcode}")


def run_program(binary_data, memory):
    code_end = len(binary_data)
    if code_end > len(memory):
        raise ValueError("Размер программы превышает объём памяти УВМ")

    for i in range(code_end):
        memory[i] = binary_data[i]

    pc = 0
    while pc < code_end:
        instr, next_pc = decode_instruction(binary_data, pc)
        execute_instruction(instr, memory)
        pc = next_pc


def build_memory_dump(memory, start, end):
    return {str(addr): memory[addr] for addr in range(start, end)}


def main(argv=None):
    args = parse_args(argv)
    start, end = parse_range(args.memory_range)

    with open(args.program_path, "rb") as f:
        binary_data = f.read()

    memory = [0] * MEMORY_SIZE
    run_program(binary_data, memory)

    dump_data = build_memory_dump(memory, start, end)
    with open(args.dump_path, "w", encoding="utf-8") as out_f:
        json.dump(dump_data, out_f, indent=2, ensure_ascii=False)

    print(
        f"Выполнение завершено. Дамп сохранён в '{args.dump_path}' "
        f"(адреса {start}..{end - 1})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())