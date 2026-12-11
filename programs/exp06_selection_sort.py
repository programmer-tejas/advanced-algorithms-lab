def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        min_index = i
        for j in range(i + 1, n):          # find minimum of unsorted part
            if arr[j] < arr[min_index]:
                min_index = j
        arr[i], arr[min_index] = arr[min_index], arr[i]   # swap into place
    return arr


data = [45, 12, 89, 23, 56, 10]
print("Original array:", data)
print("Sorted array:  ", selection_sort(data))
