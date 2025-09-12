#!/usr/bin/env python3
"""
Path-based semantic testing for fibonacci test case.
This file validates specific paths in the semantic analysis JSON output.
"""

def test_paths(json_data):
    """
    Test specific paths in the semantic analysis JSON output.
    
    Args:
        json_data: Parsed JSON from semantic analysis
        
    Returns:
        bool: True if all tests pass
        
    Raises:
        AssertionError: If any test fails with descriptive message
    """
    
    # Test 1: Variable 'x' exists in on_a function (symbol_table[0])
    assert "symbol_table" in json_data, "symbol_table missing from JSON"
    assert len(json_data["symbol_table"]) >= 1, "symbol_table[0] missing"
    
    symbol_table_0 = json_data["symbol_table"][0]
    assert "local_variables" in symbol_table_0, "local_variables missing from symbol_table[0]"
    assert "x" in symbol_table_0["local_variables"], "Variable 'x' not found in symbol_table[0].local_variables"
    
    x_var = symbol_table_0["local_variables"]["x"]
    assert x_var["is_global"] == False, f"Expected x.is_global=false, got {x_var['is_global']}"
    assert x_var["type_name"] == "i32", f"Expected x.type_name='i32', got '{x_var['type_name']}'"
    assert x_var["is_parameter"] == False, f"Expected x.is_parameter=false, got {x_var['is_parameter']}"
    
    # Test 2: Parameter 'n' exists in helper_fib function scope
    # Find the symbol table entry for helper_fib function (should have parameter 'n')
    n_found = False
    for i, symbol_table in enumerate(json_data["symbol_table"]):
        if "local_variables" in symbol_table and "n" in symbol_table["local_variables"]:
            n_var = symbol_table["local_variables"]["n"]
            if n_var.get("is_parameter", False):
                assert n_var["is_global"] == False, f"Expected n.is_global=false in symbol_table[{i}], got {n_var['is_global']}"
                assert n_var["type_name"] == "i32", f"Expected n.type_name='i32' in symbol_table[{i}], got '{n_var['type_name']}'"
                assert n_var["var_type"]["type"] == "I32", f"Expected n.var_type.type='I32' in symbol_table[{i}], got '{n_var['var_type']['type']}'"
                n_found = True
                break
    
    assert n_found, "Parameter 'n' not found in any symbol table with is_parameter=true"
    
    # Test 3: helper_fib function exists in function tables
    helper_fib_found = False
    for symbol_table in json_data["symbol_table"]:
        if "helper_functions" in symbol_table and "helper_fib" in symbol_table["helper_functions"]:
            helper_fib = symbol_table["helper_functions"]["helper_fib"]
            assert helper_fib["name"] == "helper_fib", f"Expected function name 'helper_fib', got '{helper_fib['name']}'"
            assert helper_fib["return_type"]["type"] == "I32", f"Expected return type 'I32', got '{helper_fib['return_type']['type']}'"
            assert len(helper_fib["arguments"]) == 1, f"Expected 1 argument, got {len(helper_fib['arguments'])}"
            assert helper_fib["arguments"][0]["name"] == "n", f"Expected argument name 'n', got '{helper_fib['arguments'][0]['name']}'"
            helper_fib_found = True
            break
    
    assert helper_fib_found, "helper_fib function not found in any symbol table helper_functions"
    
    # Test 4: Check that initialize function is called
    assert "metadata" in json_data, "metadata missing from JSON"
    functions_called = json_data["metadata"]["functions_called"]
    assert "initialize" in functions_called, f"Expected 'initialize' in functions_called, got {functions_called}"
    
    return True

if __name__ == "__main__":
    import json
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: expected.py <json_file>")
        sys.exit(1)
    
    with open(sys.argv[1], 'r') as f:
        data = json.load(f)
    
    try:
        test_paths(data)
        print("All path-based tests passed!")
    except AssertionError as e:
        print(f"Path test failed: {e}")
        sys.exit(1)