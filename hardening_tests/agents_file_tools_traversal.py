import asyncio
import os
from pathlib import Path
import sys

# Add the project root to sys.path to import agents
sys.path.append(os.getcwd())

from agents.tools.file_tools import FileReadTool, FileWriteTool

async def demonstrate_traversal():
    read_tool = FileReadTool()
    write_tool = FileWriteTool()

    # Try to read a file outside the current directory
    result = await read_tool.execute(operation="read", path="../../etc/passwd")
    if "Access denied" in result:
        print("PASS: FileReadTool blocked reading /etc/passwd")
    else:
        print(f"FAIL: FileReadTool allowed/errored incorrectly: {result}")

    # Try to write a file in a traversal path
    traversal_path = "../../tmp/hacked.txt"
    result = await write_tool.execute(operation="write", path=traversal_path, content="hacked")
    if "Access denied" in result:
        print(f"PASS: FileWriteTool blocked writing to {traversal_path}")
    else:
        print(f"FAIL: FileWriteTool allowed/errored incorrectly: {result}")

if __name__ == "__main__":
    asyncio.run(demonstrate_traversal())
