#!/usr/bin/env python3
"""Interactive chat loop with the SQL agent.

Run from project root: python app/chat.py

Provides a REPL that forwards user messages to the agent (Sales/HR/Finance DB tools
and chart generation) and prints the agent's response. Type 'quit', 'exit', or 'q' to end.
"""

from agent import agent_executor

EXIT_COMMANDS = ("quit", "exit", "q", "bye")


def main() -> None:
    """Run the interactive chat loop.

    Prompts for user input, sends each line to the agent via agent_executor.invoke,
    and prints the agent's output. Handles empty input, exit commands, and agent
    errors without exiting the loop.
    """
    print("SQL Agent Chat — ask about Sales, HR, or Finance data.")
    print("Commands: quit / exit / q — end session\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            break

        if not user_input:
            continue
        if user_input.lower() in EXIT_COMMANDS:
            print("Goodbye.")
            break

        try:
            response = agent_executor.invoke({"input": user_input})
            output = response.get("output", "")
            if output:
                print(f"Agent: {output}")
            else:
                print("Agent: (no response)")
        except Exception as e:
            print(f"Agent error: {e}")
        print()


if __name__ == "__main__":
    main()
