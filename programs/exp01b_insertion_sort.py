def insertion_sort(arr):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:   # shift bigger elements right
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key                 # insert key in its place
    return arr


data = [45, 12, 89, 23, 56, 10]
print("Original array:", data)
print("Sorted array:  ", insertion_sort(data))
