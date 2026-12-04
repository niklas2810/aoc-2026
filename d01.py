import itertools

in_file = "inputs/real/01.txt"


def main():
    ids = {}

    with open(in_file, mode='r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or not line.isdigit():
                print("INVALID", line)
                continue
            id = int(line)
            if id not in ids:
                ids[id] = 1
            else:
                ids[id] += 1
    
    mul = 1
    for id in itertools.islice(sorted(ids, key=ids.__getitem__, reverse=True), 3):
        print(id)
        mul *= id
    print("=",mul, "(P01)")

    mul = 1
    for id in itertools.islice(sorted(ids, key=ids.__getitem__), 3):
        print(id)
        mul *= id
    print("=",mul, "(P02)")
        



if __name__ == "__main__":
    main()