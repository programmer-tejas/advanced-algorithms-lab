def knapsack(weights, values, capacity):
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = weights[i - 1], values[i - 1]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]                             # skip item i
            if w <= c:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - w] + v)  # take item i
    return dp[n][capacity]


weights = [10, 20, 30]
values = [60, 100, 120]
capacity = 50
print("Item weights:", weights)
print("Item profits:", values)
print("Knapsack capacity:", capacity)
print("Maximum profit:", knapsack(weights, values, capacity))
