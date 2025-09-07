#!/usr/bin/env python3
"""
Python conversion of tests.sh - A test runner for the grug compiler.

This script compiles and runs tests for the grug programming language compiler.
It handles various compilation flags, rebuilds when necessary, and runs the test suite.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
import argparse
from typing import List

def run_command(cmd: List[str], error_msg: str = None) -> int:
    """
    Run a shell command and handle errors.
    
    Args:
        cmd: Command and arguments as a list
        error_msg: Optional error message to display on failure
    
    Returns:
        Return code of the command
    """
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False, text=True)
    
    if result.returncode != 0 and error_msg:
        print(f"{error_msg}", file=sys.stderr)
        sys.exit(1)
    
    return result.returncode

def file_is_newer(file1: Path, file2: Path) -> bool:
    """
    Check if file1 is newer than file2.
    
    Args:
        file1: Path to first file
        file2: Path to second file
    
    Returns:
        True if file1 is newer or file2 doesn't exist
    """
    if not file2.exists():
        return True
    if not file1.exists():
        return False
    return file1.stat().st_mtime > file2.stat().st_mtime

def find_newer_files(directory: Path, reference_file: Path) -> bool:
    """
    Check if any files in directory are newer than reference_file.
    
    Args:
        directory: Directory to search
        reference_file: Reference file for comparison
    
    Returns:
        True if any files in directory are newer than reference_file
    """
    if not reference_file.exists():
        return True
    
    for file in directory.rglob('*'):
        if file.is_file() and file_is_newer(file, reference_file):
            return True
    return False

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Run grug compiler tests',
        usage='%(prog)s <path-to-grug> [test-args...]'
    )
    parser.add_argument('grug_path', help='Path to grug directory')
    parser.add_argument('test_args', nargs='*', help='Additional test arguments')
    args = parser.parse_args()
    
    # Set up paths
    grug_path = Path(args.grug_path).resolve()
    if not grug_path.exists():
        print(f"Error: grug path '{grug_path}' does not exist", file=sys.stderr)
        sys.exit(1)
    
    # Get compiler from environment or default
    cc = os.environ.get('CC', 'clang')
    print(f"Compilation will use {cc}")
    
    # Build compiler flags
    compiler_flags = [
        f"-I{grug_path}",
        "-g",
        "-Wall",
        "-Wextra", 
        "-Werror",
        "-Wpedantic",
        "-Wstrict-prototypes",
        "-Wmissing-prototypes",
        "-Wshadow",
        "-Wuninitialized",
        "-Wunused-macros",
        "-Wfatal-errors"
    ]
    
    # Add optional flags based on environment variables
    
    # OUTPUT_DLL_INFO - Output additional DLL debugging information
    if 'OUTPUT_DLL_INFO' in os.environ:
        print("- OUTPUT_DLL_INFO was turned on")
        compiler_flags.append('-DOUTPUT_DLL_INFO')
    
    # ASAN - Address Sanitizer for memory error detection
    if 'ASAN' in os.environ:
        print("- ASAN was turned on")
        compiler_flags.append('-fsanitize=address,undefined')
    
    # COVERAGE - Code coverage analysis
    if 'COVERAGE' in os.environ:
        print("- COVERAGE was turned on")
        compiler_flags.append('--coverage')
        # Remove old coverage data to prevent corruption
        for gcda_file in Path('.').glob('*.gcda'):
            gcda_file.unlink()
    
    # OLD_LD - Use old linker compatibility
    if 'OLD_LD' in os.environ:
        print("- OLD_LD was turned on")
        compiler_flags.append('-DOLD_LD')
    
    # LOGGING - Enable detailed logging
    if 'LOGGING' in os.environ:
        print("- LOGGING was turned on")
        compiler_flags.append('-DLOGGING')
    
    # VALGRIND - Memory leak detection (affects execution, not compilation)
    if 'VALGRIND' in os.environ:
        print("- VALGRIND was turned on")
    
    # SHUFFLES - Number of test shuffles to perform
    if 'SHUFFLES' in os.environ:
        shuffles = os.environ['SHUFFLES']
        print(f"- SHUFFLES={shuffles} was passed")
        compiler_flags.append(f'-DSHUFFLES={shuffles}')
    
    # ANALYZE - Static code analysis
    if 'ANALYZE' in os.environ:
        print("- ANALYZE was turned on")
        if cc == 'gcc':
            compiler_flags.append('--analyzer')
        else:
            compiler_flags.append('--analyze')
    
    # DEBUG_EXPECTED_NASM - Debug NASM assembly output
    if 'DEBUG_EXPECTED_NASM' in os.environ:
        print("- DEBUG_EXPECTED_NASM was turned on")
        compiler_flags.append('-DDEBUG_EXPECTED_NASM')
    
    # macOS specific flags
    if platform.system() == 'Darwin':
        print("Detected macOS")
        compiler_flags.append('-I.')  # For #include <elf.h>
    
    # Always crash on unreachable code (for debugging)
    compiler_flags.append('-DCRASH_ON_UNREACHABLE')
    
    # Compiler-specific flags
    if cc == 'gcc':
        compiler_flags.append('-Wno-pragmas')
    elif cc == 'clang':
        compiler_flags.append('-gdwarf-4')  # Required for build.yml
    
    # File paths
    grug_src = grug_path / 'src'
    grug_h = grug_path / 'grug.h'
    grug_o = Path('grug.o')
    tests_c = Path('tests.c')
    tests_o = Path('tests.o')
    tests_out = Path('tests.out')
    tests_sh = Path('tests.sh')
    
    # Check if grug.o needs recompiling
    # Recompile if:
    # - Any source file in grug/src is newer than grug.o
    # - grug.h is newer than grug.o
    # - tests.sh is newer than grug.o (in case compilation flags changed)
    if (find_newer_files(grug_src, grug_o) or 
        file_is_newer(grug_h, grug_o) or 
        file_is_newer(tests_sh, grug_o)):
        
        print("Recompiling grug.o...")
        cmd = [cc, str(grug_path / 'src' / '15_hot_reloading.c'), '-c', '-o', 'grug.o'] + compiler_flags
        run_command(cmd, "Recompiling grug.o failed :(")
    
    # Check if tests.o needs recompiling
    # Recompile if tests.c or tests.sh is newer than tests.o
    if file_is_newer(tests_c, tests_o) or file_is_newer(tests_sh, tests_o):
        print("Recompiling tests.o...")
        cmd = [cc, 'tests.c', '-c', '-o', 'tests.o'] + compiler_flags
        run_command(cmd, "Recompiling tests.o failed :(")
    
    # Check if tests.out needs relinking
    # Relink if any object file or tests.sh is newer than tests.out
    if (file_is_newer(tests_o, tests_out) or 
        file_is_newer(grug_o, tests_out) or 
        file_is_newer(tests_sh, tests_out)):
        
        print("Linking tests.out...")
        # Linker flags:
        # -rdynamic: Allows .so files to call functions from test.c
        # -lm: Links math library
        linker_flags = ['-rdynamic', '-lm']
        cmd = [cc, 'tests.o', 'grug.o', '-o', 'tests.out'] + compiler_flags + linker_flags
        run_command(cmd, "Linking tests.out failed :(")
    
    # Run the tests
    print("Running tests.out...")
    
    # Build test command
    test_cmd = []
    if 'VALGRIND' in os.environ:
        # Run tests under valgrind for memory leak detection
        test_cmd = ['valgrind', '--quiet', './tests.out']
    else:
        test_cmd = ['./tests.out']
    
    # Add any additional test arguments passed to this script
    test_cmd.extend(args.test_args)
    
    # Run the tests
    result = run_command(test_cmd)
    
    if result != 0:
        sys.exit(1)
    
    # Generate coverage report if requested
    if 'COVERAGE' in os.environ:
        print("Generating coverage report...")
        coverage_cmd = [
            'gcovr',
            '--gcov-executable', 'llvm-cov gcov',
            '--html-details', 'coverage.html',
            '--html-theme', 'github.green'
        ]
        subprocess.run(coverage_cmd)

if __name__ == '__main__':
    main()