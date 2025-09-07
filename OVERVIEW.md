# Grug Test Suite Overview

## Introduction

The grug-tests repository is a comprehensive test suite for the Grug programming language compiler. It provides an automated testing framework that validates the compiler's behavior through a collection of test cases covering both successful compilation scenarios and expected error conditions.

## Architecture Overview

### Core Components

1. **Test Runner Scripts**
   - `tests.sh` - Original Bash test runner script
   - `tests.py` - Python conversion of the test runner (more portable and maintainable)
   - Both scripts handle compilation, linking, and test execution

2. **Test Framework (tests.c)**
   - Main C program that orchestrates test execution
   - Handles dynamic loading of compiled Grug modules
   - Manages test data structures and execution flow
   - Implements test shuffling for robustness testing
   - Supports memory leak detection and code coverage

3. **Build System**
   - Incremental compilation based on file timestamps
   - Compiles `grug.o` from the Grug compiler sources
   - Compiles `tests.o` from the test framework
   - Links both into `tests.out` executable

## Test Organization

### Directory Structure

```
grug-tests/
├── tests/
│   ├── ok/                    # Tests that should compile and run successfully
│   │   └── test_name/
│   │       ├── input-D.grug   # Grug source code for the test
│   │       ├── input.s        # Expected assembly output (optional)
│   │       └── results/       # Generated test artifacts
│   ├── err/                   # Compile-time error tests
│   │   └── test_name/
│   │       ├── input-D.grug   # Grug code that should fail compilation
│   │       ├── expected_error.txt # Expected error message
│   │       └── results/
│   ├── err_runtime/           # Runtime error tests
│   │   └── test_name/
│   │       ├── input-D.grug   # Grug code that should fail at runtime
│   │       ├── expected_error.txt
│   │       └── results/
│   └── utils/                 # Utility functions for tests
├── wip_tests/                 # Work-in-progress tests (not run by default)
├── pycparser/                 # Python C parser utilities
├── mod_api.json              # Module API definition
└── mod_api.h                 # C header for module API
```

### Test Categories

1. **OK Tests (`tests/ok/`)**
   - Valid Grug programs that should compile and execute successfully
   - Tests various language features: arithmetic, control flow, functions, etc.
   - Examples:
     - `addition_as_argument` - Tests passing addition expression as function argument
     - `and_short_circuit` - Tests logical AND short-circuit evaluation
     - `while_loop_simple` - Tests basic while loop functionality

2. **Compile Error Tests (`tests/err/`)**
   - Programs with intentional syntax or semantic errors
   - Validates that the compiler properly catches and reports errors
   - Each test includes `expected_error.txt` with the exact error message
   - Examples:
     - `assignment_isnt_expression` - Assignment used where expression expected
     - `cant_break_outside_of_loop` - Break statement outside loop context
     - `type_mismatch_in_return` - Function returns wrong type

3. **Runtime Error Tests (`tests/err_runtime/`)**
   - Programs that compile but should fail during execution
   - Tests runtime safety checks and error handling
   - Examples:
     - `division_by_zero` - Tests division by zero detection
     - `null_pointer_access` - Tests null pointer dereference handling

## Test Execution Flow

### 1. Compilation Phase
```bash
# Compile grug compiler sources
$CC $compiler_flags -c ${GRUG_PATH}/grug.c -o grug.o

# Compile test framework
$CC $compiler_flags -c tests.c -o tests.o

# Link into test executable
$CC tests.o grug.o -o tests.out -rdynamic -lm
```

### 2. Test Discovery
- Scans `tests/ok/`, `tests/err/`, and `tests/err_runtime/` directories
- Loads test metadata (source files, expected outputs/errors)
- Optionally filters tests based on command-line arguments

### 3. Test Execution
For each test:
1. **Compile Grug source** to assembly/object code
2. **Link into shared library** (.so file)
3. **Dynamically load** the library
4. **Execute test functions** with test harness
5. **Verify output** matches expectations
6. **Clean up** (unload library, free resources)

### 4. Results Reporting
- Success/failure count
- Detailed error messages for failures
- Optional memory leak reports (with Valgrind)
- Optional code coverage reports (with gcov)

## Environment Variables and Options

| Variable | Purpose | Effect |
|----------|---------|--------|
| `CC` | Compiler selection | Use specified compiler (default: clang) |
| `ASAN` | Memory safety | Enable AddressSanitizer for memory error detection |
| `VALGRIND` | Memory leaks | Run tests under Valgrind |
| `COVERAGE` | Code coverage | Generate coverage reports with gcov |
| `LOGGING` | Debug output | Enable verbose logging during execution |
| `OUTPUT_DLL_INFO` | Debug info | Output detailed info about generated shared libraries |
| `SHUFFLES` | Test robustness | Number of times to shuffle and re-run tests |
| `OLD_LD` | Compatibility | Use old linker format for older systems |
| `DEBUG_EXPECTED_NASM` | Assembly debug | Debug expected vs actual assembly output |
| `ANALYZE` | Static analysis | Run static code analyzer during compilation |

## Key Features

### Incremental Compilation
The build system only recompiles files when necessary:
- Checks file timestamps to determine what needs rebuilding
- Speeds up iterative development and testing
- Tracks dependencies between source files and build artifacts

### Test Randomization
- Tests can be shuffled and run multiple times
- Helps catch order-dependent bugs
- Seed-based reproduction of failing test orders

### Memory Safety
Multiple layers of memory checking:
- **AddressSanitizer**: Catches buffer overflows, use-after-free, etc.
- **Valgrind**: Detects memory leaks and uninitialized memory access
- **Stack alignment checks**: Ensures proper 16-byte stack alignment

### Platform Support
- Supports x86-64 and ARM64 architectures
- macOS and Linux compatible
- Architecture-specific assembly validation

## Test File Format

### Grug Source Files (`input-D.grug`)
Standard Grug source code files containing:
- Function definitions (`on_*` event handlers)
- Helper functions
- Global variables
- Module API calls

Example:
```grug
on_a() {
    x: i32 = 42
    if x > 10 {
        print("Greater than 10")
    }
}
```

### Expected Error Files (`expected_error.txt`)
Plain text files containing the exact error message the compiler should produce.

Example:
```
Expected token type OPEN_BRACE_TOKEN, but got ASSIGNMENT_TOKEN on line 4
```

### Assembly Files (`input.s`)
Optional NASM assembly files for tests that verify specific code generation.

## Integration with CI/CD

The test suite integrates with GitHub Actions for continuous integration:
- Runs on every push and pull request
- Tests multiple compiler versions
- Generates and uploads coverage reports
- Ensures cross-platform compatibility

## Usage Examples

### Basic test execution:
```bash
./tests.sh ../grug                      # Run all tests
./tests.py ../grug                      # Python version
```

### Run specific tests:
```bash
./tests.sh ../grug test_name1 test_name2
```

### With memory checking:
```bash
ASAN=1 ./tests.sh ../grug               # AddressSanitizer
VALGRIND=1 ./tests.sh ../grug           # Valgrind
```

### Generate coverage:
```bash
COVERAGE=1 ./tests.sh ../grug
gcovr --html-details coverage.html      # Generate HTML report
```

### Debug mode:
```bash
LOGGING=1 OUTPUT_DLL_INFO=1 ./tests.sh ../grug
```

## Development Workflow

1. **Adding a new test**:
   - Create a directory under appropriate category (`ok/`, `err/`, `err_runtime/`)
   - Add `input-D.grug` with test code
   - For error tests, add `expected_error.txt`
   - Run tests to generate `results/` directory

2. **Debugging a failing test**:
   - Check the `results/` directory for generated artifacts
   - Use `OUTPUT_DLL_INFO=1` for detailed output
   - Reproduce with specific seed if intermittent
   - Use debugger with `tests.out` executable

3. **Performance testing**:
   - Use `SHUFFLES=100` to stress test
   - Monitor with profiling tools
   - Check assembly output in `results/` directory

## Troubleshooting

### Common Issues

1. **Address Sanitizer errors on Ubuntu**:
   ```bash
   sudo sysctl vm.mmap_rnd_bits=28
   ```

2. **Linker compatibility issues**:
   ```bash
   OLD_LD=1 ./tests.sh ../grug
   ```

3. **Missing dependencies**:
   - Install NASM: `apt install nasm`
   - Install Valgrind: `apt install valgrind`
   - Install gcovr: `pip install gcovr`

## Future Enhancements

The test suite is designed to be extensible. Potential additions include:
- Performance benchmarking framework
- Fuzzing integration
- Cross-compilation testing
- IDE integration helpers
- Test generation from specifications