# Bash to Python Conversion Guide for tests.sh

## What This Script Does

The test script is a build system for testing the grug compiler. It:

1. **Compiles the grug compiler** into an object file (`grug.o`)
2. **Compiles test code** into an object file (`tests.o`)
3. **Links them together** into an executable (`tests.out`)
4. **Runs the tests** with optional memory checking

## Key Concepts Explained

### Compilation Flags

The script builds up a list of compiler flags that control how the C code is compiled:

- **Warning flags** (`-Wall`, `-Wextra`, etc.): Tell the compiler to warn about potential issues
- **Include paths** (`-I`): Tell the compiler where to find header files
- **Debug info** (`-g`): Include debugging information in the binary
- **Defines** (`-D`): Set preprocessor variables that affect compilation

### Environment Variables

The script checks for various environment variables that enable optional features:

| Variable | Purpose | What it does |
|----------|---------|--------------|
| `OUTPUT_DLL_INFO` | Debugging | Outputs extra info about dynamic libraries |
| `ASAN` | Memory safety | Enables AddressSanitizer to catch memory errors |
| `COVERAGE` | Testing | Tracks which code gets executed during tests |
| `OLD_LD` | Compatibility | Uses old linker format for compatibility |
| `LOGGING` | Debugging | Enables detailed logging during execution |
| `VALGRIND` | Memory checking | Runs tests under Valgrind to find memory leaks |
| `SHUFFLES` | Testing | Number of times to shuffle and run tests |
| `ANALYZE` | Code quality | Runs static code analysis |
| `DEBUG_EXPECTED_NASM` | Debugging | Debug assembly output |

### Incremental Compilation

The script only recompiles files when necessary by checking timestamps:

1. **grug.o needs recompiling if**:
   - Any source file in `grug/src/` is newer than `grug.o`
   - The header file `grug.h` is newer than `grug.o`
   - The build script itself changed (might have new flags)

2. **tests.o needs recompiling if**:
   - `tests.c` is newer than `tests.o`
   - The build script changed

3. **tests.out needs relinking if**:
   - Either object file is newer than `tests.out`
   - The build script changed

### Linker Flags

- `-rdynamic`: Makes symbols from the main program visible to dynamically loaded libraries (.so files)
- `-lm`: Links the math library (provides functions like `sin`, `cos`, etc.)

## How to Use the Python Version

### Basic usage:
```bash
./tests.py ../grug
```

### With environment variables:
```bash
ASAN=1 ./tests.py ../grug              # Enable AddressSanitizer
VALGRIND=1 ./tests.py ../grug          # Run under Valgrind
COVERAGE=1 ./tests.py ../grug          # Generate coverage report
LOGGING=1 ./tests.py ../grug           # Enable detailed logging
```

### With specific tests:
```bash
./tests.py ../grug test_name1 test_name2  # Run only specific tests
```

### With different compiler:
```bash
CC=gcc ./tests.py ../grug              # Use GCC instead of Clang
```

## Key Differences from Bash Version

1. **More readable**: Python's explicit syntax makes the logic clearer
2. **Better error handling**: Python version shows clearer error messages
3. **Type hints**: The Python version includes type hints for clarity
4. **Documentation**: Each function has docstrings explaining what it does
5. **Cross-platform**: Uses `pathlib` for better path handling across OS

## Troubleshooting

### "grug path does not exist"
Make sure you're providing the correct path to the grug directory

### Compilation fails
Check that you have a C compiler installed (`clang` or `gcc`)

### Tests fail
Look at the error output - it will show which test failed and why

### Valgrind not found
Install valgrind: `sudo apt install valgrind` (Ubuntu/Debian)

### Coverage report not generated
Install gcovr: `pip install gcovr`