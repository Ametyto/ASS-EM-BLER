python src/assembler.py tests/vec_gt_3.json vec_gt_3.bin --test
python src/interpreter.py vec_gt_3.bin dump_vec_3.json 400:405
pause