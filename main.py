import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from call_function import available_functions, call_function


def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("GEMINI_API_KEY environment variable is not set")

    parser = argparse.ArgumentParser(description="AI Coding Agent")

    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    client = genai.Client(api_key=api_key)

    system_prompt = """
You are an autonomous coding agent.

Your job is to:
- Find bugs in code
- Read files to understand the project
- Fix issues by editing files
- Verify fixes by running tests

You MUST:
- Use tools whenever possible
- Keep working until the problem is solved
- Always validate your changes by running code

You have access to tools for:
- Listing files
- Reading files
- Writing files
- Running Python scripts

Do not stop until the bug is fixed.
"""

    messages: list[types.Content] = [
        types.Content(
            role="user",
            parts=[types.Part(text=args.user_prompt)],
        )
    ]

    final_response = None

    for _ in range(5):

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
            ),
        )

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        function_responses = []

        if response.function_calls:

            for function_call in response.function_calls:

                result = call_function(function_call, args.verbose)

                function_responses.extend(result.parts)

            messages.append(
                types.Content(
                    role="user",
                    parts=function_responses,
                )
            )

            continue

        final_response = response.text
        print(final_response)
        break

    else:
        print("Agent stopped: max iterations reached without final response.")
        exit(1)

    if args.verbose and response.usage_metadata:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
