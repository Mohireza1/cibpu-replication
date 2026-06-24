#define ITERATIONS 50000

// Bare-metal exit syscall for RISC-V
void _exit(int status) {
    register long a0 asm("a0") = status;
    register long a7 asm("a7") = 93; // SYS_exit
    asm volatile ("ecall" : : "r"(a0), "r"(a7));
    while(1);
}

// Simple xorshift RNG since we can't use rand()
unsigned int seed = 12345;
unsigned int xorshift32() {
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed;
}

int main() {
    int sum = 0;
    int state = 0;
    
    for (int i = 0; i < ITERATIONS; i++) {
        unsigned int r = xorshift32() % 100;
        
        if (r < 20) {
            state = (state + 1) % 4;
        } else if (r < 50) {
            if (state == 0) {
                sum += 1;
            } else if (state == 1) {
                sum -= 1;
            } else {
                sum += 2;
            }
        } else if (r < 80) {
            for (int j = 0; j < 5; j++) {
                if (sum % 2 == 0) {
                    sum += j;
                } else {
                    sum -= j;
                }
            }
        } else {
            if (sum > 1000) {
                sum = 0;
            } else if (sum < -1000) {
                sum = 0;
            } else {
                sum += (r % 5);
            }
        }
    }

    return sum;
}

// True entry point
void _start() {
    int ret = main();
    _exit(ret);
}
