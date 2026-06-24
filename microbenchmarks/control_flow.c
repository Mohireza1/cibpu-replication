#include <stdio.h>
#include <stdlib.h>

#define ITERATIONS 50000

int main() {
    int sum = 0;
    int state = 0;
    
    // Fixed seed for deterministic execution
    srand(12345);

    for (int i = 0; i < ITERATIONS; i++) {
        // Complex nested conditional branches dependent on random values and state
        int r = rand() % 100;
        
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

    printf("Control flow complete. Final sum: %d\n", sum);
    return 0;
}
