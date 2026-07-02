from collections.abc import Callable
from google.genai import types

# استيراد دوالك الأربعة
from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file


# =========================
# Function declarations
# =========================

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="List files in a directory relative to working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory to list"
            )
        }
    )
)

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read file contents",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to read"
            )
        },
        required=["file_path"]
    )
)

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write or overwrite a file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to write"
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write"
            )
        },
        required=["file_path", "content"]
    )
)

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a python file with optional args",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Python file path"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional args"
            )
        },
        required=["file_path"]
    )
)


available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ]
)


# =========================
# Function caller
# =========================

def call_function(function_call: types.FunctionCall, verbose: bool = False) -> types.Content:

    function_name = function_call.name or ""

    if verbose:
        print(f"Calling function: {function_name}({function_call.args})")
    else:
        print(f" - Calling function: {function_name}")

    function_map: dict[str, Callable[..., str]] = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,
        "run_python_file": run_python_file,
    }

    # unknown function
    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    # copy args safely
    args = dict(function_call.args) if function_call.args else {}

    # enforce working directory (security rule)
    args["working_directory"] = "./calculator"

    # call function
    function_result = function_map[function_name](**args)

    result_content = types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )

    # validation
    if not result_content.parts:
        raise Exception("No parts returned from function call")

    if result_content.parts[0].function_response is None:
        raise Exception("Missing function_response")

    if result_content.parts[0].function_response.response is None:
        raise Exception("Missing function response data")

    # verbose output
    if verbose:
        print(f"-> {result_content.parts[0].function_response.response}")

    return result_content
