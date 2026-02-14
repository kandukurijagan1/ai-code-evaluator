def solution(s):
    if s == "":
        return 0
    count = 1
    prev = s[0]
    for c in s[1:]:
        if c != prev:
            count += 1
            prev = c
    return count
