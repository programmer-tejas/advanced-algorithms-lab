def partition(arr, low, high):
    pivot = arr[high]                # last element is the pivot
    i = low - 1
    for j in range(low, high):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]   # pivot to final place
    return i + 1


def quick_sort(arr, low, high):
    if low < high:
        p = partition(arr, low, high)
        quick_sort(arr, low, p - 1)
        quick_sort(arr, p + 1, high)
    return arr


data = [45, 12, 89, 23, 56, 10]
print("Original array:", data)
print("Sorted array:  ", quick_sort(data, 0, len(data) - 1))
