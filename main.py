from parser import *
import sys

def main(args):
    print("Enter the path to the directory you want to search for Python files:")
    path = input().strip()
    # parse_input(path)
    # print(find_decorators())

    test_find_decorators(path)


    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv))