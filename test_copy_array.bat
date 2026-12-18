python src/assembler.py tests/copy_array.json copy_array.bin --test
python src/interpreter.py copy_array.bin dump.json 200:215
pause