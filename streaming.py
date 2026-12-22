from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b")

prompt = input("You: ")
messages = [
    SystemMessage(content="You are a helpful assistant."),
    HumanMessage(content=prompt),
]

print("AI: ", end="", flush=True)
for chunk in llm.stream(messages):
    print(chunk.content, end="", flush=True)
print()
