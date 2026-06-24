#define N 10000

// Bare-metal exit syscall for RISC-V
void _exit(int status) {
    register long a0 asm("a0") = status;
    register long a7 asm("a7") = 93; // SYS_exit
    asm volatile ("ecall" : : "r"(a0), "r"(a7));
    while(1);
}

// Simple xorshift RNG since we can't use rand()
unsigned int seed = 42;
unsigned int xorshift32() {
    seed ^= seed << 13;
    seed ^= seed >> 17;
    seed ^= seed << 5;
    return seed;
}

void swap(int* a, int* b) {
    int t = *a;
    *a = *b;
    *b = t;
}

int partition(int arr[], int low, int high) {
    int pivot = arr[high];
    int i = (low - 1);
    for (int j = low; j <= high - 1; j++) {
        if (arr[j] < pivot) {
            i++;
            swap(&arr[i], &arr[j]);
        }
    }
    swap(&arr[i + 1], &arr[high]);
    return (i + 1);
}

void quicksort(int arr[], int low, int high) {
    if (low < high) {
        int pi = partition(arr, low, high);
        quicksort(arr, low, pi - 1);
        quicksort(arr, pi + 1, high);
    }
}

int main() {
    int arr[N];
    
    // Initialize array with pseudo-random values
    for (int i = 0; i < N; i++) {
        arr[i] = xorshift32() % N;
    }
    
    // Perform sorting 10 times to stress the branch predictor
    for (int i = 0; i < 10; i++) {
        quicksort(arr, 0, N - 1);
        
        // Slightly shuffle to sort again
        for (int j = 0; j < N; j+=2) {
            swap(&arr[j], &arr[(j + 3) % N]);
        }
    }

    return 0;
}

// True entry point
void _start() {
    int ret = main();
    _exit(ret);
}
