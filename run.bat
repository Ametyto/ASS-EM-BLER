python src/assembler.py tests/test_gt.json test_gt.bin --test
python src/interpreter.py test_gt.bin dump_gt.json 310:313
pause