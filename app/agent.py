import json
from openai import OpenAI
from typing import List, Dict, Generator
from app.prompts import SYSTEM_PROMPT
from app.tools import TOOLS_DEFINITIONS, TOOLS_MAP


class PharmacyAgent:
    def __init__(self, api_key: str):
        """
        Creates a pharmacy AI agent

        Args:
            api_key: OpenAI API key
        """
        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-5"
        self.conversation_history: List[Dict] = []

        # Add system prompt to history
        self.conversation_history.append({
            "role": "system",
            "content": SYSTEM_PROMPT
        })

    def _execute_tool_call(self, tool_call) -> str:
        """
        Executes a tool that the agent requested to use

        Args:
            tool_call: Tool call from OpenAI

        Returns:
            Tool result as JSON string
        """
        function_name = tool_call.function.name
        function_args = json.loads(tool_call.function.arguments)

        # Find the matching function in TOOLS_MAP
        if function_name in TOOLS_MAP:
            function_to_call = TOOLS_MAP[function_name]

            # Execute the function with parameters
            result = function_to_call(**function_args)

            return json.dumps(result, ensure_ascii=False)
        else:
            return json.dumps({"error": f"Tool {function_name} not found"}, ensure_ascii=False)

    def chat(self, user_message: str) -> Generator[str, None, None]:
        """
        Receives message from user and returns streaming response

        Args:
            user_message: User's message

        Yields:
            Response chunks one after another
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Variable to collect the full response
        full_response = ""
        tool_calls_to_execute = []

        # Send request to OpenAI with tools
        response = self.client.chat.completions.create(
            model=self.model,
            messages=self.conversation_history,
            tools=TOOLS_DEFINITIONS,
            tool_choice="auto",
            stream=True
        )

        # Iterate through incoming chunks
        for chunk in response:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta

            # If there's text content
            if delta.content:
                full_response += delta.content
                yield delta.content

            # If there are tool calls
            if delta.tool_calls:
                for tool_call_chunk in delta.tool_calls:
                    # If this is the start of a new tool call
                    if tool_call_chunk.index >= len(tool_calls_to_execute):
                        tool_calls_to_execute.append({
                            "id": tool_call_chunk.id,
                            "type": "function",
                            "function": {
                                "name": tool_call_chunk.function.name if tool_call_chunk.function.name else "",
                                "arguments": tool_call_chunk.function.arguments if tool_call_chunk.function.arguments else ""
                            }
                        })
                    else:
                        # Add to existing tool call
                        if tool_call_chunk.function.name:
                            tool_calls_to_execute[tool_call_chunk.index]["function"][
                                "name"] = tool_call_chunk.function.name
                        if tool_call_chunk.function.arguments:
                            tool_calls_to_execute[tool_call_chunk.index]["function"][
                                "arguments"] += tool_call_chunk.function.arguments

        # If there were tool calls - need to execute them
        if tool_calls_to_execute:

            # Add tool request to history
            self.conversation_history.append({
                "role": "assistant",
                "content": full_response if full_response else None,
                "tool_calls": [
                    {
                        "id": tc["id"],
                        "type": tc["type"],
                        "function": tc["function"]
                    } for tc in tool_calls_to_execute
                ]
            })

            # Execute each tool
            for tool_call in tool_calls_to_execute:
                # Create object with correct structure
                class ToolCall:
                    def __init__(self, tc_dict):
                        self.id = tc_dict["id"]
                        self.type = tc_dict["type"]
                        self.function = type('obj', (object,), {
                            'name': tc_dict["function"]["name"],
                            'arguments': tc_dict["function"]["arguments"]
                        })

                tool_call_obj = ToolCall(tool_call)
                result = self._execute_tool_call(tool_call_obj)

                # Add result to history
                self.conversation_history.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": result
                })

            # Send again to OpenAI with results
            yield "\n"

            final_response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation_history,
                tools=TOOLS_DEFINITIONS,
                tool_choice="auto",
                stream=True
            )

            final_text = ""
            for chunk in final_response:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    final_text += content
                    yield content

            # Add final response to history
            if final_text:
                self.conversation_history.append({
                    "role": "assistant",
                    "content": final_text
                })
        else:
            # If there were no tools, add response to history
            if full_response:
                self.conversation_history.append({
                    "role": "assistant",
                    "content": full_response
                })

    def get_conversation_history(self) -> List[Dict]:
        """Returns conversation history"""
        return self.conversation_history

    def clear_history(self):
        """Clears history and starts new conversation"""
        self.conversation_history = [{
            "role": "system",
            "content": SYSTEM_PROMPT
        }]