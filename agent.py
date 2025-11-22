import os
import sys
from typing import Literal
from tavily import TavilyClient
from deepagents import create_deep_agent
from e2b_code_interpreter import Sandbox
from e2b import AsyncSandbox
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.callbacks import BaseCallbackHandler

class DebugCallbackHandler(BaseCallbackHandler):
    def on_tool_start(self, serialized, input_str, **kwargs):
        sys.stderr.write(f"DEBUG: Tool started: {serialized.get('name')} with input: {input_str}\n")
    
    def on_tool_end(self, output, **kwargs):
        sys.stderr.write(f"DEBUG: Tool ended with output: {output}\n")
        
    def on_tool_error(self, error, **kwargs):
        sys.stderr.write(f"DEBUG: Tool error: {error}\n")

def initialize_agent():
    """Initialize the agent, sandbox, and upload files."""
    load_dotenv()

    model = ChatGroq(model="openai/gpt-oss-120b")

    # create a sandbox
    sbx = Sandbox.create()

    # Upload the dataset to the sandbox
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_csv_path = os.path.join(current_dir, "sales.csv")
    campaigns_csv_path = os.path.join(current_dir, "campaigns.xlsx")

    dataset1_path_in_sandbox = ""
    if os.path.exists(data_csv_path):
        with open(data_csv_path, "rb") as f:
            dataset1_path_in_sandbox = sbx.files.write("sales.csv", f)
    
    dataset2_path_in_sandbox = ""
    if os.path.exists(campaigns_csv_path):
        with open(campaigns_csv_path, "rb") as f:
            dataset2_path_in_sandbox = sbx.files.write("campaigns.xlsx", f)

    # Extract paths safely
    d1_path = dataset1_path_in_sandbox.path if hasattr(dataset1_path_in_sandbox, 'path') else str(dataset1_path_in_sandbox)
    d2_path = dataset2_path_in_sandbox.path if hasattr(dataset2_path_in_sandbox, 'path') else str(dataset2_path_in_sandbox)

    def run_ai_generated_code(ai_generated_code: str):
        """Run the AI generated code in the sandbox"""
        print(f'DEBUG: Received code to run:\n{ai_generated_code}')
        print('Running the code in the sandbox....')
        execution = sbx.run_code(ai_generated_code)
        print('Code execution finished!')
        print(f'DEBUG: Execution result: {execution}')
        return str(execution)


    # System prompt to steer the agent to be an expert researcher
    analysis_instructions = f"""
Suppose you are an expert data analyst. Your job is to analyze the data and provide the anwwer. First figure out the column names and generate the right python code to get the answer. Then run the code and provide the answer. Make sure the code is correct and runs without errors. You can use pandas, matplotlib, ..etc
After that, provide the answer in a simple way that the user can understand.

IMPORTANT:
- The files are available in the sandbox at: '{d1_path}' and '{d2_path}'.
- You CANNOT access these files using 'read_file' or 'ls' tools, as they are in a different environment.
- You MUST use the 'run_ai_generated_code' tool to execute Python code (e.g. pd.read_csv('{d1_path}')) to inspect and analyze the data.

Suppose the file 1 is saved in the sandbox at {d1_path} and file 2 is saved in the sandbox at {d2_path}
"""

    agent = create_deep_agent(
        tools=[run_ai_generated_code],
        system_prompt=analysis_instructions,
        model=model
    )
    return agent

# For backward compatibility if needed, but better to use initialize_agent()
# agent = initialize_agent() 

if __name__ == "__main__":
    # Only initialize if running as script
    agent = initialize_agent()
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "what is the best selling product in terms of revenue? and how much?"}]},
        config={"callbacks": [DebugCallbackHandler()]}
    )

    # Print the agent's response
    print(result["messages"][-1].content)
