import os

start_code = """
#include <gem5/m5ops.h>
__attribute__((aligned(4))) void _start() {
    main(0, 0);
    m5_exit(0);
}
"""

quicksort = """
#include <gem5/m5ops.h>
#define SIZE 20000

unsigned int lfsr = 0xACE1u;
unsigned int my_rand() {
    unsigned int bit = ((lfsr >> 0) ^ (lfsr >> 2) ^ (lfsr >> 3) ^ (lfsr >> 5)) & 1;
    lfsr = (lfsr >> 1) | (bit << 15);
    return lfsr;
}

int arr[SIZE];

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

void qs(int arr[], int low, int high) {
    if (low < high) {
        int pi = partition(arr, low, high);
        qs(arr, low, pi - 1);
        qs(arr, pi + 1, high);
    }
}

int main(int argc, char** argv) {
    for (int i = 0; i < SIZE; i++) arr[i] = my_rand() % 10000;
    qs(arr, 0, SIZE - 1);
    return 0;
}
""" + start_code

control_flow = """
#include <gem5/m5ops.h>
#define ITERS 100000

unsigned int lfsr = 0xACE1u;
unsigned int my_rand() {
    unsigned int bit = ((lfsr >> 0) ^ (lfsr >> 2) ^ (lfsr >> 3) ^ (lfsr >> 5)) & 1;
    lfsr = (lfsr >> 1) | (bit << 15);
    return lfsr;
}

int main(int argc, char** argv) {
    volatile int a = 0, b = 0, c = 0, d = 0;
    for (int i = 0; i < ITERS; i++) {
        unsigned int r = my_rand() % 100;
        if (r < 25) a++;
        else if (r < 50) b++;
        else if (r < 75) c++;
        else d++;
    }
    return 0;
}
""" + start_code

prime_sieve = """
#include <gem5/m5ops.h>
#define MAX 50000

int is_prime[MAX];

int main(int argc, char** argv) {
    for (int i = 0; i < MAX; i++) is_prime[i] = 1;
    is_prime[0] = is_prime[1] = 0;
    for (int p = 2; p * p < MAX; p++) {
        if (is_prime[p]) {
            for (int i = p * p; i < MAX; i += p)
                is_prime[i] = 0;
        }
    }
    return 0;
}
""" + start_code

matrix_multiply = """
#include <gem5/m5ops.h>
#define N 100

int A[N][N];
int B[N][N];
int C[N][N];

int main(int argc, char** argv) {
    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++) {
            A[i][j] = i + j;
            B[i][j] = i - j;
            C[i][j] = 0;
        }

    for (int i = 0; i < N; i++)
        for (int j = 0; j < N; j++)
            for (int k = 0; k < N; k++)
                C[i][j] += A[i][k] * B[k][j];

    return 0;
}
""" + start_code

binary_search = """
#include <gem5/m5ops.h>
#define SIZE 100000
#define QUERIES 50000

int arr[SIZE];

unsigned int lfsr = 0xACE1u;
unsigned int my_rand() {
    unsigned int bit = ((lfsr >> 0) ^ (lfsr >> 2) ^ (lfsr >> 3) ^ (lfsr >> 5)) & 1;
    lfsr = (lfsr >> 1) | (bit << 15);
    return lfsr;
}

int main(int argc, char** argv) {
    for (int i = 0; i < SIZE; i++) arr[i] = i * 2;
    volatile int hits = 0;
    
    for (int q = 0; q < QUERIES; q++) {
        int target = my_rand() % (SIZE * 2);
        int low = 0;
        int high = SIZE - 1;
        int found = 0;
        while (low <= high) {
            int mid = low + (high - low) / 2;
            if (arr[mid] == target) {
                found = 1;
                break;
            }
            if (arr[mid] < target) low = mid + 1;
            else high = mid - 1;
        }
        if (found) hits++;
    }
    return 0;
}
""" + start_code

with open("tests/microbenchmarks/quicksort.c", "w") as f: f.write(quicksort)
with open("tests/microbenchmarks/control_flow.c", "w") as f: f.write(control_flow)
with open("tests/microbenchmarks/prime_sieve.c", "w") as f: f.write(prime_sieve)
with open("tests/microbenchmarks/matrix_multiply.c", "w") as f: f.write(matrix_multiply)
with open("tests/microbenchmarks/binary_search.c", "w") as f: f.write(binary_search)

