@echo off
python src/assembler.py tests/test_program.json test_program.bin
python src/interpreter.py test_program.bin dump_program.json 0:64

python src/assembler.py tests/copy_array.json copy_array.bin
python src/interpreter.py copy_array.bin dump_copy_array.json 200:215

python src/assembler.py tests/test_gt.json test_gt.bin
python src/interpreter.py test_gt.bin dump_gt.json 310:313

python src/assembler.py tests/vec_gt_1.json vec_gt_1.bin
python src/interpreter.py vec_gt_1.bin dump_vec_1.json 400:405

python src/assembler.py tests/vec_gt_2.json vec_gt_2.bin
python src/interpreter.py vec_gt_2.bin dump_vec_2.json 400:405

python src/assembler.py tests/vec_gt_3.json vec_gt_3.bin
python src/interpreter.py vec_gt_3.bin dump_vec_3.json 400:405
pause