import sys
import random

NUM_BRANCHES = 25000

def main():
    with open('microbenchmarks/large_footprint.c', 'w') as f:
        f.write('#include <stdio.h>\n')
        f.write('#include <stdlib.h>\n')
        f.write('#include <stdint.h>\n\n')
        
        f.write('uint64_t sum = 0;\n\n')
        
        f.write('void do_work(int *data) {\n')
        f.write('    int i = 0;\n')
        
        for i in range(NUM_BRANCHES):
            threshold = random.randint(0, 100)
            f.write(f'    if (data[{i}] > {threshold}) sum += data[{i}]; else sum -= data[{i}];\n')
            
        f.write('}\n\n')
        
        f.write('int main(int argc, char *argv[]) {\n')
        f.write('    int i, j;\n')
        f.write(f'    int *data = (int *)malloc({NUM_BRANCHES} * sizeof(int));\n')
        f.write(f'    for (i = 0; i < {NUM_BRANCHES}; i++) data[i] = rand() % 100;\n')
        f.write('    for (j = 0; j < 50; j++) {\n')
        f.write('        do_work(data);\n')
        f.write('    }\n')
        f.write('    printf("Sum: %lu\\n", sum);\n')
        f.write('    free(data);\n')
        f.write('    return 0;\n')
        f.write('}\n')

if __name__ == '__main__':
    main()
