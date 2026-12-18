# УВМ — Вариант №21 (Этапы 1–5)

## 1. Общее описание

Проект реализует ассемблер и интерпретатор учебной виртуальной машины (УВМ) на Python с единой моделью памяти (2048 ячеек, память команд и данных совмещены) и упаковкой инструкций в порядке `little-endian`[cite: 6, 7].

Структура каталогов в `3/`:
- `src/assembler.py` — CLI-ассемблер (разбор JSON, перевод в IR, упаковка в бинарный формат)[cite: 6, 7].
- `src/interpreter.py` — CLI-интерпретатор (декодирование, модель памяти, выполнение команд, выгрузка дампа)[cite: 6, 7].
- `tests/test_program.json` — тестовая программа со всеми командами из спецификации[cite: 6, 7].
- `tests/copy_array.json` — копирование массива из 3 элементов[cite: 6, 7].
- `tests/test_gt.json` — проверка операции `>`[cite: 6, 7].
- `tests/vec_gt_1.json` — пример 1 поэлементного сравнения `>` векторов длины 5[cite: 6, 7].
- `tests/vec_gt_2.json` — пример 2 поэлементного сравнения `>` векторов длины 5[cite: 6, 7].
- `tests/vec_gt_3.json` — пример 3 поэлементного сравнения `>` векторов длины 5[cite: 6, 7].
- `run.bat` — пакетный запуск сборки и интерпретации без флага `--test`[cite: 6, 7].

Язык ассемблера (JSON-массив объектов-инструкций):
- `load_const` (`A = 53`, 5 байт): `{"op": "load_const", "value": <B>, "addr": <C>}` — `B` (биты 6–24, константа), `C` (биты 25–35, адрес)[cite: 7].
- `read_mem` (`A = 6`, 4 байта): `{"op": "read_mem", "b": <B>, "c": <C>}` — `B` (биты 6–16, адрес результата), `C` (биты 17–27, адрес-указатель операнда)[cite: 7].
- `write_mem` (`A = 41`, 4 байта): `{"op": "write_mem", "b": <B>, "c": <C>}` — `B` (биты 6–16, адрес операнда), `C` (биты 17–27, адрес-указатель результата)[cite: 7].
- `gt` (`A = 29`, 5 байт): `{"op": "gt", "b": <B>, "c": <C>, "d": <D>}` — `B` (биты 6–16), `C` (биты 17–27), `D` (биты 28–38, адрес-указатель результата: `1` при `mem[B] > mem[C]`, иначе `0`)[cite: 6, 7].

## 2. Описание всех функций и настроек

### Настройки и константы
- `OPCODES` (`src/assembler.py`) — соответствие имён операций кодам `A` (`53`, `6`, `41`, `29`)[cite: 6, 7].
- `INSTRUCTION_SPECS` (`src/assembler.py`, `src/interpreter.py`) — размер команды в байтах и смещения/ширина битовых полей `A`, `B`, `C`, `D`[cite: 6, 7].
- `MEMORY_SIZE` (`src/interpreter.py`) — размер объединённой памяти УВМ (`2048`)[cite: 6].

### Функции `src/assembler.py`
- `parse_args(argv=None)` — разбирает аргументы CLI (`source_path`, `output_path`, `--test`)[cite: 6, 7].
- `translate_instruction(raw_instr, line_number)` — проверяет поля JSON-инструкции и переводит её в IR[cite: 6, 7].
- `assemble_to_ir(program_data)` — преобразует список инструкций в IR[cite: 6, 7].
- `encode_instruction(instr, line_number)` — проверяет диапазоны битовых полей и упаковывает инструкцию в `bytes` (`little-endian`)[cite: 6, 7].
- `encode_program(ir)` — кодирует весь список IR[cite: 6, 7].
- `format_bytes_hex(data)` — форматирует байты в вид `0xXX, ...` для режима `--test`[cite: 6, 7].
- `main(argv=None)` — читает JSON, собирает программу, пишет `.bin`, выводит размер и при необходимости байты[cite: 6, 7].

### Функции `src/interpreter.py`
- `parse_range(range_str)` — разбирает и проверяет диапазон `start:end` для дампа памяти[cite: 6, 7].
- `parse_args(argv=None)` — разбирает аргументы CLI (`program_path`, `dump_path`, `memory_range`)[cite: 6, 7].
- `decode_instruction(data, offset)` — декодирует команду из байтов в поля `A..D`[cite: 6, 7].
- `check_addr(addr, memory_size)` — проверяет границы памяти[cite: 6].
- `execute_instruction(instr, memory)` — исполняет `load_const`, `read_mem`, `write_mem` и `gt`[cite: 6, 7].
- `run_program(binary_data, memory)` — загружает бинарный код в память и выполняет цикл по `pc`[cite: 6, 7].
- `build_memory_dump(memory, start, end)` — формирует словарь дампа для заданного диапазона[cite: 6, 7].
- `main(argv=None)` — читает `.bin`, запускает интерпретатор и сохраняет JSON-дамп[cite: 6, 7].

## 3. Описание команд для сборки проекта и запуска тестов

Все команды выполняются из каталога `3/`:

- Пакетный запуск одной программы без `--test` (по умолчанию `vec_gt_1`):

```bat
run.bat
run.bat vec_gt_2
```

- Сборка в режиме тестирования (вывод размера и байтов):

```bat
python src/assembler.py tests/test_program.json test_program.bin --test
```

- Запуск интерпретатора и сохранение дампа памяти:

```bat
python src/interpreter.py test_program.bin dump_program.json 0:64
```

## 4. Примеры использования

- Копирование массива (`tests/copy_array.json` -> `200..202` в `210..212`, ожидается `10, 20, 30`):

```bat
python src/assembler.py tests/copy_array.json copy_array.bin
python src/interpreter.py copy_array.bin dump_copy_array.json 200:215
```

- Проверка операции `>` (`tests/test_gt.json` -> `310..312`, ожидается `1, 0, 0`):

```bat
python src/assembler.py tests/test_gt.json test_gt.bin
python src/interpreter.py test_gt.bin dump_gt.json 310:313
```

- Поэлементное сравнение векторов длины 5 (`400..404` и `410..414`, результат в `400..404` через указатель `420`):
  - `vec_gt_1.json` -> `1, 0, 0, 0, 1`
  - `vec_gt_2.json` -> `1, 1, 1, 1, 1`
  - `vec_gt_3.json` -> `0, 0, 0, 0, 0`

```bat
python src/assembler.py tests/vec_gt_1.json vec_gt_1.bin
python src/interpreter.py vec_gt_1.bin dump_vec_1.json 400:405
```