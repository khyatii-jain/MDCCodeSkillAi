"""Default problem bank seeded into SQLite on first run (16 problems: Beginner, Intermediate, Advanced)."""

DEFAULT_PROBLEMS = [
    # --- BEGINNER (5) ---
    {
        "id": "sum_two",
        "title": "Sum of Two Numbers",
        "difficulty": "Beginner",
        "topic": "Basics",
        "description": "Read two space-separated integers from standard input and print their sum.",
        "input_hint": "Example input: 4 7",
        "starter": "a, b = map(int, input().split())\nprint(a + b)",
        "solution": (
            "def solve():\n"
            "    \"\"\"Read two space-separated integers and print their sum.\"\"\"\n"
            "    first_num, second_num = map(int, input().split())\n"
            "    print(first_num + second_num)\n\n"
            "if __name__ == '__main__':\n"
            "    solve()"
        ),
        "solution_explanation": "Parses two integers with map(int, input().split()) and adds them in O(1) time and O(1) space.",
        "tests": [
            {"input": "4 7\n", "expected": "11"},
            {"input": "-2 8\n", "expected": "6"},
            {"input": "0 0\n", "expected": "0"},
        ],
    },
    {
        "id": "even_odd",
        "title": "Even or Odd",
        "difficulty": "Beginner",
        "topic": "Conditionals",
        "description": "Read an integer and print Even if divisible by 2, otherwise print Odd.",
        "input_hint": "Example input: 9",
        "starter": "n = int(input())\nprint('Even' if n % 2 == 0 else 'Odd')",
        "solution": (
            "def classify_parity(number: int) -> str:\n"
            "    \"\"\"Return 'Even' if number is divisible by 2, else 'Odd'.\"\"\"\n"
            "    return 'Even' if number % 2 == 0 else 'Odd'\n\n"
            "if __name__ == '__main__':\n"
            "    print(classify_parity(int(input())))"
        ),
        "solution_explanation": "Uses the modulo operator (number % 2 == 0) in O(1) time and space.",
        "tests": [
            {"input": "4\n", "expected": "Even"},
            {"input": "9\n", "expected": "Odd"},
            {"input": "0\n", "expected": "Even"},
        ],
    },
    {
        "id": "factorial",
        "title": "Factorial",
        "difficulty": "Beginner",
        "topic": "Loops",
        "description": "Read a non-negative integer n and print n! (factorial).",
        "input_hint": "Example input: 5",
        "starter": "n = int(input())\nresult = 1\nfor i in range(2, n + 1):\n    result *= i\nprint(result)",
        "solution": (
            "def factorial(n: int) -> int:\n"
            "    \"\"\"Compute n! iteratively in O(n) time and O(1) auxiliary space.\"\"\"\n"
            "    result = 1\n"
            "    for factor in range(2, n + 1):\n"
            "        result *= factor\n"
            "    return result\n\n"
            "if __name__ == '__main__':\n"
            "    print(factorial(int(input())))"
        ),
        "solution_explanation": "Multiplies integers from 2 to n iteratively in O(n) time and O(1) space, naturally returning 1 for n=0 or n=1.",
        "tests": [
            {"input": "5\n", "expected": "120"},
            {"input": "0\n", "expected": "1"},
            {"input": "1\n", "expected": "1"},
        ],
    },
    {
        "id": "fibonacci",
        "title": "N-th Fibonacci Number",
        "difficulty": "Beginner",
        "topic": "Loops and Efficiency",
        "description": "Read n and print the n-th Fibonacci number, where F(0)=0 and F(1)=1.",
        "input_hint": "Example input: 10",
        "starter": "n = int(input())\na, b = 0, 1\nfor _ in range(n):\n    a, b = b, a + b\nprint(a)",
        "solution": (
            "def fibonacci(n: int) -> int:\n"
            "    \"\"\"Return the n-th Fibonacci number iteratively in O(n) time and O(1) space.\"\"\"\n"
            "    prev_val, curr_val = 0, 1\n"
            "    for _ in range(n):\n"
            "        prev_val, curr_val = curr_val, prev_val + curr_val\n"
            "    return prev_val\n\n"
            "if __name__ == '__main__':\n"
            "    print(fibonacci(int(input())))"
        ),
        "solution_explanation": "Uses two rolling variables in O(n) time and O(1) space, avoiding exponential O(2^n) recursion.",
        "tests": [
            {"input": "0\n", "expected": "0"},
            {"input": "10\n", "expected": "55"},
            {"input": "20\n", "expected": "6765"},
        ],
    },
    {
        "id": "prime",
        "title": "Prime Number Check",
        "difficulty": "Beginner",
        "topic": "Loops and Conditionals",
        "description": "Read an integer and print Prime or Not Prime.",
        "input_hint": "Example input: 13",
        "starter": "n = int(input())\nif n < 2:\n    print('Not Prime')\nelse:\n    is_prime = True\n    for i in range(2, int(n ** 0.5) + 1):\n        if n % i == 0:\n            is_prime = False\n            break\n    print('Prime' if is_prime else 'Not Prime')",
        "solution": (
            "def is_prime_number(n: int) -> bool:\n"
            "    \"\"\"Check whether n is prime using trial division up to sqrt(n).\"\"\"\n"
            "    if n < 2:\n"
            "        return False\n"
            "    for divisor in range(2, int(n ** 0.5) + 1):\n"
            "        if n % divisor == 0:\n"
            "            return False\n"
            "    return True\n\n"
            "if __name__ == '__main__':\n"
            "    print('Prime' if is_prime_number(int(input())) else 'Not Prime')"
        ),
        "solution_explanation": "Tests divisors only up to int(sqrt(n)) in O(sqrt(n)) time and O(1) space.",
        "tests": [
            {"input": "2\n", "expected": "Prime"},
            {"input": "13\n", "expected": "Prime"},
            {"input": "21\n", "expected": "Not Prime"},
            {"input": "1\n", "expected": "Not Prime"},
        ],
    },

    # --- INTERMEDIATE (7) ---
    {
        "id": "palindrome_check",
        "title": "Palindrome String (Alphanumeric)",
        "difficulty": "Intermediate",
        "topic": "Strings & Two Pointers",
        "description": "Read a string and print Palindrome if its alphanumeric characters read the same forward and backward (case-insensitive), otherwise print Not Palindrome.",
        "input_hint": "Example input: RaceCar",
        "starter": "text = input().strip()\n# Filter alphanumeric characters and check palindrome\n",
        "solution": (
            "def is_palindrome(raw_text: str) -> bool:\n"
            "    \"\"\"Check if alphanumeric characters form a case-insensitive palindrome.\"\"\"\n"
            "    cleaned = [ch.lower() for ch in raw_text if ch.isalnum()]\n"
            "    left, right = 0, len(cleaned) - 1\n"
            "    while left < right:\n"
            "        if cleaned[left] != cleaned[right]:\n"
            "            return False\n"
            "        left += 1\n"
            "        right -= 1\n"
            "    return True\n\n"
            "if __name__ == '__main__':\n"
            "    print('Palindrome' if is_palindrome(input()) else 'Not Palindrome')"
        ),
        "solution_explanation": "Normalizes alphanumeric characters and uses two pointers from both ends in O(n) time.",
        "tests": [
            {"input": "RaceCar\n", "expected": "Palindrome"},
            {"input": "A man, a plan, a canal: Panama\n", "expected": "Palindrome"},
            {"input": "Python3\n", "expected": "Not Palindrome"},
        ],
    },
    {
        "id": "second_largest",
        "title": "Second Largest Unique Element",
        "difficulty": "Intermediate",
        "topic": "Arrays & Single Pass",
        "description": "Read space-separated integers and print the second largest distinct integer. If fewer than 2 distinct integers exist, print None.",
        "input_hint": "Example input: 10 20 4 20 8",
        "starter": "nums = list(map(int, input().split()))\n# Find second largest distinct number\n",
        "solution": (
            "def second_largest(numbers: list[int]):\n"
            "    \"\"\"Return the second largest distinct integer in a single O(n) pass.\"\"\"\n"
            "    first = second = None\n"
            "    for value in numbers:\n"
            "        if value == first or value == second:\n"
            "            continue\n"
            "        if first is None or value > first:\n"
            "            second, first = first, value\n"
            "        elif second is None or value > second:\n"
            "            second = value\n"
            "    return second\n\n"
            "if __name__ == '__main__':\n"
            "    items = list(map(int, input().split()))\n"
            "    ans = second_largest(items)\n"
            "    print(ans if ans is not None else 'None')"
        ),
        "solution_explanation": "Tracks top two distinct values in a single O(n) pass with O(1) extra memory, avoiding O(n log n) sorting.",
        "tests": [
            {"input": "10 20 4 20 8\n", "expected": "10"},
            {"input": "5 5 5\n", "expected": "None"},
            {"input": "-10 -3 -20 -1\n", "expected": "-3"},
        ],
    },
    {
        "id": "two_sum_indices",
        "title": "Two Sum Pair Indices",
        "difficulty": "Intermediate",
        "topic": "Hashing & Dictionaries",
        "description": "Line 1: space-separated integers. Line 2: target integer. Print 0-based indices i j (i < j) of two numbers adding to target, or -1 if none.",
        "input_hint": "Example input:\n2 7 11 15\n9",
        "starter": "nums = list(map(int, input().split()))\ntarget = int(input())\n# Use a dictionary for O(n) lookup\n",
        "solution": (
            "def find_two_sum(numbers: list[int], target: int) -> str:\n"
            "    \"\"\"Return 'i j' indices summing to target in O(n) time using a hash map.\"\"\"\n"
            "    seen = {}\n"
            "    for idx, val in enumerate(numbers):\n"
            "        complement = target - val\n"
            "        if complement in seen:\n"
            "            return f'{seen[complement]} {idx}'\n"
            "        seen[val] = idx\n"
            "    return '-1'\n\n"
            "if __name__ == '__main__':\n"
            "    arr = list(map(int, input().split()))\n"
            "    tgt = int(input())\n"
            "    print(find_two_sum(arr, tgt))"
        ),
        "solution_explanation": "Stores previously seen numbers in a hash map so each complement lookup takes O(1) average time, yielding O(n) overall instead of O(n^2) nested loops.",
        "tests": [
            {"input": "2 7 11 15\n9\n", "expected": "0 1"},
            {"input": "3 2 4\n6\n", "expected": "1 2"},
            {"input": "1 2 3\n10\n", "expected": "-1"},
        ],
    },
    {
        "id": "anagram_check",
        "title": "Valid Anagram",
        "difficulty": "Intermediate",
        "topic": "Strings & Frequency Maps",
        "description": "Read two lowercase words on separate lines and print Anagram if they contain the exact same characters with identical frequencies, else Not Anagram.",
        "input_hint": "Example input:\nlisten\nsilent",
        "starter": "s1 = input().strip()\ns2 = input().strip()\n# Compare character frequencies\n",
        "solution": (
            "def are_anagrams(first: str, second: str) -> bool:\n"
            "    \"\"\"Check if two strings are anagrams in O(n) time using character counts.\"\"\"\n"
            "    if len(first) != len(second):\n"
            "        return False\n"
            "    counts = {}\n"
            "    for ch in first:\n"
            "        counts[ch] = counts.get(ch, 0) + 1\n"
            "    for ch in second:\n"
            "        if counts.get(ch, 0) == 0:\n"
            "            return False\n"
            "        counts[ch] -= 1\n"
            "    return True\n\n"
            "if __name__ == '__main__':\n"
            "    w1, w2 = input().strip(), input().strip()\n"
            "    print('Anagram' if are_anagrams(w1, w2) else 'Not Anagram')"
        ),
        "solution_explanation": "Uses a frequency dictionary in O(n) time and O(1) alphabet space, faster than sorting both strings in O(n log n).",
        "tests": [
            {"input": "listen\nsilent\n", "expected": "Anagram"},
            {"input": "rat\ncar\n", "expected": "Not Anagram"},
            {"input": "aabb\nabab\n", "expected": "Anagram"},
        ],
    },
    {
        "id": "binary_search",
        "title": "Binary Search in Sorted Array",
        "difficulty": "Intermediate",
        "topic": "Searching & Divide-and-Conquer",
        "description": "Line 1: sorted space-separated integers. Line 2: target integer. Print the 0-based index of target, or -1 if absent.",
        "input_hint": "Example input:\n1 3 5 7 9 11\n7",
        "starter": "arr = list(map(int, input().split()))\ntarget = int(input())\n# Implement O(log n) binary search\n",
        "solution": (
            "def binary_search(sorted_nums: list[int], target: int) -> int:\n"
            "    \"\"\"Find target index in a sorted list in O(log n) time and O(1) space.\"\"\"\n"
            "    low, high = 0, len(sorted_nums) - 1\n"
            "    while low <= high:\n"
            "        mid = (low + high) // 2\n"
            "        if sorted_nums[mid] == target:\n"
            "            return mid\n"
            "        if sorted_nums[mid] < target:\n"
            "            low = mid + 1\n"
            "        else:\n"
            "            high = mid - 1\n"
            "    return -1\n\n"
            "if __name__ == '__main__':\n"
            "    nums = list(map(int, input().split()))\n"
            "    key = int(input())\n"
            "    print(binary_search(nums, key))"
        ),
        "solution_explanation": "Halves the search interval at each step for O(log n) time complexity and O(1) auxiliary space.",
        "tests": [
            {"input": "1 3 5 7 9 11\n7\n", "expected": "3"},
            {"input": "2 4 6 8\n5\n", "expected": "-1"},
            {"input": "10\n10\n", "expected": "0"},
        ],
    },
    {
        "id": "balanced_brackets",
        "title": "Balanced Parentheses Validator",
        "difficulty": "Intermediate",
        "topic": "Stacks",
        "description": "Read a string containing (), {}, and [] and print Valid if brackets are properly balanced and nested, otherwise Invalid.",
        "input_hint": "Example input: ({[]})",
        "starter": "expr = input().strip()\n# Use a list as a LIFO stack\n",
        "solution": (
            "def is_balanced(expression: str) -> bool:\n"
            "    \"\"\"Validate matching brackets in O(n) time using a stack.\"\"\"\n"
            "    pairs = {')': '(', ']': '[', '}': '{'}\n"
            "    stack = []\n"
            "    for ch in expression:\n"
            "        if ch in '([{':\n"
            "            stack.append(ch)\n"
            "        elif ch in pairs:\n"
            "            if not stack or stack.pop() != pairs[ch]:\n"
            "                return False\n"
            "    return len(stack) == 0\n\n"
            "if __name__ == '__main__':\n"
            "    print('Valid' if is_balanced(input().strip()) else 'Invalid')"
        ),
        "solution_explanation": "Pushes opening brackets onto a stack and verifies each closing bracket matches the top element in O(n) time.",
        "tests": [
            {"input": "({[]})\n", "expected": "Valid"},
            {"input": "([)]\n", "expected": "Invalid"},
            {"input": "(((\n", "expected": "Invalid"},
        ],
    },
    {
        "id": "rotate_array",
        "title": "Rotate List Right by K Steps",
        "difficulty": "Intermediate",
        "topic": "Arrays & Modulo Indexing",
        "description": "Line 1: space-separated integers. Line 2: non-negative integer k. Print the list rotated right by k positions, space-separated.",
        "input_hint": "Example input:\n1 2 3 4 5\n2",
        "starter": "nums = list(map(int, input().split()))\nk = int(input())\n# Handle k >= len(nums)\n",
        "solution": (
            "def rotate_right(items: list[int], steps: int) -> list[int]:\n"
            "    \"\"\"Rotate list right by steps positions in O(n) time.\"\"\"\n"
            "    if not items:\n"
            "        return items\n"
            "    shift = steps % len(items)\n"
            "    return items[-shift:] + items[:-shift] if shift else items[:]\n\n"
            "if __name__ == '__main__':\n"
            "    values = list(map(int, input().split()))\n"
            "    k_val = int(input())\n"
            "    print(' '.join(map(str, rotate_right(values, k_val))))"
        ),
        "solution_explanation": "Reduces k modulo list length and slices the tail and head segments in O(n) time.",
        "tests": [
            {"input": "1 2 3 4 5\n2\n", "expected": "4 5 1 2 3"},
            {"input": "10 20 30\n4\n", "expected": "30 10 20"},
            {"input": "7 8\n0\n", "expected": "7 8"},
        ],
    },

    # --- ADVANCED (4) ---
    {
        "id": "max_subarray_sum",
        "title": "Maximum Subarray Sum (Kadane's Algorithm)",
        "difficulty": "Advanced",
        "topic": "Dynamic Programming",
        "description": "Read space-separated integers and print the maximum possible sum of a contiguous non-empty subarray.",
        "input_hint": "Example input: -2 1 -3 4 -1 2 1 -5 4",
        "starter": "nums = list(map(int, input().split()))\n# Hint: Kadane's O(n) algorithm\n",
        "solution": (
            "def max_subarray(numbers: list[int]) -> int:\n"
            "    \"\"\"Compute maximum contiguous subarray sum in O(n) time and O(1) space.\"\"\"\n"
            "    best_sum = current_sum = numbers[0]\n"
            "    for value in numbers[1:]:\n"
            "        current_sum = max(value, current_sum + value)\n"
            "        best_sum = max(best_sum, current_sum)\n"
            "    return best_sum\n\n"
            "if __name__ == '__main__':\n"
            "    arr = list(map(int, input().split()))\n"
            "    print(max_subarray(arr))"
        ),
        "solution_explanation": "Kadane's algorithm maintains the best subarray ending at the current index in O(n) time and O(1) space, avoiding O(n^2) nested loops.",
        "tests": [
            {"input": "-2 1 -3 4 -1 2 1 -5 4\n", "expected": "6"},
            {"input": "5 4 -1 7 8\n", "expected": "23"},
            {"input": "-8 -3 -6 -2\n", "expected": "-2"},
        ],
    },
    {
        "id": "longest_unique_substring",
        "title": "Longest Substring Without Repeating Characters",
        "difficulty": "Advanced",
        "topic": "Sliding Window",
        "description": "Read a string and print the length of the longest contiguous substring with all unique characters.",
        "input_hint": "Example input: abcabcbb",
        "starter": "s = input().strip()\n# Use a sliding window with a dictionary of last-seen indices\n",
        "solution": (
            "def longest_unique_len(text: str) -> int:\n"
            "    \"\"\"Return max length of a substring with unique characters in O(n) time.\"\"\"\n"
            "    last_seen = {}\n"
            "    left = 0\n"
            "    best = 0\n"
            "    for right, ch in enumerate(text):\n"
            "        if ch in last_seen and last_seen[ch] >= left:\n"
            "            left = last_seen[ch] + 1\n"
            "        last_seen[ch] = right\n"
            "        best = max(best, right - left + 1)\n"
            "    return best\n\n"
            "if __name__ == '__main__':\n"
            "    print(longest_unique_len(input().strip()))"
        ),
        "solution_explanation": "Advances a sliding window across the string in a single O(n) pass using a hash map of last-seen character positions.",
        "tests": [
            {"input": "abcabcbb\n", "expected": "3"},
            {"input": "bbbbb\n", "expected": "1"},
            {"input": "pwwkew\n", "expected": "3"},
        ],
    },
    {
        "id": "coin_change_min",
        "title": "Minimum Coins for Amount",
        "difficulty": "Advanced",
        "topic": "Dynamic Programming",
        "description": "Line 1: space-separated coin denominations. Line 2: target amount. Print the minimum number of coins needed to make amount, or -1 if impossible.",
        "input_hint": "Example input:\n1 2 5\n11",
        "starter": "coins = list(map(int, input().split()))\namount = int(input())\n# Bottom-up dynamic programming\n",
        "solution": (
            "def min_coins(coins: list[int], amount: int) -> int:\n"
            "    \"\"\"Return fewest coins to sum to amount using bottom-up DP.\"\"\"\n"
            "    dp = [amount + 1] * (amount + 1)\n"
            "    dp[0] = 0\n"
            "    for total in range(1, amount + 1):\n"
            "        for coin in coins:\n"
            "            if coin <= total:\n"
            "                dp[total] = min(dp[total], dp[total - coin] + 1)\n"
            "    return dp[amount] if dp[amount] <= amount else -1\n\n"
            "if __name__ == '__main__':\n"
            "    denoms = list(map(int, input().split()))\n"
            "    target = int(input())\n"
            "    print(min_coins(denoms, target))"
        ),
        "solution_explanation": "Builds optimal subproblem counts from 0 up to amount in O(amount * len(coins)) time and O(amount) space.",
        "tests": [
            {"input": "1 2 5\n11\n", "expected": "3"},
            {"input": "2\n3\n", "expected": "-1"},
            {"input": "1 5 10\n0\n", "expected": "0"},
        ],
    },
    {
        "id": "merge_intervals",
        "title": "Count Merged Overlapping Intervals",
        "difficulty": "Advanced",
        "topic": "Sorting & Intervals",
        "description": "Line 1: integer n. Next n lines: two space-separated integers start end. Merge all overlapping intervals and print the count of resulting disjoint intervals.",
        "input_hint": "Example input:\n4\n1 3\n2 6\n8 10\n15 18",
        "starter": "n = int(input())\nintervals = [tuple(map(int, input().split())) for _ in range(n)]\n# Sort intervals by start time and merge\n",
        "solution": (
            "def count_merged_intervals(intervals: list[tuple[int, int]]) -> int:\n"
            "    \"\"\"Merge overlapping intervals in O(n log n) time and return count.\"\"\"\n"
            "    if not intervals:\n"
            "        return 0\n"
            "    ordered = sorted(intervals, key=lambda pair: pair[0])\n"
            "    merged = [list(ordered[0])]\n"
            "    for start, end in ordered[1:]:\n"
            "        if start <= merged[-1][1]:\n"
            "            merged[-1][1] = max(merged[-1][1], end)\n"
            "        else:\n"
            "            merged.append([start, end])\n"
            "    return len(merged)\n\n"
            "if __name__ == '__main__':\n"
            "    count = int(input())\n"
            "    pairs = [tuple(map(int, input().split())) for _ in range(count)]\n"
            "    print(count_merged_intervals(pairs))"
        ),
        "solution_explanation": "Sorts intervals by start point in O(n log n) time and merges adjacent intervals whenever start <= previous_end.",
        "tests": [
            {"input": "4\n1 3\n2 6\n8 10\n15 18\n", "expected": "3"},
            {"input": "2\n1 4\n4 5\n", "expected": "1"},
            {"input": "3\n5 6\n1 2\n3 4\n", "expected": "3"},
        ],
    },
]
