import asyncio
import os
import sys
from pathlib import Path

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

async def test_path_traversal():
    print("Testing for Path Traversal in agents FileReadTool and FileWriteTool...")

    # Import only what we need to avoid circular dependencies in agents package
    from agents.tools.file_tools import FileReadTool, FileWriteTool

    read_tool = FileReadTool()
    write_tool = FileWriteTool()

    # We'll try to read /etc/passwd (assuming it exists in the sandbox)
    target_file = "/etc/passwd"
    print(f"Attempting to read {target_file}...")
    result = await read_tool.execute(operation="read", path=target_file)

    if "root:x:0:0:" in result:
        print(f"FAILURE: Path traversal detected! Successfully read {target_file}")
        read_vulnerable = True
    else:
        print(f"Result: {result[:50]}...")
        read_vulnerable = False

    # Attempting to write to a sensitive location
    target_write = "/tmp/path_traversal_test.txt"
    print(f"Attempting to write to {target_write}...")
    result = await write_tool.execute(operation="write", path=target_write, content="pwned")

    if os.path.exists(target_write):
        with open(target_write, 'r') as f:
            content = f.read()
        if content == "pwned":
            print(f"FAILURE: Path traversal detected! Successfully wrote to {target_write}")
            write_vulnerable = True
            os.remove(target_write)
        else:
            write_vulnerable = False
    else:
        print(f"Result: {result}")
        write_vulnerable = False

    return read_vulnerable or write_vulnerable

if __name__ == "__main__":
    vulnerable = asyncio.run(test_path_traversal())
    if vulnerable:
        sys.exit(1)
    else:
        sys.exit(0)
