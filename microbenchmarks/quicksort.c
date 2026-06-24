#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define N 10000

void swap(int* a, int* b) {
    int t = *a;
    *a = *b;
    *b = t;
}

int partition(int arr[], int low, int high) {
    int pivot = arr[high];
    int i = (low - 1);
    for (int j = low; j <= high - 1; j++) {
        // Data-dependent branch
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
    // Use a fixed seed for deterministic behavior in simulation
    srand(42); 
    
    // Initialize array with pseudo-random values
    for (int i = 0; i < N; i++) {
        arr[i] = rand() % N;
    }
    
    // Perform sorting 10 times to stress the branch predictor
    for (int i = 0; i < 10; i++) {
        quicksort(arr, 0, N - 1);
        
        // Slightly shuffle to sort again
        for (int j = 0; j < N; j+=2) {
            swap(&arr[j], &arr[(j + 3) % N]);
        }
    }

    printf("Quicksort complete. First element: %d, Last element: %d\n", arr[0], arr[N-1]);
    return 0;
}
